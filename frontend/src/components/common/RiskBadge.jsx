const RiskBadge = ({ level }) => {
  const styles = {
    LOW: 'badge-low',
    MEDIUM: 'badge-medium',
    HIGH: 'badge-high',
    0: 'badge-low',
    1: 'badge-medium',
    2: 'badge-high',
  };

  const labels = {
    0: 'LOW',
    1: 'MEDIUM',
    2: 'HIGH',
  };

  const displayLevel = typeof level === 'number' ? labels[level] : level;

  return (
    <span className={`badge ${styles[level]}`}>
      {displayLevel}
    </span>
  );
};

export default RiskBadge;
