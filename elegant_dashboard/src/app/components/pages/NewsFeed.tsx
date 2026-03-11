import { useState, useEffect } from 'react';
import { Filter } from 'lucide-react';
import { fetchNews, NewsData } from './api';

const TICKERS = ['AAPL', 'TSLA', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA'];

function getSentimentColor(s: string) {
  return s === 'positive' ? '#10B981' : s === 'negative' ? '#F43F5E' : '#9CA3AF';
}
function getSentimentBg(s: string) {
  return s === 'positive' ? '#F0FDF4' : s === 'negative' ? '#FFF1F2' : '#F3F4F6';
}

export function NewsFeed() {
  const [data, setData] = useState<NewsData | null>(null);
  const [ticker, setTicker] = useState('All');
  const [sentiment, setSentiment] = useState('All');
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    fetchNews(ticker, sentiment)
      .then(setData)
      .finally(() => setLoading(false));
  }, [ticker, sentiment]);

  return (
    <div className="max-w-[1200px]">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-[#111827] mb-2">News Feed</h1>
        <p className="text-[#9CA3AF]">Real-time sentiment analysis of financial news</p>
      </div>

      {/* Filters */}
      <div className="flex items-center gap-4 mb-6">
        <div className="flex items-center gap-2">
          <Filter className="w-4 h-4 text-[#9CA3AF]" />
          <select value={ticker} onChange={e => setTicker(e.target.value)}
            className="px-4 py-2 bg-white border border-[#EBEBEB] rounded-xl text-sm font-medium text-[#111827] focus:outline-none focus:ring-2 focus:ring-[#6366F1]">
            <option value="All">All Tickers</option>
            {TICKERS.map(t => <option key={t}>{t}</option>)}
          </select>
        </div>
        <select value={sentiment} onChange={e => setSentiment(e.target.value)}
          className="px-4 py-2 bg-white border border-[#EBEBEB] rounded-xl text-sm font-medium text-[#111827] focus:outline-none focus:ring-2 focus:ring-[#6366F1]">
          <option value="All">All Sentiments</option>
          <option>Positive</option><option>Negative</option><option>Neutral</option>
        </select>
      </div>

      {/* Summary pills */}
      {data && (
        <div className="flex items-center gap-4 mb-8">
          <div className="px-4 py-2 bg-[#F0FDF4] rounded-full flex items-center gap-2">
            <span className="text-[#10B981] font-semibold">✓</span>
            <span className="text-sm font-semibold text-[#10B981]">{data.counts.positive} Positive</span>
          </div>
          <div className="px-4 py-2 bg-[#FFF1F2] rounded-full flex items-center gap-2">
            <span className="text-[#F43F5E] font-semibold">✗</span>
            <span className="text-sm font-semibold text-[#F43F5E]">{data.counts.negative} Negative</span>
          </div>
          <div className="px-4 py-2 bg-[#F3F4F6] rounded-full flex items-center gap-2">
            <span className="text-[#9CA3AF] font-semibold">~</span>
            <span className="text-sm font-semibold text-[#6B7280]">{data.counts.neutral} Neutral</span>
          </div>
        </div>
      )}

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="w-8 h-8 border-2 border-[#6366F1] border-t-transparent rounded-full animate-spin" />
        </div>
      ) : (
        <div className="space-y-4">
          {data?.articles.map((article, i) => (
            <div key={i} className="bg-white border border-[#EBEBEB] rounded-2xl p-6 shadow-[0_2px_12px_rgba(0,0,0,0.06)] border-l-[3px]"
                 style={{ borderLeftColor: getSentimentColor(article.sentiment) }}>
              <div className="flex items-start justify-between mb-3">
                <div className="flex items-center gap-3">
                  <span className="px-3 py-1 bg-[#EEF2FF] text-[#6366F1] rounded-full text-xs font-semibold">
                    {article.ticker}
                  </span>
                  <span className="px-3 py-1 rounded-full text-xs font-semibold capitalize"
                        style={{ backgroundColor: getSentimentBg(article.sentiment), color: getSentimentColor(article.sentiment) }}>
                    {article.sentiment} · {article.score.toFixed(2)}
                  </span>
                </div>
                <span className="text-sm text-[#9CA3AF]">{article.date}</span>
              </div>
              <h3 className="text-[15px] font-medium text-[#111827] mb-2 leading-relaxed">{article.headline}</h3>
              <p className="text-sm text-[#9CA3AF]">{article.source}</p>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
