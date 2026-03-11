"""
features.py (v2)
----------------
Enhanced feature engineering with:
  1. Lag sentiment       — yesterday/2d ago/3d avg sentiment
  2. Price momentum      — weekly return, distance from 52w high
  3. Cross-ticker        — market-wide sentiment avg + std
  4. Sentiment momentum  — rate of change, acceleration

WHY THESE FEATURES HELP:
  - News impact is often delayed 1-2 days (lag features capture this)
  - Weekly return captures medium-term trend, not just daily noise
  - Market-wide sentiment separates stock-specific news from macro fear
  - Sentiment momentum catches turning points (neg→pos = potential bounce)

OUTPUT: data/final_features.csv
"""

import numpy as np
import pandas as pd
import yfinance as yf
from sklearn.preprocessing import StandardScaler

TICKERS    = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META"]
START_DATE = "2025-03-24"
END_DATE   = "2026-03-11"


# ─────────────────────────────────────────────
# STEP 1: FETCH STOCK PRICES
# ─────────────────────────────────────────────

def fetch_prices(tickers, start, end):
    print("Downloading stock prices from Yahoo Finance...")
    all_data = []
    for ticker in tickers:
        df = yf.download(ticker, start=start, end=end, progress=False)
        if df.empty:
            print(f"  WARNING: No data for {ticker}")
            continue
        if isinstance(df.columns, pd.MultiIndex):
            df.columns = df.columns.get_level_values(0)
        df = df.reset_index()
        df["ticker"] = ticker
        df.columns   = [c.lower() for c in df.columns]
        all_data.append(df)
        print(f"  OK {ticker}: {len(df)} days")
    prices = pd.concat(all_data, ignore_index=True)
    prices["date"] = pd.to_datetime(prices["date"]).dt.date
    return prices


# ─────────────────────────────────────────────
# STEP 2: TECHNICAL INDICATORS
# ─────────────────────────────────────────────

def compute_rsi(series, window=14):
    delta    = series.diff()
    gain     = delta.clip(lower=0)
    loss     = -delta.clip(upper=0)
    avg_gain = gain.rolling(window).mean()
    avg_loss = loss.rolling(window).mean()
    rs       = avg_gain / (avg_loss + 1e-10)
    return 100 - (100 / (1 + rs))


def compute_macd(series):
    ema12  = series.ewm(span=12, adjust=False).mean()
    ema26  = series.ewm(span=26, adjust=False).mean()
    macd   = ema12 - ema26
    signal = macd.ewm(span=9, adjust=False).mean()
    return macd, signal, macd - signal


def add_technical_indicators(prices):
    enriched = []
    for ticker, group in prices.groupby("ticker"):
        group = group.copy().sort_values("date")
        close = group["close"]

        group["daily_return"]  = close.pct_change() * 100
        group["ma5"]           = close.rolling(5).mean()
        group["ma20"]          = close.rolling(20).mean()
        group["ma_ratio"]      = group["ma5"] / group["ma20"]
        group["volatility"]    = group["daily_return"].rolling(10).std()
        group["volume_change"] = group["volume"].pct_change() * 100
        group["rsi"]           = compute_rsi(close)
        group["macd"], group["macd_signal"], group["macd_hist"] = compute_macd(close)

        # ── NEW: Price momentum features ──────────────────
        # Weekly return: how much did the stock move over 5 days?
        # Captures medium-term trend beyond just today's noise
        group["weekly_return"] = close.pct_change(5) * 100

        # Distance from 52-week high: fear/greed signal
        # High negative value = stock well below its peak = possible oversold
        rolling_high = close.rolling(min(252, len(close))).max()
        group["dist_52w_high"] = (close - rolling_high) / (rolling_high + 1e-10) * 100

        # Bollinger band position: where is price within its recent range?
        # +1 = at top of band (overbought), -1 = at bottom (oversold)
        bb_mid = close.rolling(20).mean()
        bb_std = close.rolling(20).std()
        group["bb_position"] = (close - bb_mid) / (2 * bb_std + 1e-10)

        enriched.append(group)

    print(f"  Computed indicators for {len(TICKERS)} tickers")
    return pd.concat(enriched, ignore_index=True)


