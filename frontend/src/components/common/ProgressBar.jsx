const ProgressBar = ({ progress, label, status }) => {
  const percentage = Math.round(progress * 100);
  
  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-sm text-slate-400">{label}</span>
        <div className="flex items-center gap-3">
          <span className="text-sm font-semibold text-slate-300">{percentage}%</span>
          {status && (
            <span className="text-xs px-2 py-0.5 bg-blue-500/20 text-blue-400 rounded">
              {status}
            </span>
          )}
        </div>
      </div>
      
      <div className="h-3 bg-dark rounded-full overflow-hidden border border-slate-700">
        <div
          className="h-full bg-gradient-to-r from-blue-500 to-cyan-500 transition-all duration-700 relative"
          style={{ width: `${percentage}%` }}
        >
          <div className="absolute inset-0 bg-white/10 animate-pulse" />
        </div>
      </div>
    </div>
  );
};

export default ProgressBar;
