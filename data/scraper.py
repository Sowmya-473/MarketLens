"""
scraper.py (v5 - Alpaca via alpaca-trade-api)
----------------------------------------------
Uses the correct Alpaca SDK for news fetching.
alpaca-trade-api's REST client has a working get_news() method.
"""

import os, time
import pandas as pd
from datetime import datetime
from dotenv import load_dotenv
import alpaca_trade_api as tradeapi

load_dotenv()

ALPACA_KEY    = os.getenv("ALPACA_KEY", "")
ALPACA_SECRET = os.getenv("ALPACA_SECRET", "")
BASE_URL      = "https://paper-api.alpaca.markets"

TICKERS = ["AAPL", "MSFT", "GOOGL", "AMZN", "TSLA", "NVDA", "META"]

MONTHLY_WINDOWS = [
    ("2025-01-01", "2025-02-01"),
    ("2025-02-01", "2025-03-01"),
    ("2025-03-01", "2025-04-01"),
    ("2025-04-01", "2025-05-01"),
    ("2025-05-01", "2025-06-01"),
    ("2025-06-01", "2025-07-01"),
    ("2025-07-01", "2025-08-01"),
    ("2025-08-01", "2025-09-01"),
    ("2025-09-01", "2025-10-01"),
    ("2025-10-01", "2025-11-01"),
    ("2025-11-01", "2025-12-01"),
    ("2025-12-01", "2026-01-01"),
    ("2026-01-01", "2026-02-01"),
    ("2026-02-01", "2026-03-11"),
]


def fetch_window(api, ticker, start, end):
    """
    Fetch news for one ticker/window using alpaca-trade-api.
    get_news() returns up to 50 articles per call by default.
    We pass limit=200 to get more per window.
    """
    try:
        articles = api.get_news(ticker, start, end, limit=200)
        rows = []
        for a in articles:
            headline = a.headline or ""
            if not headline.strip():
                continue
            rows.append({
                "ticker":       ticker,
                "title":        headline.strip(),
                "published_at": pd.to_datetime(a.created_at),
                "source":       a.source or "alpaca",
                "fetched_from": "alpaca",
            })
        return rows
    except Exception as e:
        print(f"    ERROR {ticker} {start}: {e}")
        return []


if __name__ == "__main__":
    os.makedirs("data", exist_ok=True)

    if not ALPACA_KEY or not ALPACA_SECRET:
        print("Missing ALPACA_KEY or ALPACA_SECRET in .env!")
        exit(1)

    api = tradeapi.REST(ALPACA_KEY, ALPACA_SECRET, BASE_URL)

    # Quick test
    print("Testing Alpaca connection...")
    test = api.get_news("AAPL", "2026-03-01", "2026-03-11", limit=5)
    print(f"  OK — got {len(test)} test articles\n")

    all_rows  = []
    total     = len(TICKERS) * len(MONTHLY_WINDOWS)
    call_num  = 0

    for ticker in TICKERS:
        print(f"Fetching: {ticker}")
        ticker_total = 0

        for start, end in MONTHLY_WINDOWS:
            rows = fetch_window(api, ticker, start, end)
            all_rows.extend(rows)
            ticker_total += len(rows)
            call_num += 1
            print(f"  {start} → {end}: {len(rows)} articles  (call {call_num}/{total})")
            time.sleep(0.3)

        print(f"  Subtotal: {ticker_total}\n")

    if not all_rows:
        print("No articles fetched — check credentials.")
        exit(1)

    df = pd.DataFrame(all_rows)
    before = len(df)
    df = df.drop_duplicates(subset=["ticker", "title"])
    print(f"Deduplication: {before} → {len(df)} ({before-len(df)} removed)\n")

    print("Articles per ticker:")
    print(df.groupby("ticker").size().to_string())

    print("\nDate coverage:")
    df["published_at"] = pd.to_datetime(df["published_at"])
    print(df.groupby("ticker")["published_at"].agg(["min","max"]).to_string())

    print("\nSample headlines:")
    for ticker in TICKERS[:3]:
        for t in df[df["ticker"]==ticker]["title"].head(2).tolist():
            print(f"  [{ticker}] {t}")

    df.to_csv("data/raw_news.csv", index=False)
    print(f"\nSaved: data/raw_news.csv ({len(df)} articles)")
    print("\nNext:")
    print("  python nlp/finbert_sentiment.py")
    print("  python ml/features.py")
    print("  python ml/model.py")