"""
finbert_sentiment.py
--------------------
Uses FinBERT (ProsusAI/finbert) to analyze financial news sentiment.

Two outputs per article:
  1. Sentiment scores  → positive, negative, neutral probabilities
  2. Embeddings        → 768-dim vector (rich contextual representation)
     used later as LSTM input features

FinBERT is BERT fine-tuned specifically on financial text —
far more accurate than generic sentiment tools for this domain.
"""

import torch
import numpy as np
import pandas as pd
from tqdm import tqdm
from transformers import BertTokenizer, BertForSequenceClassification, BertModel

# ─────────────────────────────────────────────
# CONFIG
# ─────────────────────────────────────────────

MODEL_NAME = "ProsusAI/finbert"   # HuggingFace model ID
MAX_LENGTH = 512                   # max tokens FinBERT can handle
BATCH_SIZE = 8                     # reduce to 4 if you run out of RAM
DEVICE     = "cuda" if torch.cuda.is_available() else "cpu"

print(f"⚙️  Running on: {DEVICE}")


# ─────────────────────────────────────────────
# LOAD MODELS (done once, reused for all articles)
# ─────────────────────────────────────────────

class FinBERTAnalyzer:
    """
    Loads FinBERT once and exposes two methods:
      - get_sentiment()  → scores (pos/neg/neu)
      - get_embeddings() → 768-dim CLS token vector
    """

    def __init__(self):
        print("📥 Loading FinBERT tokenizer and models (first run downloads ~440MB)...")

        self.tokenizer = BertTokenizer.from_pretrained(MODEL_NAME)

        # Sentiment classification model (3 classes: positive, negative, neutral)
        self.sentiment_model = BertForSequenceClassification.from_pretrained(MODEL_NAME)
        self.sentiment_model.eval()
        self.sentiment_model.to(DEVICE)

        # Base BERT model for embeddings (no classification head)
        self.embedding_model = BertModel.from_pretrained(MODEL_NAME)
        self.embedding_model.eval()
        self.embedding_model.to(DEVICE)

        # FinBERT label order
        self.labels = ["positive", "negative", "neutral"]

        print("✅ FinBERT loaded successfully!\n")


    def _tokenize(self, texts: list[str]) -> dict:
        """Tokenizes a batch of texts."""
        return self.tokenizer(
            texts,
            padding=True,
            truncation=True,
            max_length=MAX_LENGTH,
            return_tensors="pt"
        ).to(DEVICE)


    def get_sentiment(self, texts: list[str]) -> list[dict]:
        """
        Returns sentiment probabilities for each text.

        Output per text:
        {
            "positive": 0.85,
            "negative": 0.10,
            "neutral":  0.05,
            "label":    "positive",
            "score":    0.85        ← confidence of winning label
        }
        """
        results = []

        for i in range(0, len(texts), BATCH_SIZE):
            batch = texts[i : i + BATCH_SIZE]
            inputs = self._tokenize(batch)

            with torch.no_grad():
                outputs = self.sentiment_model(**inputs)
                probs   = torch.softmax(outputs.logits, dim=-1).cpu().numpy()

            for prob in probs:
                label_idx = prob.argmax()
                results.append({
                    "positive": round(float(prob[0]), 4),
                    "negative": round(float(prob[1]), 4),
                    "neutral":  round(float(prob[2]), 4),
                    "label":    self.labels[label_idx],
                    "score":    round(float(prob[label_idx]), 4),
                })

        return results


    def get_embeddings(self, texts: list[str]) -> np.ndarray:
        """
        Returns CLS token embeddings (768-dim) for each text.
        These are rich contextual representations used as LSTM features.

        Output shape: (num_texts, 768)
        """
        all_embeddings = []

        for i in range(0, len(texts), BATCH_SIZE):
            batch  = texts[i : i + BATCH_SIZE]
            inputs = self._tokenize(batch)

            with torch.no_grad():
                outputs = self.embedding_model(**inputs)

                # CLS token = first token = sentence-level representation
                cls_embeddings = outputs.last_hidden_state[:, 0, :]
                all_embeddings.append(cls_embeddings.cpu().numpy())

        return np.vstack(all_embeddings)  # shape: (N, 768)


# ─────────────────────────────────────────────
# PROCESS FULL DATAFRAME
# ─────────────────────────────────────────────

