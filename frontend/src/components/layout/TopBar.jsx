import { Bell } from 'lucide-react';

const TopBar = ({ title, role, trustScore = 0 }) => {
  const getRoleBadgeColor = (role) => {
    const colors = {
      supplier: 'bg-blue-500/20 text-blue-400 border-blue-500/30',
      carrier: 'bg-purple-500/20 text-purple-400 border-purple-500/30',
      distributor: 'bg-green-500/20 text-green-400 border-green-500/30',
      admin: 'bg-amber-500/20 text-amber-400 border-amber-500/30',
    };
    return colors[role] || 'bg-slate-500/20 text-slate-400';
  };

  const getTrustColor = (score) => {
    if (score >= 85) return 'text-green-400';
    if (score >= 70) return 'text-blue-400';
    if (score >= 50) return 'text-amber-400';
    return 'text-red-400';
  };

  return (
    <div className="h-16 bg-dark-light border-b border-slate-700 flex items-center justify-between px-8">
      <div>
        <h2 className="text-xl font-semibold text-slate-100">{title}</h2>
      </div>

      <div className="flex items-center gap-6">
        {trustScore > 0 && (
          <div className="flex items-center gap-2 text-sm">
            <span className="text-slate-400">Trust Score:</span>
            <span className={`font-bold text-lg ${getTrustColor(trustScore)}`}>
              {trustScore.toFixed(1)}
            </span>
          </div>
        )}

        <div className={`px-4 py-1.5 rounded-full border font-semibold text-sm ${getRoleBadgeColor(role)}`}>
          {role?.toUpperCase()}
        </div>

        <button className="relative p-2 hover:bg-dark-lighter rounded-lg transition-colors">
          <Bell size={20} className="text-slate-400" />
          <span className="absolute top-1 right-1 w-2 h-2 bg-red-500 rounded-full"></span>
        </button>
      </div>
    </div>
  );
};

export default TopBar;
