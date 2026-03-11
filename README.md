# 📈 MarketLens — Financial News Sentiment → Stock Movement Predictor

> An end-to-end ML pipeline that ingests financial news, runs sentiment analysis with FinBERT, engineers cross-ticker features, and predicts next-day stock direction using XGBoost — served through a live React dashboard.

![Python](https://img.shields.io/badge/Python-3.13-blue?style=flat-square&logo=python)
![XGBoost](https://img.shields.io/badge/XGBoost-2.0-orange?style=flat-square)
![React](https://img.shields.io/badge/React-Vite-61DAFB?style=flat-square&logo=react)
![FastAPI](https://img.shields.io/badge/FastAPI-0.111-009688?style=flat-square&logo=fastapi)
![License](https://img.shields.io/badge/License-MIT-green?style=flat-square)

---

## 🗂 Table of Contents

- [Overview](#overview)
- [Pipeline Architecture](#pipeline-architecture)
- [Results](#results)
- [Project Structure](#project-structure)
- [Setup & Installation](#setup--installation)
- [Running the Pipeline](#running-the-pipeline)
- [Running the Dashboard](#running-the-dashboard)
- [Key Design Decisions](#key-design-decisions)
- [Tech Stack](#tech-stack)

---

## Overview

MarketLens answers a core question in quantitative finance:

> **Can NLP sentiment signals extracted from financial news predict whether a stock will go up or down the next day?**

The project covers the complete ML lifecycle:

1. **Data ingestion** — 17,571 articles from Alpaca/Benzinga across 7 major tickers (AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META)
2. **NLP** — ProsusAI/FinBERT extracts per-article sentiment scores and 768-dim CLS embeddings
3. **Feature engineering** — 46 features including lag sentiment, cross-ticker divergence signals, technical indicators, and PCA-compressed embeddings
4. **Modelling** — XGBoost classifier with TimeSeriesSplit cross-validation (no lookahead bias)
5. **Serving** — FastAPI backend + React dashboard with live sentiment heatmap and real-time FinBERT inference

---

## Pipeline Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                        DATA COLLECTION                          │
│   Alpaca/Benzinga News API  +  NewsAPI  +  Google RSS           │
│   → 17,571 articles  ·  7 tickers  ·  Jan 2025 – Mar 2026      │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                       NLP — FinBERT                             │
│   ProsusAI/finbert  →  pos / neg / neu scores per article       │
│   768-dim CLS embeddings  →  aggregated to daily per ticker     │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                    FEATURE ENGINEERING                          │
│   Price features (RSI, MACD, MA, volatility) via yfinance       │
│   Sentiment lags (1/2/3 days), rolling means (3/5 days)        │
│   Cross-ticker: market_sentiment_avg, sentiment_vs_market       │
│   Price momentum: weekly_return, bb_position, dist_52w_high     │
│   PCA compression: 768 embedding dims → 10 components (~85% var)│
│   → 46 total features  ·  1,687 rows                           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                      XGBOOST MODEL                              │
│   TimeSeriesSplit (5-fold) — no temporal leakage               │
│   Train: 70%  ·  Val: 10%  ·  Test: 20% (most recent)         │
│   CV Accuracy: 55.1% ± 2.4%  vs  Baseline: 52.3%              │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────────┐
│                   REACT + FASTAPI DASHBOARD                     │
│   Live sentiment heatmap  ·  Trading signals  ·  News feed      │
│   Real-time FinBERT inference (Try It Yourself)                 │
│   Auto-refreshes every 60 seconds                               │
└─────────────────────────────────────────────────────────────────┘
```

---

## Results

| Metric | Value |
|---|---|
| Articles collected | 17,571 |
| Tickers tracked | 7 (AAPL, MSFT, GOOGL, AMZN, TSLA, NVDA, META) |
| Features engineered | 46 |
| CV Accuracy (TimeSeriesSplit) | **55.1% ± 2.4%** |
| Always-UP baseline | 52.3% |
| Edge over baseline | **+2.8pp** |
| Top predictive features | `market_sentiment_std`, `weekly_return`, `return_lag1`, `market_negative_count`, `volatility` |

### Model Evolution

| Version | Data | Model | CV Accuracy | Notes |
|---|---|---|---|---|
| v1 | Alpha Vantage (7.5% coverage) | LSTM | 50.6% | Worse than random |
| v2 | Expanded (24.5% coverage) | LSTM | 49.4% | Overfitting |
| v3 | Full Alpaca data | LSTM | 54.6% | Still overfitting |
| **v4** | **Full Alpaca data** | **XGBoost** | **55.1%** | **Honest time-based CV** |

> **Why XGBoost over LSTM?** LSTMs overfit on this dataset size (~1,687 rows). XGBoost with proper TimeSeriesSplit gave more honest, stable evaluation — the right tool for tabular data at this scale.

---

## Project Structure

```
MarketLens/
├── data/
│   ├── scraper.py                  # NewsAPI + Google RSS scraper
│   ├── fetch_historical_news.py    # Alpaca/Benzinga historical fetcher
│   ├── raw_news.csv                # Raw scraped articles
│   ├── articles_sentiment.csv      # Per-article FinBERT scores
│   └── daily_sentiment.csv         # Daily aggregated sentiment per ticker
├── nlp/
│   └── finbert_sentiment.py        # FinBERT inference + embedding extraction
├── ml/
│   ├── features.py                 # Price features + sentiment merge + PCA
│   └── model.py                    # XGBoost + TimeSeriesSplit training
├── app/
│   └── api.py                      # FastAPI backend
├── elegant_dashboard/              # React + Vite + Tailwind frontend
│   └── src/app/components/pages/
│       ├── Overview.tsx
│       ├── NewsFeed.tsx
│       ├── SentimentTrends.tsx
│       ├── Predictions.tsx
│       └── TryItYourself.tsx
├── models/
│   ├── xgboost_model.json
│   └── evaluation.json
├── .env                            # API keys (not committed)
└── requirements.txt
```

---

## Setup & Installation

### Prerequisites

- Python 3.13
- Node.js 18+ and pnpm
- macOS: `brew install libomp` (required for XGBoost)

### 1. Clone the repo

```bash
git clone https://github.com/YOUR_USERNAME/MarketLens.git
cd MarketLens
```

### 2. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 3. Set up environment variables

Create a `.env` file in the root directory:

```env
NEWSAPI_KEY=your_newsapi_key
ALPACA_KEY=your_alpaca_key
ALPACA_SECRET=your_alpaca_secret
ALPHA_VANTAGE_KEY=your_alpha_vantage_key
FINNHUB_KEY=your_finnhub_key
```

| Key | Where to get it |
|---|---|
| `NEWSAPI_KEY` | [newsapi.org](https://newsapi.org) — free tier |
| `ALPACA_KEY` / `ALPACA_SECRET` | [alpaca.markets](https://alpaca.markets) — free paper trading account |
| `ALPHA_VANTAGE_KEY` | [alphavantage.co](https://www.alphavantage.co) — free tier |
| `FINNHUB_KEY` | [finnhub.io](https://finnhub.io) — free tier |

### 4. Install frontend dependencies

```bash
cd elegant_dashboard
pnpm install
```

---

## Running the Pipeline

Run these steps in order to build the full dataset and train the model from scratch:

```bash
# Step 1 — Fetch historical news (Alpaca/Benzinga, Jan 2025 → present)
python data/fetch_historical_news.py

# Step 2 — Run FinBERT sentiment + extract embeddings
python nlp/finbert_sentiment.py

# Step 3 — Engineer features and merge with price data
python ml/features.py

# Step 4 — Train XGBoost model
python ml/model.py
```

> **Note:** Step 2 downloads ProsusAI/finbert (~440MB) on first run. Steps 2–3 take ~10–20 minutes depending on your machine.

To refresh data daily (recommended for live use):

```bash
python data/scraper.py && python nlp/finbert_sentiment.py && python ml/features.py
```

---

## Running the Dashboard

### Start the backend

```bash
# From MarketLens/ root
uvicorn app.api:app --reload --port 8000
```

API will be available at `http://localhost:8000`. You can explore endpoints at `http://localhost:8000/docs`.

### Start the frontend

```bash
cd elegant_dashboard
pnpm dev
```

Dashboard will open at `http://localhost:5173`.

### Dashboard Pages

| Page | Description |
|---|---|
| **Overview** | Live sentiment heatmap across all tickers + today's trading signals |
| **News Feed** | Latest articles with per-article FinBERT sentiment scores |
| **Sentiment Trends** | Time-series sentiment charts per ticker |
| **Predictions** | Model prediction history and confidence scores |
| **Try It Yourself** | Paste any headline → get real-time FinBERT sentiment |

---

## Key Design Decisions

**TimeSeriesSplit over random split**
Financial data is temporal. A random train/test split would let the model "see the future" during training (lookahead bias). TimeSeriesSplit always trains on past data and evaluates on future data — the only honest evaluation method for time-series prediction.

**XGBoost over LSTM**
LSTMs are powerful for sequences but require large datasets to generalise. With ~1,687 rows after aggregation, LSTM consistently overfit. XGBoost on tabular features with proper regularisation gave more stable and interpretable results.

**Cross-ticker features as top predictors**
The strongest features were cross-ticker signals (`market_sentiment_std`, `market_negative_count`) rather than individual stock sentiment. This suggests that *market-wide sentiment divergence* — not just a single stock's news — drives short-term price movements.

**Data quality over model complexity**
Switching from Alpha Vantage (25 free API calls/day → ~1,100 articles) to Alpaca/Benzinga (~17,500 articles) improved accuracy more than any model change. Garbage in, garbage out.

---

## Tech Stack

| Layer | Technology |
|---|---|
| News data | Alpaca/Benzinga API, NewsAPI, Google RSS |
| Price data | yfinance |
| NLP | ProsusAI/FinBERT (HuggingFace Transformers) |
| ML | XGBoost, scikit-learn (PCA, StandardScaler) |
| Backend | FastAPI, Uvicorn |
| Frontend | React, Vite, TypeScript, Tailwind CSS |
| Environment | Python 3.13, macOS ARM (Apple Silicon) |
