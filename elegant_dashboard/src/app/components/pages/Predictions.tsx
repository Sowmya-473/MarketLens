import { useEffect, useState } from 'react';
import { TrendingUp, TrendingDown } from 'lucide-react';
import { fetchPredictions, PredictionsData } from './api';

export function Predictions() {
  const [data, setData] = useState<PredictionsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPredictions().then(setData).finally(() => setLoading(false));
  }, []);

  if (loading) return (
    <div className="flex justify-center py-16">
      <div className="w-8 h-8 border-2 border-[#6366F1] border-t-transparent rounded-full animate-spin"/>
    </div>
  );

  if (!data) return null;
  const { predictions, bullishCount, bearishCount, bullishPercent } = data;

  return (
    <div className="max-w-[1400px]">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-[#111827] mb-2">Predictions</h1>
        <p className="text-[#9CA3AF]">AI-powered market predictions for the next trading day</p>
      </div>

      {/* Market mood */}
      <div className="bg-white border border-[#EBEBEB] rounded-2xl p-6 shadow-[0_2px_12px_rgba(0,0,0,0.06)] mb-8">
        <div className="flex items-center justify-between mb-4">
          <h3 className="text-lg font-semibold text-[#111827]">Market Mood</h3>
          <div className="flex items-center gap-4 text-sm">
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-[#10B981]"/>
              <span className="text-[#6B7280]">{bullishCount} Bullish</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-[#F43F5E]"/>
              <span className="text-[#6B7280]">{bearishCount} Bearish</span>
            </div>
          </div>
        </div>
        <div className="h-6 bg-[#F3F4F6] rounded-full overflow-hidden flex">
          <div className="bg-gradient-to-r from-[#10B981] to-[#34D399] flex items-center justify-center"
               style={{ width: `${bullishPercent}%` }}>
            {bullishPercent > 30 && <span className="text-xs font-semibold text-white">{bullishPercent.toFixed(0)}% Bullish</span>}
          </div>
          <div className="bg-gradient-to-r from-[#FCA5A5] to-[#F43F5E] flex items-center justify-center flex-1">
            {(100-bullishPercent) > 30 && <span className="text-xs font-semibold text-white">{(100-bullishPercent).toFixed(0)}% Bearish</span>}
          </div>
        </div>
      </div>

      {/* Cards */}
      <div className="grid grid-cols-2 gap-6 mb-8">
        {predictions.map(pred => {
          const up = pred.direction === 'up';
          const tc = up ? '#10B981' : '#F43F5E';
          const tbg = up ? '#F0FDF4' : '#FFF1F2';
          return (
            <div key={pred.ticker}
                 className="bg-white border border-[#EBEBEB] rounded-2xl p-6 shadow-[0_2px_12px_rgba(0,0,0,0.06)] hover:shadow-[0_4px_20px_rgba(0,0,0,0.1)] transition-shadow">
              <div className="flex items-start justify-between mb-4">
                <div>
                  <h3 className="text-xl font-bold text-[#111827]">{pred.ticker}</h3>
                  <p className="text-sm text-[#9CA3AF]">{pred.company}</p>
                </div>
                <div className="px-4 py-2 rounded-xl font-semibold flex items-center gap-2"
                     style={{ backgroundColor: tbg, color: tc }}>
                  {up ? <TrendingUp className="w-5 h-5"/> : <TrendingDown className="w-5 h-5"/>}
                  {up ? 'UP' : 'DOWN'}
                </div>
              </div>
              <div className="grid grid-cols-3 gap-4 mb-4">
                {[
                  { label: 'Confidence', value: `${pred.confidence}%` },
                  { label: 'Sentiment',  value: pred.sentimentScore.toFixed(2) },
                  { label: 'RSI',        value: pred.rsi.toString() },
                ].map(({ label, value }) => (
                  <div key={label}>
                    <p className="text-xs text-[#9CA3AF] mb-1">{label}</p>
                    <p className="text-lg font-bold text-[#111827]">{value}</p>
                  </div>
                ))}
              </div>
              <div>
                <div className="flex items-center justify-between mb-2">
                  <p className="text-xs text-[#9CA3AF]">Signal Strength</p>
                  <p className="text-xs font-semibold text-[#6366F1]">{pred.signalStrength}%</p>
                </div>
                <div className="h-2 bg-[#F3F4F6] rounded-full overflow-hidden">
                  <div className={`h-full rounded-full ${up ? 'bg-gradient-to-r from-[#10B981] to-[#34D399]' : 'bg-gradient-to-r from-[#F43F5E] to-[#FCA5A5]'}`}
                       style={{ width: `${pred.signalStrength}%` }}/>
                </div>
              </div>
            </div>
          );
        })}
      </div>

      <div className="bg-[#F5F3FF] border border-[#E9D5FF] rounded-2xl p-6">
        <p className="text-sm text-[#6B7280] leading-relaxed">
          <span className="font-semibold text-[#111827]">Disclaimer:</span> These predictions are generated
          by ML models based on historical sentiment data and should not be considered financial advice.
          CV accuracy: 55.1%. Always consult a qualified financial advisor before investing.
        </p>
      </div>
    </div>
  );
}
