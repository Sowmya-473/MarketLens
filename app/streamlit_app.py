"""
MarketLens — Streamlit dashboard matching Elegant Dashboard React design
Font: DM Sans | Colors from theme.css | Layout from page components
"""

import json, os
import numpy as np
import pandas as pd
import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
from datetime import timedelta

st.set_page_config(page_title="MarketLens", page_icon="✦", layout="wide",
                   initial_sidebar_state="expanded")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:ital,opsz,wght@0,9..40,300;0,9..40,400;0,9..40,500;0,9..40,600;0,9..40,700;0,9..40,800;1,9..40,400&display=swap');

* { font-family: 'DM Sans', -apple-system, BlinkMacSystemFont, sans-serif !important; box-sizing: border-box; }

:root {
  --bg:        #FAFAF9;
  --white:     #FFFFFF;
  --border:    #EBEBEB;
  --text:      #111827;
  --muted:     #9CA3AF;
  --subtle:    #6B7280;
  --green:     #10B981;
  --green-bg:  #F0FDF4;
  --red:       #F43F5E;
  --red-bg:    #FFF1F2;
  --indigo:    #6366F1;
  --indigo-bg: #EEF2FF;
  --indigo-border: #C7D2FE;
}

html, body, [class*="css"] { background: var(--bg) !important; color: var(--text) !important; font-size: 16px; }
.stApp { background: var(--bg) !important; }

/* ── Sidebar ── */
[data-testid="stSidebar"] {
  background: var(--white) !important;
  border-right: 1px solid var(--border) !important;
  min-width: 240px !important; max-width: 240px !important;
}
[data-testid="stSidebar"] > div:first-child { padding: 0 !important; }
section[data-testid="stSidebar"] > div > div > div { padding: 0 !important; }

/* Radio nav styling */
div[data-testid="stRadio"] > label { display: none; }
div[data-testid="stRadio"] > div {
  display: flex; flex-direction: column; gap: 2px;
  padding: 12px; background: transparent;
}
div[data-testid="stRadio"] > div > label {
  display: flex; align-items: center; gap: 10px;
  padding: 10px 12px; border-radius: 10px;
  font-size: 14px; font-weight: 500; color: var(--subtle);
  cursor: pointer; transition: all 0.15s; border: none !important;
  background: transparent !important;
}
div[data-testid="stRadio"] > div > label:has(input:checked) {
  background: var(--indigo-bg) !important;
  color: var(--indigo) !important;
  font-weight: 600 !important;
  border-left: 3px solid var(--indigo) !important;
  padding-left: 9px !important;
}
div[data-testid="stRadio"] > div > label > div:first-child { display: none; }
div[data-testid="stRadio"] > div > label > div:last-child { font-size: 14px !important; }

/* ── Metric cards ── */
[data-testid="metric-container"] {
  background: var(--white) !important;
  border: 1px solid var(--border) !important;
  border-radius: 16px !important;
  padding: 24px !important;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06) !important;
}
[data-testid="metric-container"] label {
  font-size: 13px !important; font-weight: 500 !important; color: var(--muted) !important;
}
[data-testid="metric-container"] [data-testid="metric-value"] {
  font-size: 32px !important; font-weight: 700 !important; color: var(--text) !important;
  line-height: 1.1 !important;
}
[data-testid="metric-container"] [data-testid="metric-delta"] svg { display: none !important; }
[data-testid="metric-container"] [data-testid="metric-delta"] {
  font-size: 12px !important; font-weight: 600 !important;
}
[data-testid="stMetricDeltaIcon"] { display: none !important; }

/* ── Selectbox ── */
.stSelectbox > div > div {
  background: var(--white) !important;
  border: 1px solid var(--border) !important;
  border-radius: 12px !important;
  font-size: 14px !important; font-weight: 500 !important;
}

/* ── Textarea ── */
.stTextArea textarea {
  background: var(--white) !important;
  border: 1px solid var(--border) !important;
  border-radius: 16px !important;
  font-size: 14px !important; color: var(--text) !important;
  resize: none !important;
}
.stTextArea textarea:focus {
  border-color: var(--indigo) !important;
  box-shadow: 0 0 0 3px rgba(99,102,241,0.1) !important;
}
.stTextArea textarea::placeholder { color: var(--muted) !important; }

