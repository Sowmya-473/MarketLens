import { useEffect, useState } from 'react';
import { StockCard } from '../StockCard';
import { fetchOverview, OverviewData } from './api';

const TICKERS = ['AAPL', 'TSLA', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA'];

// Auto-refresh interval in milliseconds
// WHY: Instead of user manually reloading, we poll the backend
// every 60 seconds. The backend reads from CSVs which get updated
// when you re-run the scraper + finbert pipeline.
const REFRESH_INTERVAL_MS = 60_000; // 60 seconds

function getHeatmapColor(value: number | null) {
  if (value === null || value === undefined || isNaN(value)) {
    return { bg: '#F3F4F6', color: '#9CA3AF', text: '—' };
  }
  const text = value.toFixed(2);
  if (value >= 0.3)   return { bg: '#059669', color: '#ffffff', text };
  if (value >= 0.1)   return { bg: '#34D399', color: '#065F46', text };
  if (value >= 0.02)  return { bg: '#A7F3D0', color: '#065F46', text };
  if (value >= -0.02) return { bg: '#F3F4F6', color: '#6B7280', text };
  if (value >= -0.1)  return { bg: '#FED7AA', color: '#9A3412', text };
  if (value >= -0.3)  return { bg: '#FCA5A5', color: '#991B1B', text };
  return                { bg: '#EF4444', color: '#ffffff', text };
}

const pipelineSteps = [
  { icon: '📰', title: 'Data Collection',    description: '17,571 financial articles from Alpaca/Benzinga' },
  { icon: '🧠', title: 'FinBERT NLP',        description: 'Finance-specific sentiment + embeddings' },
  { icon: '🔍', title: 'Feature Engineering',description: '46 features: lag sentiment, cross-ticker signals' },
  { icon: '🤖', title: 'XGBoost Model',      description: '55.1% CV accuracy, time-based validation' },
  { icon: '📊', title: 'Live Predictions',   description: 'Auto-refreshes every 60 seconds' },
];

export function Overview() {
  const [data, setData]       = useState<OverviewData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError]     = useState<string | null>(null);
  const [lastUpdated, setLastUpdated] = useState<string>('');
  const [refreshing, setRefreshing]   = useState(false);

  // ── Fetch function (reused for first load + interval)
  const loadData = async (isRefresh = false) => {
    if (isRefresh) setRefreshing(true);
    try {
      const result = await fetchOverview();
      setData(result);
      setLastUpdated(new Date().toLocaleTimeString());
      setError(null);
    } catch {
      if (!isRefresh) {
        setError("Backend not running. Start it with: uvicorn app.api:app --reload --port 8000");
      }
    } finally {
      setLoading(false);
      setRefreshing(false);
    }
  };

  // ── Initial load
  useEffect(() => { loadData(); }, []);

  // ── Auto-refresh every 60 seconds
  // WHY INTERVAL IN useEffect:
  // We register a setInterval that calls loadData() every 60s.
  // The cleanup function (return) clears it when the component
  // unmounts — prevents memory leaks if user navigates away.
  useEffect(() => {
    const interval = setInterval(() => loadData(true), REFRESH_INTERVAL_MS);
    return () => clearInterval(interval);
  }, []);

  if (loading) return (
    <div className="flex items-center justify-center h-64">
      <div className="flex flex-col items-center gap-3">
        <div className="w-8 h-8 border-2 border-[#6366F1] border-t-transparent rounded-full animate-spin" />
        <p className="text-sm text-[#9CA3AF]">Loading live data...</p>
      </div>
    </div>
  );

  if (error) return (
    <div className="bg-[#FFF1F2] border border-[#FCA5A5] rounded-2xl p-6">
      <p className="font-semibold text-[#F43F5E] mb-1">Backend not running</p>
      <p className="text-sm text-[#6B7280] font-mono">{error}</p>
    </div>
  );

  const { heatmap, signals } = data!;

  return (
    <div className="max-w-[1400px]">

      {/* ── Live status bar ── */}
      <div className="flex items-center justify-between mb-10">
        <div>
          <h1 className="text-3xl font-bold text-[#111827]">Market Overview</h1>
          <p className="text-[#9CA3AF] mt-1">Real-time sentiment intelligence across 7 tickers</p>
        </div>
        <div className="flex items-center gap-3">
          {/* Pulsing live dot */}
          <div className="flex items-center gap-2 bg-white border border-[#EBEBEB] rounded-full px-4 py-2 shadow-sm">
            <span className="relative flex h-2 w-2">
              <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-[#10B981] opacity-75" />
              <span className="relative inline-flex rounded-full h-2 w-2 bg-[#10B981]" />
            </span>
            <span className="text-xs font-medium text-[#6B7280]">Live</span>
          </div>
          {/* Last updated */}
          <div className="flex items-center gap-2 bg-white border border-[#EBEBEB] rounded-full px-4 py-2 shadow-sm">
            {refreshing && (
              <div className="w-3 h-3 border border-[#6366F1] border-t-transparent rounded-full animate-spin" />
            )}
            <span className="text-xs text-[#9CA3AF]">
              Updated {lastUpdated || '—'}
            </span>
          </div>
          {/* Manual refresh button */}
          <button
            onClick={() => loadData(true)}
            className="flex items-center gap-2 bg-[#6366F1] text-white text-xs font-medium px-4 py-2 rounded-full hover:bg-[#4F46E5] transition-colors"
          >
            ↻ Refresh Now
          </button>
        </div>
      </div>

      {/* ── Sentiment Heatmap ── */}
      <div className="mb-12">
        <div className="flex items-center justify-between mb-4">
          <div>
            <h2 className="text-2xl font-bold text-[#111827] mb-1">Sentiment Heatmap</h2>
            <p className="text-[#9CA3AF] text-sm">Average daily sentiment scores by day of week</p>
          </div>
          {/* Legend */}
          <div className="flex items-center gap-2">
            <span className="text-xs text-[#9CA3AF]">Bearish</span>
            {['#EF4444','#FCA5A5','#FED7AA','#F3F4F6','#A7F3D0','#34D399','#059669'].map(bg => (
              <div key={bg} className="w-5 h-5 rounded" style={{ backgroundColor: bg }} />
            ))}
            <span className="text-xs text-[#9CA3AF]">Bullish</span>
          </div>
        </div>

        <div className="bg-white border border-[#EBEBEB] rounded-2xl p-8 shadow-[0_2px_12px_rgba(0,0,0,0.06)]">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr>
                  <th className="text-left pb-4 pr-8 text-sm font-semibold text-[#9CA3AF]">Day</th>
                  {TICKERS.map(t => (
                    <th key={t} className="text-center pb-4 px-3 text-sm font-semibold text-[#111827]">{t}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {heatmap.map((row, idx) => (
                  <tr key={idx}>
                    <td className="py-3 pr-8 text-sm font-medium text-[#6B7280]">{row.day}</td>
                    {TICKERS.map(t => {
                      const { bg, color, text } = getHeatmapColor(row[t] as number | null);
                      return (
                        <td key={t} className="py-3 px-3">
                          <div
                            className="w-16 h-12 rounded-xl flex items-center justify-center mx-auto transition-all duration-200 hover:scale-110 cursor-default"
                            style={{ backgroundColor: bg }}
                            title={`${t} on ${row.day}: ${text}`}
                          >
                            <span className="text-xs font-semibold" style={{ color }}>{text}</span>
                          </div>
                        </td>
                      );
                    })}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>

      {/* ── Today's Signals ── */}
      <div className="mb-12">
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-[#111827] mb-1">Today's Signals</h2>
          <p className="text-[#9CA3AF] text-sm">AI-powered trading recommendations · {signals[0]?.date}</p>
        </div>
        <div className="grid grid-cols-7 gap-4">
          {signals.map(s => (
            <StockCard key={s.ticker} ticker={s.ticker} company={s.company}
                       direction={s.direction} confidence={s.confidence} />
          ))}
        </div>
      </div>

      {/* ── Pipeline ── */}
      <div>
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-[#111827] mb-1">How It Works</h2>
          <p className="text-[#9CA3AF] text-sm">End-to-end sentiment analysis pipeline</p>
        </div>
        <div className="bg-white border border-[#EBEBEB] rounded-2xl p-8 shadow-[0_2px_12px_rgba(0,0,0,0.06)]">
          <div className="flex items-start justify-between gap-4">
            {pipelineSteps.map((step, idx) => (
              <div key={idx} className="flex-1 flex items-start gap-4">
                <div className="flex flex-col items-center flex-1">
                  <div className="w-16 h-16 bg-[#EEF2FF] rounded-2xl flex items-center justify-center mb-4 text-2xl">
                    {step.icon}
                  </div>
                  <h3 className="font-semibold text-[#111827] mb-2 text-center text-sm">{step.title}</h3>
                  <p className="text-xs text-[#9CA3AF] text-center leading-relaxed">{step.description}</p>
                </div>
                {idx < pipelineSteps.length - 1 && (
                  <div className="flex items-center pt-8">
                    <span className="text-[#D1D5DB] text-2xl">→</span>
                  </div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

    </div>
  );
}