# ─────────────────────────────────────────────
# STEP 3: TARGET
# ─────────────────────────────────────────────

def create_target(prices):
    result = []
    for ticker, group in prices.groupby("ticker"):
        group = group.copy().sort_values("date")
        group["next_return"] = group["daily_return"].shift(-1)
        group["target"]      = (group["next_return"] > 0).astype(int)
        result.append(group)
    df   = pd.concat(result, ignore_index=True).dropna(subset=["next_return"])
    up   = df["target"].sum()
    down = (df["target"] == 0).sum()
    print(f"  Target: UP={up} ({up/len(df)*100:.1f}%), DOWN={down} ({down/len(df)*100:.1f}%)")
    return df


# ─────────────────────────────────────────────
# STEP 4: MERGE WITH SENTIMENT
# ─────────────────────────────────────────────

def merge_with_sentiment(prices):
    print("\nMerging with sentiment...")
    sentiment = pd.read_csv("data/daily_sentiment.csv")
    sentiment["date"] = pd.to_datetime(sentiment["date"]).dt.date

    emb      = np.load("data/daily_embeddings.npy")
    emb_cols = [f"emb_{i}" for i in range(emb.shape[1])]
    emb_df   = pd.DataFrame(emb, columns=emb_cols)
    sentiment = pd.concat([sentiment.reset_index(drop=True), emb_df], axis=1)

    merged = prices.merge(sentiment, on=["ticker", "date"], how="left")

    fill_cols = ["positive", "negative", "neutral", "score",
                 "sentiment_score", "article_count"] + emb_cols
    for col in fill_cols:
        if col in merged.columns:
            merged[col] = merged[col].fillna(0)

    matched = merged["article_count"].gt(0).sum()
    print(f"  Total rows: {len(merged)}")
    print(f"  Days with news: {matched} ({matched/len(merged)*100:.1f}%)")
    return merged


# ─────────────────────────────────────────────
# STEP 5: NEW ENGINEERED FEATURES
# ─────────────────────────────────────────────