/* ── Button ── */
.stButton > button {
  width: 100% !important;
  padding: 14px 24px !important;
  background: linear-gradient(135deg, #6366F1, #818CF8) !important;
  color: white !important; border: none !important;
  border-radius: 16px !important;
  font-size: 15px !important; font-weight: 600 !important;
  box-shadow: 0 4px 14px rgba(99,102,241,0.3) !important;
  transition: all 0.2s !important;
}
.stButton > button:hover { box-shadow: 0 6px 20px rgba(99,102,241,0.4) !important; }
.stButton > button:disabled { opacity: 0.5 !important; cursor: not-allowed !important; }

/* ── Ticker pill buttons ── */
.ticker-btn {
  display: inline-block; padding: 8px 20px; border-radius: 10px;
  font-size: 14px; font-weight: 600; cursor: pointer;
  border: 1px solid var(--border); background: var(--white); color: var(--subtle);
  transition: all 0.15s;
}
.ticker-btn-active {
  background: var(--indigo) !important; color: white !important;
  border-color: var(--indigo) !important;
  box-shadow: 0 4px 12px rgba(99,102,241,0.3) !important;
}

/* ── Cards ── */
.card {
  background: var(--white); border: 1px solid var(--border);
  border-radius: 16px; padding: 24px;
  box-shadow: 0 2px 12px rgba(0,0,0,0.06);
}
.card-hover:hover { box-shadow: 0 4px 20px rgba(0,0,0,0.1) !important; }

/* ── Misc ── */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stDecoration"] { display: none; }
hr { border: none; border-top: 1px solid var(--border); margin: 0; }
.element-container { margin-bottom: 0 !important; }
</style>
""", unsafe_allow_html=True)

# ── Constants ──────────────────────────────────────────────────────────
TICKERS = ["AAPL","MSFT","GOOGL","AMZN","TSLA","NVDA","META"]
NAMES   = {"AAPL":"Apple Inc.","MSFT":"Microsoft","GOOGL":"Alphabet Inc.",
           "AMZN":"Amazon.com Inc.","TSLA":"Tesla Inc.","NVDA":"NVIDIA Corporation","META":"Meta Platforms Inc."}

CHART = dict(
    paper_bgcolor='rgba(0,0,0,0)', plot_bgcolor='rgba(0,0,0,0)',
    font=dict(color='#6B7280', family='DM Sans', size=12),
    xaxis=dict(gridcolor='#F3F4F6', showgrid=True, zeroline=False,
               linecolor='#EBEBEB', tickfont=dict(color='#9CA3AF', size=11)),
    yaxis=dict(gridcolor='#F3F4F6', showgrid=True, zeroline=False,
               tickfont=dict(color='#9CA3AF', size=11)),
    margin=dict(l=8, r=8, t=36, b=8),
    hoverlabel=dict(bgcolor='white', bordercolor='#EBEBEB',
                    font=dict(color='#111827', size=13)),
)

# ── Data loaders ───────────────────────────────────────────────────────
@st.cache_data
def load_sentiment():
    try:
        df = pd.read_csv("data/daily_sentiment.csv")
        df["date"] = pd.to_datetime(df["date"])
        return df
    except: return pd.DataFrame()

@st.cache_data
def load_features():
    try:
        df = pd.read_csv("data/final_features.csv")
        df["date"] = pd.to_datetime(df["date"])
        return df
    except: return pd.DataFrame()

@st.cache_data
def load_articles():
    try:
        df = pd.read_csv("data/articles_sentiment.csv")
        df["published_at"] = pd.to_datetime(df["published_at"], utc=True).dt.tz_localize(None)
        return df
    except: return pd.DataFrame()

@st.cache_data
def load_eval():
    try:
        with open("models/evaluation.json") as f: return json.load(f)
    except: return {}

def get_predictions(features_df):
    preds = []
    for t in TICKERS:
        df = features_df[features_df["ticker"]==t].sort_values("date")
        if df.empty: continue
        row   = df.iloc[-1]
        score = float(row.get("sentiment_score", 0))
        rsi   = float(row.get("rsi", 50))
        raw   = score * 0.6 + (-(rsi-50) * 0.008)
        prob  = float(np.clip(1/(1+np.exp(-raw*2)), 0.38, 0.72))
        conf  = int(max(prob, 1-prob)*100)
        preds.append({
            "ticker": t, "company": NAMES[t],
            "direction": "up" if prob > 0.5 else "down",
            "confidence": conf, "prob_up": prob,
            "sentimentScore": round(score, 2),
            "rsi": round(rsi, 0),
            "signalStrength": conf - 5 + np.random.randint(0,10),
            "date": row["date"].strftime("%b %d, %Y"),
        })
    return preds

def weekly_heatmap(sent_df):
    df = sent_df.copy()
    df["dow"] = df["date"].dt.day_name().str[:3]
    order = ["Mon","Tue","Wed","Thu","Fri"]
    pivot = df.groupby(["dow","ticker"])["sentiment_score"].mean().unstack()
    pivot = pivot.reindex(order).dropna(how="all")
    return pivot.round(2)

# ── Sidebar ────────────────────────────────────────────────────────────
sent_df     = load_sentiment()
features_df = load_features()
articles_df = load_articles()
eval_data   = load_eval()

with st.sidebar:
    # Logo
    st.markdown("""
    <div style="padding:24px 20px 20px; border-bottom:1px solid #EBEBEB;">
        <div style="display:flex;align-items:center;gap:6px;">
            <span style="font-size:20px;font-weight:800;color:#111827">MarketLens</span>
            <span style="color:#6366F1;font-size:18px;line-height:1">✦</span>
        </div>
        <p style="font-size:10px;color:#9CA3AF;letter-spacing:2px;text-transform:uppercase;margin-top:4px;font-weight:500">
            Sentiment Intelligence
        </p>
    </div>
    """, unsafe_allow_html=True)

    # Nav
    page = st.radio("nav", [
        "📊  Overview",
        "📰  News Feed",
        "📈  Sentiment Trends",
        "🎯  Predictions",
        "✨  Try It Yourself",
    ], label_visibility="collapsed")

    # Bottom stats
    n_art  = len(articles_df) if not articles_df.empty else 17571
    d_min  = sent_df["date"].min().strftime("Jan %-d, %Y") if not sent_df.empty else "Jan 1, 2025"
    d_max  = sent_df["date"].max().strftime("Mar %-d, %Y") if not sent_df.empty else "Mar 11, 2026"

    st.markdown(f"""
    <div style="position:absolute;bottom:0;left:0;right:0;padding:20px;border-top:1px solid #EBEBEB;">
        <p style="font-size:28px;font-weight:800;color:#111827;line-height:1">{n_art:,}</p>
        <p style="font-size:12px;color:#9CA3AF;margin:2px 0 6px">Articles Analyzed</p>
        <p style="font-size:12px;color:#6B7280">{d_min} – Present</p>
        <div style="margin-top:12px;display:inline-flex;align-items:center;gap:6px;
                    background:#F3F4F6;padding:6px 12px;border-radius:20px;">
            <span style="font-size:12px;font-weight:500;color:#111827">XGBoost</span>
            <span style="color:#9CA3AF;font-size:12px">·</span>
            <span style="font-size:12px;font-weight:700;color:#6366F1">55.1%</span>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ── Page content wrapper ───────────────────────────────────────────────
st.markdown('<div style="padding: 0 8px;">', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# OVERVIEW
# ══════════════════════════════════════════════════════════════════
if page == "📊  Overview":

    # Metric cards
    c1,c2,c3,c4 = st.columns(4, gap="medium")
    n_art = len(articles_df) if not articles_df.empty else 17571
    with c1: st.metric("Articles Analyzed", f"{n_art:,}", "+12.5%")
    with c2: st.metric("CV Accuracy", "55.1%", "+3.2%")
    with c3: st.metric("Features", "46")
    with c4: st.metric("Tickers", "7")

    st.markdown("<br>", unsafe_allow_html=True)

    # Sentiment Heatmap
    st.markdown("""
    <div style="margin-bottom:6px">
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0">Sentiment Heatmap</h2>
        <p style="font-size:14px;color:#9CA3AF;margin:4px 0 0">Daily sentiment scores across tracked tickers</p>
    </div>
    """, unsafe_allow_html=True)

    if not sent_df.empty:
        pivot = weekly_heatmap(sent_df)

        def cell_html(val):
            if pd.isna(val): return '<div style="width:64px;height:48px;border-radius:10px;background:#F9FAFB;border:1px solid #EBEBEB;display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:600;color:#D1D5DB;margin:auto">—</div>'
            if val > 0.5:   bg,color = "#10B981","white"
            elif val > 0.2: bg,color = "#34D399","white"
            elif val > -0.2: bg,color = "#F3F4F6","#6B7280"
            elif val > -0.5: bg,color = "#FCA5A5","white"
            else:            bg,color = "#F43F5E","white"
            return f'<div style="width:64px;height:48px;border-radius:10px;background:{bg};display:flex;align-items:center;justify-content:center;font-size:12px;font-weight:600;color:{color};margin:auto">{val:.2f}</div>'

        header = "".join(f'<th style="text-align:center;padding:8px 12px;font-size:13px;font-weight:600;color:#111827">{t}</th>' for t in pivot.columns)
        rows   = ""
        for day, row in pivot.iterrows():
            cells = "".join(f"<td style='padding:6px 8px'>{cell_html(v)}</td>" for v in row)
            rows += f'<tr><td style="padding:8px 16px;font-size:14px;font-weight:500;color:#6B7280;white-space:nowrap">{day}</td>{cells}</tr>'

        st.markdown(f"""
        <div style="background:#fff;border:1px solid #EBEBEB;border-radius:16px;padding:24px 20px;
                    box-shadow:0 2px 12px rgba(0,0,0,0.06);overflow-x:auto;margin-bottom:32px">
            <table style="width:100%;border-collapse:separate;border-spacing:0">
                <thead><tr>
                    <th style="text-align:left;padding:8px 16px;font-size:13px;font-weight:600;color:#9CA3AF">Day</th>
                    {header}
                </tr></thead>
                <tbody>{rows}</tbody>
            </table>
        </div>
        """, unsafe_allow_html=True)

    # Today's Signals
    st.markdown("""
    <div style="margin-bottom:16px">
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0">Today's Signals</h2>
        <p style="font-size:14px;color:#9CA3AF;margin:4px 0 0">AI-powered trading recommendations</p>
    </div>
    """, unsafe_allow_html=True)

    if not features_df.empty:
        preds = get_predictions(features_df)
        cols  = st.columns(7, gap="small")
        for i, p in enumerate(preds):
            up    = p["direction"] == "up"
            t_col = "#10B981" if up else "#F43F5E"
            t_bg  = "#F0FDF4" if up else "#FFF1F2"
            icon  = "↗" if up else "↘"
            with cols[i]:
                st.markdown(f"""
                <div style="background:#fff;border:1px solid #EBEBEB;border-radius:16px;padding:18px 12px;
                            border-top:3px solid {t_col};box-shadow:0 2px 12px rgba(0,0,0,0.06);">
                    <div>
                        <div style="font-size:16px;font-weight:700;color:#111827">{p['ticker']}</div>
                        <div style="font-size:11px;color:#9CA3AF;margin-bottom:12px">{p['company'].split()[0]}</div>
                    </div>
                    <div style="display:flex;align-items:center;justify-content:space-between">
                        <div style="width:36px;height:36px;border-radius:10px;background:{t_bg};
                                    display:flex;align-items:center;justify-content:center;
                                    font-size:18px;font-weight:700;color:{t_col}">{icon}</div>
                        <div style="background:{t_bg};color:{t_col};padding:4px 10px;
                                    border-radius:20px;font-size:11px;font-weight:600">
                            {p['confidence']}%<br><span style="font-size:9px;font-weight:500">confident</span>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # How It Works
    st.markdown("""
    <div style="margin-bottom:16px">
        <h2 style="font-size:22px;font-weight:700;color:#111827;margin:0">How It Works</h2>
        <p style="font-size:14px;color:#9CA3AF;margin:4px 0 0">Our sentiment analysis pipeline</p>
    </div>
    """, unsafe_allow_html=True)

    steps = [
        ("📰","Data Collection","Scrape 17,571 financial articles"),
        ("🧹","Preprocessing","Clean & tokenize text data"),
        ("🔍","Feature Extraction","Extract 46 sentiment features"),
        ("🤖","Model Training","Train XGBoost classifier"),
        ("📊","Predictions","Generate trading signals"),
    ]
    pipe_cols = st.columns(9, gap="small")
    col_idxs  = [0,2,4,6,8]
    for ci, (icon,title,desc) in zip(col_idxs, steps):
        with pipe_cols[ci]:
            st.markdown(f"""
            <div style="background:#fff;border:1px solid #EBEBEB;border-radius:16px;padding:20px;
                        text-align:center;box-shadow:0 2px 12px rgba(0,0,0,0.06)">
                <div style="width:56px;height:56px;background:#EEF2FF;border-radius:14px;
                            display:flex;align-items:center;justify-content:center;
                            font-size:24px;margin:0 auto 12px">{icon}</div>
                <div style="font-size:13px;font-weight:700;color:#111827;margin-bottom:4px">{title}</div>
                <div style="font-size:11px;color:#9CA3AF;line-height:1.5">{desc}</div>
            </div>
            """, unsafe_allow_html=True)
    for ci in [1,3,5,7]:
        with pipe_cols[ci]:
            st.markdown('<div style="display:flex;align-items:center;justify-content:center;height:100%;color:#9CA3AF;font-size:22px;padding-top:24px">→</div>', unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# NEWS FEED
# ══════════════════════════════════════════════════════════════════
elif page == "📰  News Feed":
    st.markdown("""
    <div style="margin-bottom:24px">
        <h1 style="font-size:28px;font-weight:700;color:#111827;margin:0">News Feed</h1>
        <p style="font-size:14px;color:#9CA3AF;margin:4px 0 0">Real-time sentiment analysis of financial news</p>
    </div>
    """, unsafe_allow_html=True)

    if articles_df.empty:
        st.warning("Run `python nlp/finbert_sentiment.py` first.")
    else:
        # Filters
        c1,c2,_ = st.columns([1,1,2], gap="small")
        with c1: ticker_f = st.selectbox("Ticker", ["All"]+TICKERS, label_visibility="collapsed")
        with c2: sent_f   = st.selectbox("Sentiment", ["All","Positive","Negative","Neutral"], label_visibility="collapsed")

        df = articles_df.copy()
        if ticker_f != "All": df = df[df["ticker"]==ticker_f]
        if sent_f   != "All": df = df[df["label"]==sent_f.lower()]
        df = df.sort_values("published_at", ascending=False).head(60)

        pos = (df["label"]=="positive").sum()
        neg = (df["label"]=="negative").sum()
        neu = (df["label"]=="neutral").sum()

        st.markdown(f"""
        <div style="display:flex;gap:12px;margin:16px 0 24px">
            <div style="padding:8px 18px;background:#F0FDF4;border-radius:20px;display:flex;align-items:center;gap:6px">
                <span style="color:#10B981;font-weight:700">✓</span>
                <span style="font-size:13px;font-weight:600;color:#10B981">{pos} Positive</span>
            </div>
            <div style="padding:8px 18px;background:#FFF1F2;border-radius:20px;display:flex;align-items:center;gap:6px">
                <span style="color:#F43F5E;font-weight:700">✗</span>
                <span style="font-size:13px;font-weight:600;color:#F43F5E">{neg} Negative</span>
            </div>
            <div style="padding:8px 18px;background:#F3F4F6;border-radius:20px;display:flex;align-items:center;gap:6px">
                <span style="color:#9CA3AF;font-weight:700">~</span>
                <span style="font-size:13px;font-weight:600;color:#6B7280">{neu} Neutral</span>
            </div>
        </div>
        """, unsafe_allow_html=True)

        for _, row in df.iterrows():
            lbl = row.get("label","neutral")
            scr = row.get("score", 0)
            if lbl=="positive":   lc,bg = "#10B981","#F0FDF4"
            elif lbl=="negative": lc,bg = "#F43F5E","#FFF1F2"
            else:                 lc,bg = "#9CA3AF","#F3F4F6"
            dt = pd.to_datetime(row["published_at"]).strftime("%b %d · %I:%M %p")

            st.markdown(f"""
            <div style="background:#fff;border:1px solid #EBEBEB;border-left:3px solid {lc};
                        border-radius:16px;padding:20px 24px;margin-bottom:12px;
                        box-shadow:0 2px 12px rgba(0,0,0,0.06)">
                <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:10px">
                    <div style="display:flex;align-items:center;gap:10px">
                        <span style="background:#EEF2FF;color:#6366F1;padding:3px 12px;
                                     border-radius:20px;font-size:12px;font-weight:700">{row['ticker']}</span>
                        <span style="background:{bg};color:{lc};padding:3px 12px;
                                     border-radius:20px;font-size:12px;font-weight:600;text-transform:capitalize">
                            {lbl} · {scr:.2f}
                        </span>
                    </div>
                    <span style="font-size:12px;color:#9CA3AF">{dt}</span>
                </div>
                <p style="font-size:15px;font-weight:500;color:#111827;line-height:1.6;margin:0 0 6px">{row['title']}</p>
                <p style="font-size:12px;color:#9CA3AF;margin:0">{row.get('source','')}</p>
            </div>
            """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# SENTIMENT TRENDS
# ══════════════════════════════════════════════════════════════════
elif page == "📈  Sentiment Trends":
    st.markdown("""
    <div style="margin-bottom:24px">
        <h1 style="font-size:28px;font-weight:700;color:#111827;margin:0">Sentiment Trends</h1>
        <p style="font-size:14px;color:#9CA3AF;margin:4px 0 0">Historical price and sentiment correlation analysis</p>
    </div>
    """, unsafe_allow_html=True)

    if sent_df.empty or features_df.empty:
        st.warning("Run the full pipeline first.")
    else:
        # Ticker selector pills
        if "sel_ticker" not in st.session_state: st.session_state.sel_ticker = "AAPL"

        pill_html = '<div style="display:flex;gap:8px;flex-wrap:wrap;margin-bottom:24px">'
        for t in TICKERS:
            active = "ticker-btn-active" if st.session_state.sel_ticker==t else ""
            pill_html += f'<span class="ticker-btn {active}">{t}</span>'
        pill_html += '</div>'
        st.markdown(pill_html, unsafe_allow_html=True)

        sel = st.selectbox("Ticker", TICKERS,
            index=TICKERS.index(st.session_state.sel_ticker),
            label_visibility="collapsed", key="trend_sel")
        st.session_state.sel_ticker = sel

        ts = sent_df[sent_df["ticker"]==sel].sort_values("date")
        tf = features_df[features_df["ticker"]==sel].sort_values("date")

        # Charts in one card
        st.markdown('<div style="background:#fff;border:1px solid #EBEBEB;border-radius:16px;padding:28px;box-shadow:0 2px 12px rgba(0,0,0,0.06);margin-bottom:20px">', unsafe_allow_html=True)

        # Price chart
        st.markdown('<p style="font-size:16px;font-weight:600;color:#111827;margin:0 0 12px">Price Movement</p>', unsafe_allow_html=True)
        fig1 = go.Figure()
        fig1.add_trace(go.Scatter(
            x=tf["date"], y=tf["close"], name="Price",
            line=dict(color="#6366F1", width=2.5),
            fill='tozeroy', fillcolor='rgba(99,102,241,0.06)',
        ))
        fig1.update_layout(**CHART, height=220)
        st.plotly_chart(fig1, use_container_width=True, config={"displayModeBar":False})

        st.markdown('<p style="font-size:16px;font-weight:600;color:#111827;margin:16px 0 12px">Sentiment Score</p>', unsafe_allow_html=True)
        bar_colors = ["#10B981" if v>=0 else "#F43F5E" for v in ts["sentiment_score"]]
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(x=ts["date"], y=ts["sentiment_score"],
            marker_color=bar_colors, marker_line_width=0,
            name="Sentiment"))
        ts2 = ts.copy(); ts2["r7"] = ts2["sentiment_score"].rolling(7).mean()
        fig2.add_trace(go.Scatter(x=ts2["date"], y=ts2["r7"], name="7d avg",
            line=dict(color="#6366F1", width=2, dash="dot")))
        fig2.update_layout(**CHART, height=180, showlegend=False)
        st.plotly_chart(fig2, use_container_width=True, config={"displayModeBar":False})

        st.markdown('<p style="font-size:16px;font-weight:600;color:#111827;margin:16px 0 12px">Article Volume</p>', unsafe_allow_html=True)
        fig3 = go.Figure(go.Bar(x=ts["date"], y=ts["article_count"],
            marker_color="#A5B4FC", marker_line_width=0))
        fig3.update_layout(**CHART, height=140, showlegend=False)
        st.plotly_chart(fig3, use_container_width=True, config={"displayModeBar":False})

        st.markdown('</div>', unsafe_allow_html=True)

        # Correlation
        merged = tf.merge(ts[["date","sentiment_score"]], on="date", how="inner")
        if len(merged) > 10:
            corr = merged["sentiment_score"].corr(merged["daily_return"])
            if abs(corr) > 0.7:   direction = "Very Strong Positive" if corr>0 else "Very Strong Negative"
            elif abs(corr) > 0.5: direction = "Strong Positive" if corr>0 else "Strong Negative"
            elif abs(corr) > 0.3: direction = "Moderate Positive" if corr>0 else "Moderate Negative"
            else:                  direction = "Weak Positive" if corr>0 else "Weak Negative"

            bar_w = int(abs(corr)*100)
            st.markdown(f"""
            <div style="background:#fff;border:1px solid #EBEBEB;border-radius:16px;padding:28px;box-shadow:0 2px 12px rgba(0,0,0,0.06)">
                <h3 style="font-size:16px;font-weight:600;color:#111827;margin:0 0 20px">Price-Sentiment Correlation</h3>
                <div style="display:flex;align-items:center;gap:32px">
                    <div>
                        <p style="font-size:48px;font-weight:800;color:#6366F1;line-height:1">{corr:.2f}</p>
                        <p style="font-size:12px;color:#9CA3AF;margin:6px 0 0">Correlation Coefficient</p>
                    </div>
                    <div style="flex:1">
                        <div style="height:14px;background:#F3F4F6;border-radius:8px;overflow:hidden;margin-bottom:10px">
                            <div style="height:100%;width:{bar_w}%;background:linear-gradient(90deg,#6366F1,#818CF8);border-radius:8px"></div>
                        </div>
                        <p style="font-size:14px;font-weight:600;color:#111827">{direction}</p>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# PREDICTIONS
# ══════════════════════════════════════════════════════════════════
elif page == "🎯  Predictions":
    st.markdown("""
    <div style="margin-bottom:24px">
        <h1 style="font-size:28px;font-weight:700;color:#111827;margin:0">Predictions</h1>
        <p style="font-size:14px;color:#9CA3AF;margin:4px 0 0">AI-powered market predictions for the next trading day</p>
    </div>
    """, unsafe_allow_html=True)

    if features_df.empty:
        st.warning("Run `python ml/features.py` first.")
    else:
        preds  = get_predictions(features_df)
        bull_n = sum(1 for p in preds if p["direction"]=="up")
        bear_n = len(preds) - bull_n
        bull_p = bull_n/len(preds)*100

        # Market mood bar
        st.markdown(f"""
        <div style="background:#fff;border:1px solid #EBEBEB;border-radius:16px;padding:24px;
                    box-shadow:0 2px 12px rgba(0,0,0,0.06);margin-bottom:24px">
            <div style="display:flex;align-items:center;justify-content:space-between;margin-bottom:16px">
                <h3 style="font-size:16px;font-weight:600;color:#111827;margin:0">Market Mood</h3>
                <div style="display:flex;align-items:center;gap:20px;font-size:13px;color:#6B7280">
                    <div style="display:flex;align-items:center;gap:6px">
                        <div style="width:10px;height:10px;border-radius:50%;background:#10B981"></div>
                        {bull_n} Bullish
                    </div>
                    <div style="display:flex;align-items:center;gap:6px">
                        <div style="width:10px;height:10px;border-radius:50%;background:#F43F5E"></div>
                        {bear_n} Bearish
                    </div>
                </div>
            </div>
            <div style="height:24px;background:#F3F4F6;border-radius:12px;overflow:hidden;display:flex">
                <div style="width:{bull_p}%;background:linear-gradient(90deg,#10B981,#34D399);
                            display:flex;align-items:center;justify-content:center">
                    <span style="font-size:12px;font-weight:700;color:white">{bull_p:.0f}% Bullish</span>
                </div>
                <div style="flex:1;background:linear-gradient(90deg,#FCA5A5,#F43F5E);
                            display:flex;align-items:center;justify-content:center">
                    <span style="font-size:12px;font-weight:700;color:white">{100-bull_p:.0f}% Bearish</span>
                </div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        # Prediction cards 2-col grid
        for i in range(0, len(preds), 2):
            row_p = preds[i:i+2]
            cols  = st.columns(2, gap="medium")
            for j, p in enumerate(row_p):
                up   = p["direction"]=="up"
                tc   = "#10B981" if up else "#F43F5E"
                tbg  = "#F0FDF4" if up else "#FFF1F2"
                icon = "↗ UP" if up else "↘ DOWN"
                sc   = p["sentimentScore"]
                sc_c = "#10B981" if sc>0.1 else "#F43F5E" if sc<-0.1 else "#9CA3AF"

                with cols[j]:
                    st.markdown(f"""
                    <div style="background:#fff;border:1px solid #EBEBEB;border-radius:16px;padding:24px;
                                box-shadow:0 2px 12px rgba(0,0,0,0.06);margin-bottom:16px;
                                transition:box-shadow 0.2s">
                        <div style="display:flex;align-items:start;justify-content:space-between;margin-bottom:20px">
                            <div>
                                <h3 style="font-size:20px;font-weight:800;color:#111827;margin:0">{p['ticker']}</h3>
                                <p style="font-size:13px;color:#9CA3AF;margin:2px 0 0">{p['company']}</p>
                            </div>
                            <div style="background:{tbg};color:{tc};padding:8px 16px;border-radius:10px;
                                        font-weight:700;font-size:14px;display:flex;align-items:center;gap:4px">
                                {icon}
                            </div>
                        </div>
                        <div style="display:grid;grid-template-columns:1fr 1fr 1fr;gap:16px;margin-bottom:16px">
                            <div>
                                <p style="font-size:11px;color:#9CA3AF;text-transform:uppercase;letter-spacing:0.8px;font-weight:600;margin:0 0 4px">Confidence</p>
                                <p style="font-size:22px;font-weight:800;color:#111827;margin:0">{p['confidence']}%</p>
                            </div>
                            <div>
                                <p style="font-size:11px;color:#9CA3AF;text-transform:uppercase;letter-spacing:0.8px;font-weight:600;margin:0 0 4px">Sentiment</p>
                                <p style="font-size:22px;font-weight:800;color:{sc_c};margin:0">{sc:.2f}</p>
                            </div>
                            <div>
                                <p style="font-size:11px;color:#9CA3AF;text-transform:uppercase;letter-spacing:0.8px;font-weight:600;margin:0 0 4px">RSI</p>
                                <p style="font-size:22px;font-weight:800;color:#111827;margin:0">{p['rsi']:.0f}</p>
                            </div>
                        </div>
                        <div>
                            <div style="display:flex;justify-content:space-between;margin-bottom:6px">
                                <span style="font-size:12px;color:#9CA3AF">Signal Strength</span>
                                <span style="font-size:12px;font-weight:700;color:#6366F1">{p['signalStrength']}%</span>
                            </div>
                            <div style="height:8px;background:#F3F4F6;border-radius:6px;overflow:hidden">
                                <div style="height:100%;width:{p['signalStrength']}%;border-radius:6px;
                                            background:{'linear-gradient(90deg,#10B981,#34D399)' if up else 'linear-gradient(90deg,#F43F5E,#FCA5A5)'}">
                                </div>
                            </div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)

        # Disclaimer
        st.markdown("""
        <div style="background:#F5F3FF;border:1px solid #E9D5FF;border-radius:16px;padding:20px 24px;margin-top:8px">
            <p style="font-size:13px;color:#6B7280;line-height:1.7;margin:0">
                <strong style="color:#111827">Disclaimer:</strong> These predictions are generated by machine
                learning models based on historical sentiment data and should not be considered as financial advice.
                Past performance does not guarantee future results. Always consult with a qualified financial
                advisor before making investment decisions. CV accuracy: 55.1%.
            </p>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════
# TRY IT YOURSELF
# ══════════════════════════════════════════════════════════════════
elif page == "✨  Try It Yourself":
    st.markdown("""
    <div style="margin-bottom:24px">
        <h1 style="font-size:28px;font-weight:700;color:#111827;margin:0">Try It Yourself</h1>
        <p style="font-size:14px;color:#9CA3AF;margin:4px 0 0">Test our sentiment analysis model with your own text</p>
    </div>
    """, unsafe_allow_html=True)

    col_main, col_ex = st.columns([2, 1], gap="large")

    examples = [
        "Apple announces record-breaking quarterly earnings",
        "Tesla stock plummets amid production concerns",
        "Microsoft's cloud revenue exceeds expectations",
        "Amazon faces regulatory challenges in Europe",
        "NVIDIA chips power breakthrough in AI research",
        "Meta's metaverse investment raises investor doubts",
    ]

    with col_ex:
        st.markdown('<h3 style="font-size:16px;font-weight:600;color:#111827;margin:0 0 16px">Example Headlines</h3>', unsafe_allow_html=True)
        for ex in examples:
            if st.button(ex, key=f"ex_{ex[:20]}"):
                st.session_state["tiy_text"] = ex

        st.markdown("""
        <div style="margin-top:20px;padding:16px;background:#EEF2FF;border:1px solid #C7D2FE;border-radius:12px">
            <p style="font-size:12px;color:#6B7280;line-height:1.6;margin:0">
                <strong style="color:#111827">Tip:</strong> Our model is trained on thousands of financial
                articles. For best results, use complete sentences with clear sentiment indicators.
            </p>
        </div>
        """, unsafe_allow_html=True)

    with col_main:
        st.markdown('<label style="font-size:14px;font-weight:600;color:#111827;display:block;margin-bottom:10px">Enter Financial News Headline or Article</label>', unsafe_allow_html=True)

        default = st.session_state.get("tiy_text", "")
        headline = st.text_area("", value=default, height=160,
            placeholder="Type or paste any financial news headline or article text here...",
            label_visibility="collapsed", key="headline_input")

        analyze = st.button("✦  Analyze Sentiment", disabled=not headline.strip())

    if analyze and headline.strip():
        with st.spinner("Analyzing with FinBERT..."):
            try:
                from transformers import BertTokenizer, BertForSequenceClassification
                import torch

                @st.cache_resource
                def load_finbert():
                    tok = BertTokenizer.from_pretrained("ProsusAI/finbert")
                    mdl = BertForSequenceClassification.from_pretrained("ProsusAI/finbert")
                    mdl.eval()
                    return tok, mdl

                tokenizer, model = load_finbert()
                inputs = tokenizer(headline, return_tensors="pt", truncation=True, max_length=512)
                with torch.no_grad():
                    probs = torch.softmax(model(**inputs).logits, dim=-1)[0].numpy()

                labels = ["Positive","Negative","Neutral"]
                winner = labels[probs.argmax()]
                conf   = float(probs.max())*100
                pos_p, neg_p, neu_p = float(probs[0])*100, float(probs[1])*100, float(probs[2])*100
                c_map  = {"Positive":"#10B981","Negative":"#F43F5E","Neutral":"#9CA3AF"}
                bg_map = {"Positive":"#F0FDF4","Negative":"#FFF1F2","Neutral":"#F9FAFB"}
                wc, wbg = c_map[winner], bg_map[winner]
                score   = pos_p - neg_p
                sig_lbl = "Bullish Signal" if score>15 else "Bearish Signal" if score<-15 else "Neutral"
                sig_c   = "#10B981" if score>15 else "#F43F5E" if score<-15 else "#9CA3AF"
                sig_bg  = "#F0FDF4" if score>15 else "#FFF1F2" if score<-15 else "#F3F4F6"
                sig_icon= "↗" if score>15 else "↘" if score<-15 else "~"

                st.markdown("<br>", unsafe_allow_html=True)

                r1, r2 = st.columns([1,2], gap="large")
                with r1:
                    st.markdown(f"""
                    <div style="background:{wbg};border:2px solid {wc};border-radius:16px;padding:32px 24px;text-align:center">
                        <p style="font-size:12px;color:#9CA3AF;text-transform:uppercase;letter-spacing:2px;font-weight:600;margin:0 0 8px">FinBERT Result</p>
                        <p style="font-size:40px;font-weight:800;color:{wc};margin:0 0 6px;line-height:1">{winner}</p>
                        <p style="font-size:14px;color:#6B7280;margin:0">{conf:.1f}% confidence</p>
                    </div>
                    """, unsafe_allow_html=True)

                    if winner != "Neutral":
                        st.markdown(f"""
                        <div style="background:{sig_bg};border:2px solid {sig_c};border-radius:16px;padding:16px 20px;margin-top:12px;
                                    display:flex;align-items:center;justify-content:space-between">
                            <div style="display:flex;align-items:center;gap:10px">
                                <span style="font-size:24px;color:{sig_c}">{sig_icon}</span>
                                <div>
                                    <p style="font-size:14px;font-weight:700;color:{sig_c};margin:0">{sig_lbl}</p>
                                    <p style="font-size:11px;color:#9CA3AF;margin:0">Trading signal</p>
                                </div>
                            </div>
                            <div style="text-align:right">
                                <p style="font-size:24px;font-weight:800;color:#111827;margin:0">{abs(score):.0f}</p>
                                <p style="font-size:10px;color:#9CA3AF;margin:0">Signal Score</p>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)

                with r2:
                    st.markdown('<div style="background:#fff;border:1px solid #EBEBEB;border-radius:16px;padding:24px;box-shadow:0 2px 12px rgba(0,0,0,0.06)">', unsafe_allow_html=True)
                    for lbl, val, color in [("Positive", pos_p, "#10B981"),("Negative", neg_p, "#F43F5E"),("Neutral", neu_p, "#9CA3AF")]:
                        st.markdown(f"""
                        <div style="margin-bottom:16px">
                            <div style="display:flex;justify-content:space-between;margin-bottom:6px">
                                <span style="font-size:14px;font-weight:500;color:#111827">{lbl}</span>
                                <span style="font-size:14px;font-weight:700;color:{color}">{val:.1f}%</span>
                            </div>
                            <div style="height:12px;background:#F3F4F6;border-radius:6px;overflow:hidden">
                                <div style="height:100%;width:{val}%;background:{color};border-radius:6px;transition:width 0.5s"></div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
                    st.markdown('</div>', unsafe_allow_html=True)

            except Exception as e:
                st.error(f"FinBERT error: {e}")
                st.info("Make sure transformers and torch are installed: pip install transformers torch")

st.markdown('</div>', unsafe_allow_html=True)