export const RISK_LEVELS = {
  0: 'LOW',
  1: 'MEDIUM',
  2: 'HIGH',
};

export const RISK_COLORS = {
  LOW: 'green',
  MEDIUM: 'amber',
  HIGH: 'red',
};

export const getTrustColor = (trustScore) => {
  if (trustScore >= 85) return 'green';
  if (trustScore >= 70) return 'blue';
  if (trustScore >= 50) return 'amber';
  return 'red';
};

export const getTrustStatus = (trustScore) => {
  if (trustScore >= 85) return 'Reliable';
  if (trustScore >= 70) return 'Good';
  if (trustScore >= 50) return 'Monitor';
  return 'High Risk';
};

export const formatTimestamp = (timestamp) => {
  return new Date(timestamp).toLocaleString();
};

export const formatProgress = (progress) => {
  return `${Math.round(progress * 100)}%`;
};

export const getSeverityColor = (severity) => {
  const colors = {
    CRITICAL: 'text-red-400',
    HIGH: 'text-orange-400',
    MEDIUM: 'text-amber-400',
    LOW: 'text-yellow-400',
    INFO: 'text-blue-400',
  };
  return colors[severity] || 'text-slate-400';
};

export const getAgentIcon = (agentType) => {
  const icons = {
    delay: '⏱️',
    escalation: '⚠️',
    recovery: '🔧',
  };
  return icons[agentType] || '🤖';
};
