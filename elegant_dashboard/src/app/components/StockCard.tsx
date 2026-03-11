import { TrendingUp, TrendingDown } from 'lucide-react';

interface StockCardProps {
  ticker: string;
  company: string;
  direction: 'up' | 'down';
  confidence: number;
}

export function StockCard({ ticker, company, direction, confidence }: StockCardProps) {
  const isUp = direction === 'up';

  return (
    <div className={`
      bg-white border border-[#EBEBEB] rounded-2xl p-5 shadow-[0_2px_12px_rgba(0,0,0,0.06)]
      border-t-[3px]
      ${isUp ? 'border-t-[#10B981]' : 'border-t-[#F43F5E]'}
    `}>
      <div className="mb-3">
        <h3 className="text-lg font-bold text-[#111827]">{ticker}</h3>
        <p className="text-sm text-[#9CA3AF]">{company}</p>
      </div>
      
      <div className="flex items-center justify-between">
        {isUp ? (
          <TrendingUp className="w-10 h-10 text-[#10B981]" strokeWidth={2.5} />
        ) : (
          <TrendingDown className="w-10 h-10 text-[#F43F5E]" strokeWidth={2.5} />
        )}
        
        <span className={`
          px-3 py-1.5 rounded-full text-xs font-semibold
          ${isUp ? 'bg-[#F0FDF4] text-[#10B981]' : 'bg-[#FFF1F2] text-[#F43F5E]'}
        `}>
          {confidence}% confident
        </span>
      </div>
    </div>
  );
}
