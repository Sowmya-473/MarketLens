import { useState } from 'react';
import { Sparkles, TrendingUp, TrendingDown } from 'lucide-react';
import { analyzeText, AnalysisResult } from './api';

const examples = [
  "Apple announces record-breaking quarterly earnings",
  "Tesla stock plummets amid production concerns",
  "Microsoft's cloud revenue exceeds expectations",
  "Amazon faces regulatory challenges in Europe",
  "NVIDIA chips power breakthrough in AI research",
  "Meta's metaverse investment raises investor doubts",
];

export function TryItYourself() {
  const [text, setText] = useState('');
  const [result, setResult] = useState<AnalysisResult | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const analyze = async () => {
    if (!text.trim()) return;
    setLoading(true); setError(''); setResult(null);
    try {
      const r = await analyzeText(text);
      setResult(r);
    } catch {
      setError('Could not reach backend. Make sure uvicorn is running on port 8000.');
    } finally {
      setLoading(false);
    }
  };

  const sc = result?.sentiment;
  const tc = sc === 'positive' ? '#10B981' : sc === 'negative' ? '#F43F5E' : '#9CA3AF';
  const tbg = sc === 'positive' ? '#F0FDF4' : sc === 'negative' ? '#FFF1F2' : '#F9FAFB';

  return (
    <div className="max-w-[1200px]">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-[#111827] mb-2">Try It Yourself</h1>
        <p className="text-[#9CA3AF]">Test our FinBERT sentiment model with any financial headline</p>
      </div>

      <div className="grid grid-cols-3 gap-8">
        {/* Input */}
        <div className="col-span-2 space-y-6">
          <div>
            <label className="block text-sm font-semibold text-[#111827] mb-3">
              Enter Financial News Headline or Article
            </label>
            <textarea value={text} onChange={e => setText(e.target.value)}
              placeholder="Type or paste any financial news headline or article text here..."
              className="w-full h-48 px-4 py-3 bg-white border border-[#EBEBEB] rounded-2xl text-[#111827] placeholder:text-[#9CA3AF] focus:outline-none focus:ring-2 focus:ring-[#6366F1] resize-none text-sm"/>
          </div>

          <button onClick={analyze} disabled={!text.trim() || loading}
            className="w-full py-4 bg-gradient-to-r from-[#6366F1] to-[#818CF8] text-white font-semibold rounded-2xl hover:shadow-lg hover:shadow-[#6366F1]/30 transition-all disabled:opacity-50 disabled:cursor-not-allowed flex items-center justify-center gap-2">
            {loading ? (
              <><div className="w-5 h-5 border-2 border-white border-t-transparent rounded-full animate-spin"/>Analyzing...</>
            ) : (
              <><Sparkles className="w-5 h-5"/>Analyze Sentiment</>
            )}
          </button>

          {error && <p className="text-sm text-[#F43F5E] bg-[#FFF1F2] px-4 py-3 rounded-xl">{error}</p>}

          {result && (
            <div className="space-y-6">
              {/* Result card */}
              <div className="bg-white border border-[#EBEBEB] rounded-2xl p-8 shadow-[0_2px_12px_rgba(0,0,0,0.06)]">
                <div className="text-center mb-8">
                  <p className="text-6xl font-bold capitalize mb-3" style={{ color: tc }}>{result.sentiment}</p>
                  <p className="text-lg text-[#9CA3AF]">{result.confidence.toFixed(1)}% confidence</p>
                </div>

                {/* Probability bars */}
                {[
                  { label: 'Positive', value: result.probabilities.positive, color: '#10B981' },
                  { label: 'Negative', value: result.probabilities.negative, color: '#F43F5E' },
                  { label: 'Neutral',  value: result.probabilities.neutral,  color: '#9CA3AF' },
                ].map(({ label, value, color }) => (
                  <div key={label} className="mb-4">
                    <div className="flex items-center justify-between mb-2">
                      <span className="text-sm font-medium text-[#111827]">{label}</span>
                      <span className="text-sm font-semibold" style={{ color }}>{value.toFixed(1)}%</span>
                    </div>
                    <div className="h-3 bg-[#F3F4F6] rounded-full overflow-hidden">
                      <div className="h-full rounded-full transition-all duration-700"
                           style={{ width: `${value}%`, backgroundColor: color }}/>
                    </div>
                  </div>
                ))}
              </div>

              {/* Trading signal */}
              {result.signal !== 'neutral' && (
                <div className="border-2 rounded-2xl p-6"
                     style={{ backgroundColor: tbg, borderColor: tc }}>
                  <div className="flex items-center justify-between">
                    <div className="flex items-center gap-3">
                      {result.signal === 'bullish'
                        ? <TrendingUp className="w-8 h-8" style={{ color: tc }} strokeWidth={2.5}/>
                        : <TrendingDown className="w-8 h-8" style={{ color: tc }} strokeWidth={2.5}/>
                      }
                      <div>
                        <h3 className="text-xl font-bold capitalize" style={{ color: tc }}>
                          {result.signal} Signal
                        </h3>
                        <p className="text-sm text-[#6B7280]">Trading recommendation based on sentiment</p>
                      </div>
                    </div>
                    <div className="text-right">
                      <p className="text-3xl font-bold text-[#111827]">{result.signalScore.toFixed(0)}</p>
                      <p className="text-xs text-[#9CA3AF]">Signal Score</p>
                    </div>
                  </div>
                </div>
              )}
            </div>
          )}
        </div>

        {/* Examples */}
        <div>
          <h3 className="text-lg font-semibold text-[#111827] mb-4">Example Headlines</h3>
          <div className="space-y-3">
            {examples.map((ex, i) => (
              <button key={i} onClick={() => setText(ex)}
                className="w-full text-left px-4 py-3 bg-white border border-[#EBEBEB] rounded-xl text-sm text-[#6366F1] hover:bg-[#EEF2FF] hover:border-[#6366F1] transition-all">
                {ex}
              </button>
            ))}
          </div>
          <div className="mt-8 p-4 bg-[#EEF2FF] border border-[#C7D2FE] rounded-xl">
            <p className="text-xs text-[#6B7280] leading-relaxed">
              <span className="font-semibold text-[#111827]">Tip:</span> This calls your real FinBERT
              model via the FastAPI backend. Results are live, not mocked.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
}
