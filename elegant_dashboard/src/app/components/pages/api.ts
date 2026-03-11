// src/api.ts — typed API client for MarketLens FastAPI backend

const BASE = "http://localhost:8000/api";

// ── Types ──────────────────────────────────────────────────────────
export interface Signal {
  ticker: string; company: string; direction: "up" | "down";
  confidence: number; sentimentScore: number; rsi: number;
  signalStrength: number; date: string;
}
export interface HeatmapRow { day: string; [ticker: string]: number | string | null; }
export interface OverviewData {
  metrics: { articlesAnalyzed: number; cvAccuracy: number; features: number; tickers: number; dateRange: string; };
  heatmap: HeatmapRow[];
  signals: Signal[];
  modelInfo: { type: string; cvAccuracy: number; auc: number; };
}
export interface Article {
  id: number; ticker: string; headline: string; source: string;
  sentiment: "positive" | "negative" | "neutral"; score: number; date: string;
}
export interface NewsData {
  articles: Article[];
  counts: { positive: number; negative: number; neutral: number; };
}
export interface ChartPoint { date: string; price: number; sentiment: number; volume: number; }
export interface TrendsData {
  ticker: string;
  chartData: ChartPoint[];
  correlation: { value: number; direction: string; };
}
export interface PredictionsData {
  predictions: Signal[]; bullishCount: number; bearishCount: number; bullishPercent: number;
}
export interface AnalysisResult {
  sentiment: "positive" | "negative" | "neutral";
  confidence: number;
  probabilities: { positive: number; negative: number; neutral: number; };
  signal: "bullish" | "bearish" | "neutral";
  signalScore: number;
}

// ── Fetchers ───────────────────────────────────────────────────────
export async function fetchOverview(): Promise<OverviewData> {
  const res = await fetch(`${BASE}/overview`);
  return res.json();
}
export async function fetchNews(ticker = "All", sentiment = "All"): Promise<NewsData> {
  const res = await fetch(`${BASE}/news?ticker=${ticker}&sentiment=${sentiment}`);
  return res.json();
}
export async function fetchTrends(ticker: string): Promise<TrendsData> {
  const res = await fetch(`${BASE}/trends/${ticker}`);
  return res.json();
}
export async function fetchPredictions(): Promise<PredictionsData> {
  const res = await fetch(`${BASE}/predictions`);
  return res.json();
}
export async function analyzeText(text: string): Promise<AnalysisResult> {
  const res = await fetch(`${BASE}/analyze`, {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ text }),
  });
  return res.json();
}