def add_engineered_features(df):
    """
    Adds lag sentiment, sentiment momentum, and cross-ticker features.
    Must be called AFTER merge_with_sentiment so sentiment cols exist.
    """
    print("\nEngineering new features...")
    enhanced = []

    for ticker, group in df.groupby("ticker"):
        group = group.copy().sort_values("date")

        # ── 1. Lag sentiment features ─────────────────────
        # Captures delayed market reaction to news
        # "Yesterday was very negative" is itself a signal today
        group["sentiment_lag1"] = group["sentiment_score"].shift(1)
        group["sentiment_lag2"] = group["sentiment_score"].shift(2)
        group["sentiment_lag3"] = group["sentiment_score"].shift(3)

        # 3-day rolling average — smooths out single-day noise
        group["sentiment_roll3"] = group["sentiment_score"].rolling(3).mean()
        group["sentiment_roll5"] = group["sentiment_score"].rolling(5).mean()

        # ── 2. Sentiment momentum features ───────────────
        # Rate of change: is sentiment improving or worsening?
        # Positive = turning positive (potential buy signal)
        # Negative = turning negative (potential sell signal)
        group["sentiment_change"] = group["sentiment_score"].diff()

        # Acceleration: is the rate of change itself changing?
        # Catches turning points before they become obvious
        group["sentiment_accel"] = group["sentiment_change"].diff()

        # Article count momentum: more coverage = more market attention
        group["article_count_lag1"]  = group["article_count"].shift(1)
        group["article_count_roll3"] = group["article_count"].rolling(3).mean()

        # ── 3. Price lag features ─────────────────────────
        group["return_lag1"] = group["daily_return"].shift(1)
        group["return_lag2"] = group["daily_return"].shift(2)

        enhanced.append(group)

    df = pd.concat(enhanced, ignore_index=True)

    # ── 4. Cross-ticker market sentiment ─────────────────
    # For each date, compute avg sentiment across ALL tickers
    # This separates stock-specific news from market-wide fear/greed
    # e.g., if AAPL, MSFT, GOOGL are all negative → macro event
    daily_market = df.groupby("date")["sentiment_score"].agg(
        market_sentiment_avg="mean",
        market_sentiment_std="std",
        market_positive_count=lambda x: (x > 0.1).sum(),
        market_negative_count=lambda x: (x < -0.1).sum(),
    ).reset_index()
    daily_market["market_sentiment_std"] = daily_market["market_sentiment_std"].fillna(0)

    # How different is this stock from the market average?
    # Large positive = stock has unusually good news vs peers
    df = df.merge(daily_market, on="date", how="left")
    df["sentiment_vs_market"] = df["sentiment_score"] - df["market_sentiment_avg"]

    new_features = [
        "sentiment_lag1", "sentiment_lag2", "sentiment_lag3",
        "sentiment_roll3", "sentiment_roll5",
        "sentiment_change", "sentiment_accel",
        "article_count_lag1", "article_count_roll3",
        "return_lag1", "return_lag2",
        "weekly_return", "dist_52w_high", "bb_position",
        "market_sentiment_avg", "market_sentiment_std",
        "market_positive_count", "market_negative_count",
        "sentiment_vs_market",
    ]
    existing = [f for f in new_features if f in df.columns]
    print(f"  Added {len(existing)} new features")
    print(f"  Features: {existing}")
    return df


# ─────────────────────────────────────────────
# STEP 6: SCALE
# ─────────────────────────────────────────────

def scale_features(df):
    price_features = [
        "close", "volume", "daily_return", "ma5", "ma20",
        "ma_ratio", "volatility", "volume_change",
        "rsi", "macd", "macd_signal", "macd_hist",
        "weekly_return", "dist_52w_high", "bb_position",
        "return_lag1", "return_lag2",
        "sentiment_lag1", "sentiment_lag2", "sentiment_lag3",
        "sentiment_roll3", "sentiment_roll5",
        "sentiment_change", "sentiment_accel",
        "article_count_lag1", "article_count_roll3",
        "market_sentiment_avg", "market_sentiment_std",
        "market_positive_count", "market_negative_count",
        "sentiment_vs_market",
    ]
    cols_to_scale = [c for c in price_features if c in df.columns]
    df[cols_to_scale] = df[cols_to_scale].ffill().fillna(0)
    scaler = StandardScaler()
    df[cols_to_scale] = scaler.fit_transform(df[cols_to_scale])
    print(f"\n  Scaled {len(cols_to_scale)} features total")
    return df, scaler


# ─────────────────────────────────────────────
# MAIN
# ─────────────────────────────────────────────

if __name__ == "__main__":
    prices = fetch_prices(TICKERS, START_DATE, END_DATE)

    print("\nComputing technical indicators...")
    prices = add_technical_indicators(prices)

    print("\nCreating prediction target...")
    prices = create_target(prices)

    merged = merge_with_sentiment(prices)
    merged = add_engineered_features(merged)

    print("\nScaling features...")
    merged, scaler = scale_features(merged)

    merged = merged.dropna(subset=["daily_return", "rsi", "macd", "target"])

    merged.to_csv("data/final_features.csv", index=False)
    print(f"\nSaved: data/final_features.csv ({len(merged)} rows)")

    preview = ["ticker", "date", "sentiment_score", "sentiment_lag1",
               "sentiment_change", "market_sentiment_avg",
               "weekly_return", "target"]
    print("\nSample output:")
    print(merged[preview].head(10).to_string())

    print(f"\nTotal rows:     {len(merged)}")
    print(f"Total features: {len(merged.columns)}")