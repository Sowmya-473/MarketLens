import { Link, useLocation } from 'react-router';
import { BarChart3, Newspaper, TrendingUp, Target, Sparkles } from 'lucide-react';

const navItems = [
  { name: 'Overview', path: '/', icon: BarChart3 },
  { name: 'News Feed', path: '/news-feed', icon: Newspaper },
  { name: 'Sentiment Trends', path: '/sentiment-trends', icon: TrendingUp },
  { name: 'Predictions', path: '/predictions', icon: Target },
  { name: 'Try It Yourself', path: '/try-it-yourself', icon: Sparkles },
];

export function Sidebar() {
  const location = useLocation();

  return (
    <aside className="fixed left-0 top-0 h-screen w-60 bg-white border-r border-[#EBEBEB] flex flex-col">
      {/* Logo */}
      <div className="p-6 border-b border-[#EBEBEB]">
        <div className="flex items-center gap-2">
          <h1 className="text-xl font-bold text-[#111827]">MarketLens</h1>
          <span className="text-[#6366F1] text-lg">✦</span>
        </div>
        <p className="text-[10px] text-[#9CA3AF] uppercase tracking-wider mt-1">
          Sentiment Intelligence
        </p>
      </div>

      {/* Navigation */}
      <nav className="flex-1 px-3 py-6">
        <div className="space-y-1">
          {navItems.map((item) => {
            const Icon = item.icon;
            const isActive = location.pathname === item.path;
            
            return (
              <Link
                key={item.path}
                to={item.path}
                className={`
                  flex items-center gap-3 px-3 py-2.5 rounded-lg transition-all
                  ${isActive 
                    ? 'bg-[#EEF2FF] text-[#6366F1] border-l-4 border-[#6366F1] -ml-3 pl-[8px]' 
                    : 'text-[#6B7280] hover:bg-[#F9FAFB]'
                  }
                `}
              >
                <Icon className="w-5 h-5" />
                <span className="font-medium">{item.name}</span>
              </Link>
            );
          })}
        </div>
      </nav>

      {/* Bottom Stats */}
      <div className="p-6 border-t border-[#EBEBEB]">
        <div className="space-y-3">
          <div>
            <p className="text-2xl font-bold text-[#111827]">17,571</p>
            <p className="text-xs text-[#9CA3AF]">Articles Analyzed</p>
          </div>
          <div>
            <p className="text-sm text-[#6B7280]">Jan 1, 2023 - Present</p>
          </div>
          <div className="inline-flex items-center gap-2 px-3 py-1.5 bg-[#F3F4F6] rounded-full">
            <span className="text-xs font-medium text-[#111827]">XGBoost</span>
            <span className="text-xs text-[#9CA3AF]">·</span>
            <span className="text-xs font-semibold text-[#6366F1]">55.1%</span>
          </div>
        </div>
      </div>
    </aside>
  );
}
