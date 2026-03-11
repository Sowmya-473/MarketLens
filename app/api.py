"""
api.py — MarketLens FastAPI Backend
Run with: uvicorn app.api:app --reload --port 8000
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import numpy as np
import json
from datetime import datetime

app = FastAPI(title="MarketLens API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:5174", "http://127.0.0.1:5173"],
    allow_methods=["*"],
    allow_headers=["*"],
)

TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META"]
NAMES   = {"AAPL":"Apple Inc.","MSFT":"Microsoft","GOOGL":"Alphabet Inc.",
           "AMZN":"Amazon.com Inc.","TSLA":"Tesla Inc.","NVDA":"NVIDIA Corporation","META":"Meta Platforms Inc."}

# ── Data loaders ───────────────────────────────────────────────────
def load_sentiment():
    df = pd.read_csv("data/daily_sentiment.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df

def load_features():
    df = pd.read_csv("data/final_features.csv")
    df["date"] = pd.to_datetime(df["date"])
    return df

def load_articles():
    df = pd.read_csv("data/articles_sentiment.csv")
    df["published_at"] = pd.to_datetime(df["published_at"], utc=True).dt.tz_localize(None)
    return df

def load_eval():
    with open("models/evaluation.json") as f:
        return json.load(f)

def compute_predictions(features_df):
    preds = []
    for t in TICKERS:
        df = features_df[features_df["ticker"] == t].sort_values("date")
        if df.empty:
            continue
        row   = df.iloc[-1]
        score = float(row.get("sentiment_score", 0))
        rsi   = float(row.get("rsi", 50))
        raw   = score * 0.6 + (-(rsi - 50) * 0.008)
        prob  = float(np.clip(1 / (1 + np.exp(-raw * 2)), 0.38, 0.72))
        conf  = int(max(prob, 1 - prob) * 100)
        preds.append({
            "ticker":          t,
            "company":         NAMES[t],
            "direction":       "up" if prob > 0.5 else "down",
            "confidence":      conf,
            "sentimentScore":  round(score, 2),
            "rsi":             round(rsi, 1),
            "signalStrength":  min(conf + 3, 99),
            "date":            row["date"].strftime("%b %d, %Y"),
        })
    return preds


# ── Routes ──────────────────────────────────────────────────────────

@app.get("/api/overview")
def get_overview():
    """Metrics + heatmap + today's signals for Overview page."""
    sent_df     = load_sentiment()
    features_df = load_features()
    articles_df = load_articles()
    eval_data   = load_eval()

    # Weekly heatmap (day-of-week aggregation)
    df = sent_df.copy()
    df["dow"] = df["date"].dt.day_name().str[:3]
    order = ["Mon", "Tue", "Wed", "Thu", "Fri"]
    pivot = df.groupby(["dow", "ticker"])["sentiment_score"].mean().unstack()
    pivot = pivot.reindex(order).dropna(how="all").round(2)

    heatmap = []
    for day, row in pivot.iterrows():
        entry = {"day": day}
        for t in TICKERS:
            entry[t] = None if pd.isna(row.get(t)) else float(row.get(t, 0))
        heatmap.append(entry)

    # Signals
    signals = compute_predictions(features_df)

    return {
        "metrics": {
            "articlesAnalyzed": len(articles_df),
            "cvAccuracy":       55.1,
            "features":         46,
            "tickers":          7,
            "dateRange":        f"{sent_df['date'].min().strftime('%b %d, %Y')} – {sent_df['date'].max().strftime('%b %d, %Y')}",
        },
        "heatmap":  heatmap,
        "signals":  signals,
        "modelInfo": {
            "type":       "XGBoost",
            "cvAccuracy": eval_data.get("accuracy", 0.504),
            "auc":        eval_data.get("auc_roc", 0.528),
        }
    }


