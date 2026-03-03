const TrustScoreBar = ({ score, label, showStatus = true }) => {
  const getTrustColor = (score) => {
    if (score >= 85) return 'bg-green-500';
    if (score >= 70) return 'bg-blue-500';
    if (score >= 50) return 'bg-amber-500';
    return 'bg-red-500';
  };

  const getTrustStatus = (score) => {
    if (score >= 85) return 'Reliable';
    if (score >= 70) return 'Good';
    if (score >= 50) return 'Monitor';
    return 'High Risk';
  };

  const getTrustTextColor = (score) => {
    if (score >= 85) return 'text-green-400';
    if (score >= 70) return 'text-blue-400';
    if (score >= 50) return 'text-amber-400';
    return 'text-red-400';
  };

  return (
    <div className="space-y-2">
      <div className="flex items-center justify-between">
        <span className="text-sm text-slate-400">{label}</span>
        <div className="flex items-center gap-3">
          <span className={`text-lg font-bold ${getTrustTextColor(score)}`}>
            {score.toFixed(1)}
          </span>
          {showStatus && (
            <span className="text-xs text-slate-500">
              ({getTrustStatus(score)})
            </span>
          )}
        </div>
      </div>
      
      <div className="h-2 bg-dark rounded-full overflow-hidden">
        <div
          className={`h-full ${getTrustColor(score)} transition-all duration-500`}
          style={{ width: `${score}%` }}
        />
      </div>
    </div>
  );
};

export default TrustScoreBar;