def analyze_dataframe(df: pd.DataFrame, text_col: str = "title") -> pd.DataFrame:
    """
    Takes the scraped news DataFrame and adds:
      - sentiment columns (positive, negative, neutral, label, score)
      - embedding columns (emb_0 ... emb_767)

    Returns enriched DataFrame.
    """
    analyzer = FinBERTAnalyzer()
    texts    = df[text_col].fillna("").tolist()

    print(f"🔍 Analyzing sentiment for {len(texts)} articles...")
    sentiments = analyzer.get_sentiment(texts)
    sentiment_df = pd.DataFrame(sentiments)

    print(f"🧠 Extracting embeddings for {len(texts)} articles...")
    embeddings = analyzer.get_embeddings(texts)
    embedding_cols = [f"emb_{i}" for i in range(embeddings.shape[1])]
    embedding_df = pd.DataFrame(embeddings, columns=embedding_cols)

    # Combine everything
    df = df.reset_index(drop=True)
    result = pd.concat([df, sentiment_df, embedding_df], axis=1)

    print(f"✅ Sentiment analysis complete!")
    print(f"   Positive: {(sentiment_df['label'] == 'positive').sum()}")
    print(f"   Negative: {(sentiment_df['label'] == 'negative').sum()}")
    print(f"   Neutral:  {(sentiment_df['label'] == 'neutral').sum()}\n")

    return result


# ─────────────────────────────────────────────
# AGGREGATE DAILY SENTIMENT PER TICKER
# ─────────────────────────────────────────────

def aggregate_daily_sentiment(df: pd.DataFrame) -> pd.DataFrame:
    """
    Aggregates article-level sentiment into daily ticker-level features.

    For each (ticker, date):
      - avg_positive, avg_negative, avg_neutral
      - sentiment_score  → weighted directional score (-1 to +1)
      - article_count    → how many articles that day
      - avg_emb_*        → mean of each embedding dimension

    This daily aggregation is what gets fed into the LSTM.
    """
    df["date"] = pd.to_datetime(df["published_at"]).dt.date

    # Embedding columns
    emb_cols = [c for c in df.columns if c.startswith("emb_")]

    # Aggregate
    agg_dict = {
        "positive":      "mean",
        "negative":      "mean",
        "neutral":       "mean",
        "score":         "mean",
        "title":         "count",   # article count
        **{col: "mean" for col in emb_cols}
    }

    daily = df.groupby(["ticker", "date"]).agg(agg_dict).reset_index()
    daily = daily.rename(columns={"title": "article_count"})

    # Directional sentiment score: positive - negative → ranges from -1 to +1
    daily["sentiment_score"] = daily["positive"] - daily["negative"]

    daily = daily.sort_values(["ticker", "date"]).reset_index(drop=True)

    print(f"📅 Aggregated to {len(daily)} ticker-day rows")
    return daily


# ─────────────────────────────────────────────
# SAVE
# ─────────────────────────────────────────────

def save_results(df_articles: pd.DataFrame, df_daily: pd.DataFrame):
    """Saves both article-level and daily-aggregated results."""
    import os
    os.makedirs("data", exist_ok=True)

    # Save article-level (without embeddings to keep file small)
    emb_cols = [c for c in df_articles.columns if c.startswith("emb_")]
    df_articles.drop(columns=emb_cols).to_csv("data/articles_sentiment.csv", index=False)
    print("💾 Saved: data/articles_sentiment.csv")

    # Save embeddings separately (numpy for efficiency)
    embeddings = df_articles[emb_cols].values
    np.save("data/embeddings.npy", embeddings)
    print("💾 Saved: data/embeddings.npy")

    # Save daily aggregated
    daily_emb_cols = [c for c in df_daily.columns if c.startswith("emb_")]
    df_daily.drop(columns=daily_emb_cols).to_csv("data/daily_sentiment.csv", index=False)
    np.save("data/daily_embeddings.npy", df_daily[daily_emb_cols].values)
    print("💾 Saved: data/daily_sentiment.csv")
    print("💾 Saved: data/daily_embeddings.npy")


# ─────────────────────────────────────────────
# RUN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    # Load scraped news
    print("📂 Loading scraped news from data/raw_news.csv...")
    df_raw = pd.read_csv("data/raw_news.csv")
    print(f"   {len(df_raw)} articles loaded\n")

    # Analyze
    df_analyzed  = analyze_dataframe(df_raw)
    df_daily     = aggregate_daily_sentiment(df_analyzed)

    # Save
    save_results(df_analyzed, df_daily)

    # Preview
    print("\n📊 Sample daily sentiment:")
    print(df_daily[["ticker", "date", "sentiment_score", "positive",
                     "negative", "article_count"]].head(10).to_string())
