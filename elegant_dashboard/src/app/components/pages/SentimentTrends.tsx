import { useState, useEffect } from 'react';
import { AreaChart, Area, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { fetchTrends, TrendsData } from './api';

const TICKERS = ['AAPL', 'TSLA', 'MSFT', 'GOOGL', 'AMZN', 'META', 'NVDA'];

export function SentimentTrends() {
  const [selected, setSelected] = useState('AAPL');
  const [data, setData] = useState<TrendsData | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    setLoading(true);
    fetchTrends(selected).then(setData).finally(() => setLoading(false));
  }, [selected]);

  const tooltipStyle = {
    backgroundColor: 'white', border: '1px solid #EBEBEB',
    borderRadius: '12px', padding: '8px 12px',
  };

  return (
    <div className="max-w-[1400px]">
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-[#111827] mb-2">Sentiment Trends</h1>
        <p className="text-[#9CA3AF]">Historical price and sentiment correlation analysis</p>
      </div>

      {/* Ticker pills */}
      <div className="flex gap-2 mb-8 flex-wrap">
        {TICKERS.map(t => (
          <button key={t} onClick={() => setSelected(t)}
            className={`px-6 py-2.5 rounded-xl font-semibold transition-all text-sm
              ${selected === t
                ? 'bg-[#6366F1] text-white shadow-lg shadow-[#6366F1]/30'
                : 'bg-white text-[#6B7280] border border-[#EBEBEB] hover:border-[#6366F1]'}`}>
            {t}
          </button>
        ))}
      </div>

      {loading ? (
        <div className="flex justify-center py-16">
          <div className="w-8 h-8 border-2 border-[#6366F1] border-t-transparent rounded-full animate-spin" />
        </div>
      ) : data && (
        <>
          <div className="bg-white border border-[#EBEBEB] rounded-2xl p-8 shadow-[0_2px_12px_rgba(0,0,0,0.06)] mb-6">
            {/* Price */}
            <h3 className="text-lg font-semibold text-[#111827] mb-4">Price Movement</h3>
            <ResponsiveContainer width="100%" height={250}>
              <AreaChart data={data.chartData}>
                <defs>
                  <linearGradient id="priceGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="5%"  stopColor="#6366F1" stopOpacity={0.15}/>
                    <stop offset="95%" stopColor="#6366F1" stopOpacity={0}/>
                  </linearGradient>
                </defs>
                <CartesianGrid strokeDasharray="3 3" stroke="#EBEBEB" vertical={false}/>
                <XAxis dataKey="date" stroke="#9CA3AF" fontSize={12}/>
                <YAxis stroke="#9CA3AF" fontSize={12}/>
                <Tooltip contentStyle={tooltipStyle}/>
                <Area type="monotone" dataKey="price" stroke="#6366F1" strokeWidth={2.5} fill="url(#priceGrad)"/>
              </AreaChart>
            </ResponsiveContainer>

            {/* Sentiment */}
            <h3 className="text-lg font-semibold text-[#111827] mb-4 mt-8">Sentiment Score</h3>
            <ResponsiveContainer width="100%" height={180}>
              <BarChart data={data.chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#EBEBEB" vertical={false}/>
                <XAxis dataKey="date" stroke="#9CA3AF" fontSize={12}/>
                <YAxis stroke="#9CA3AF" fontSize={12} domain={[-1,1]}/>
                <Tooltip contentStyle={tooltipStyle}/>
                <Bar dataKey="sentiment" radius={[8,8,0,0]}
                     fill="#10B981"
                     label={false} />
              </BarChart>
            </ResponsiveContainer>

            {/* Volume */}
            <h3 className="text-lg font-semibold text-[#111827] mb-4 mt-8">Article Volume</h3>
            <ResponsiveContainer width="100%" height={150}>
              <BarChart data={data.chartData}>
                <CartesianGrid strokeDasharray="3 3" stroke="#EBEBEB" vertical={false}/>
                <XAxis dataKey="date" stroke="#9CA3AF" fontSize={12}/>
                <YAxis stroke="#9CA3AF" fontSize={12}/>
                <Tooltip contentStyle={tooltipStyle}/>
                <Bar dataKey="volume" fill="#A5B4FC" radius={[6,6,0,0]}/>
              </BarChart>
            </ResponsiveContainer>
          </div>

          {/* Correlation */}
          <div className="bg-white border border-[#EBEBEB] rounded-2xl p-8 shadow-[0_2px_12px_rgba(0,0,0,0.06)]">
            <h3 className="text-lg font-semibold text-[#111827] mb-4">Price-Sentiment Correlation</h3>
            <div className="flex items-center gap-8">
              <div>
                <p className="text-5xl font-bold text-[#6366F1]">{data.correlation.value.toFixed(2)}</p>
                <p className="text-sm text-[#9CA3AF] mt-2">Correlation Coefficient</p>
              </div>
              <div className="flex-1">
                <div className="h-4 bg-[#F3F4F6] rounded-full overflow-hidden">
                  <div className="h-full bg-gradient-to-r from-[#6366F1] to-[#818CF8] rounded-full"
                       style={{ width: `${Math.abs(data.correlation.value) * 100}%` }}/>
                </div>
                <p className="text-sm font-semibold text-[#111827] mt-3">{data.correlation.direction}</p>
              </div>
            </div>
          </div>
        </>
      )}
    </div>
  );
}