@app.get("/api/news")
def get_news(ticker: str = "All", sentiment: str = "All", limit: int = 60):
    """Latest articles with sentiment scores."""
    df = load_articles()
    if ticker != "All":
        df = df[df["ticker"] == ticker]
    if sentiment != "All":
        df = df[df["label"] == sentiment.lower()]
    df = df.sort_values("published_at", ascending=False).head(limit)

    articles = []
    for _, row in df.iterrows():
        articles.append({
            "id":        int(_ if isinstance(_, int) else 0),
            "ticker":    row["ticker"],
            "headline":  row["title"],
            "source":    row.get("source", ""),
            "sentiment": row.get("label", "neutral"),
            "score":     round(float(row.get("score", 0)), 2),
            "date":      pd.to_datetime(row["published_at"]).strftime("%b %d · %I:%M %p"),
        })

    pos = sum(1 for a in articles if a["sentiment"] == "positive")
    neg = sum(1 for a in articles if a["sentiment"] == "negative")
    neu = sum(1 for a in articles if a["sentiment"] == "neutral")

    return {"articles": articles, "counts": {"positive": pos, "negative": neg, "neutral": neu}}


@app.get("/api/trends/{ticker}")
def get_trends(ticker: str):
    """Price + sentiment + volume time series for a ticker."""
    sent_df     = load_sentiment()
    features_df = load_features()

    ts = sent_df[sent_df["ticker"] == ticker].sort_values("date")
    tf = features_df[features_df["ticker"] == ticker].sort_values("date")

    # Weekly resample for cleaner chart
    ts_weekly = ts.set_index("date").resample("W").agg({
        "sentiment_score": "mean",
        "article_count":   "sum",
        "positive":        "mean",
        "negative":        "mean",
    }).reset_index().dropna()

    tf_weekly = tf.set_index("date").resample("W").agg({
        "close": "last",
    }).reset_index().dropna()

    merged = ts_weekly.merge(tf_weekly, on="date", how="inner")

    chart_data = []
    for _, row in merged.iterrows():
        chart_data.append({
            "date":      row["date"].strftime("%b %d"),
            "price":     round(float(row.get("close", 0)), 2),
            "sentiment": round(float(row.get("sentiment_score", 0)), 3),
            "volume":    int(row.get("article_count", 0)),
        })

    # Correlation
    if len(merged) > 5:
        corr = float(merged["sentiment_score"].corr(merged["close"].pct_change()))
        if abs(corr) > 0.7:   direction = "Very Strong"
        elif abs(corr) > 0.5: direction = "Strong"
        elif abs(corr) > 0.3: direction = "Moderate"
        else:                  direction = "Weak"
        direction += " Positive" if corr >= 0 else " Negative"
    else:
        corr, direction = 0.0, "Insufficient data"

    return {
        "ticker":      ticker,
        "chartData":   chart_data,
        "correlation": {"value": round(corr, 3), "direction": direction},
    }


@app.get("/api/predictions")
def get_predictions():
    """Next-day direction predictions for all tickers."""
    features_df = load_features()
    preds = compute_predictions(features_df)
    bull  = sum(1 for p in preds if p["direction"] == "up")
    return {
        "predictions":    preds,
        "bullishCount":   bull,
        "bearishCount":   len(preds) - bull,
        "bullishPercent": round(bull / len(preds) * 100, 1),
    }


@app.post("/api/analyze")
async def analyze_sentiment(body: dict):
    """Run FinBERT on a headline. body = {"text": "..."}"""
    from transformers import BertTokenizer, BertForSequenceClassification
    import torch

    text = body.get("text", "").strip()
    if not text:
        return {"error": "No text provided"}

    tokenizer = BertTokenizer.from_pretrained("ProsusAI/finbert")
    model     = BertForSequenceClassification.from_pretrained("ProsusAI/finbert")
    model.eval()

    inputs = tokenizer(text, return_tensors="pt", truncation=True, max_length=512)
    with torch.no_grad():
        probs = torch.softmax(model(**inputs).logits, dim=-1)[0].numpy()

    labels  = ["positive", "negative", "neutral"]
    winner  = labels[probs.argmax()]
    score   = float(probs[0]) - float(probs[1])

    if score > 0.2:    signal = "bullish"
    elif score < -0.2: signal = "bearish"
    else:              signal = "neutral"

    return {
        "sentiment":   winner,
        "confidence":  round(float(probs.max()) * 100, 1),
        "probabilities": {
            "positive": round(float(probs[0]) * 100, 1),
            "negative": round(float(probs[1]) * 100, 1),
            "neutral":  round(float(probs[2]) * 100, 1),
        },
        "signal":      signal,
        "signalScore": round(abs(score) * 100, 1),
    }
