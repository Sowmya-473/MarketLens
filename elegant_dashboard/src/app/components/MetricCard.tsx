interface MetricCardProps {
  value: string | number;
  label: string;
  delta?: number;
  suffix?: string;
}

export function MetricCard({ value, label, delta, suffix }: MetricCardProps) {
  const isPositive = delta && delta > 0;
  const isNegative = delta && delta < 0;

  return (
    <div className="bg-white border border-[#EBEBEB] rounded-2xl p-6 shadow-[0_2px_12px_rgba(0,0,0,0.06)]">
      <div className="flex items-start justify-between mb-2">
        <p className="text-[32px] font-bold text-[#111827] leading-none">
          {value}
          {suffix && <span className="text-[#9CA3AF] ml-1">{suffix}</span>}
        </p>
        {delta !== undefined && (
          <span
            className={`
              inline-flex items-center px-2.5 py-1 rounded-full text-xs font-semibold
              ${isPositive ? 'bg-[#F0FDF4] text-[#10B981]' : ''}
              ${isNegative ? 'bg-[#FFF1F2] text-[#F43F5E]' : ''}
            `}
          >
            {isPositive ? '+' : ''}{delta}%
          </span>
        )}
      </div>
      <p className="text-sm text-[#9CA3AF]">{label}</p>
    </div>
  );
}
