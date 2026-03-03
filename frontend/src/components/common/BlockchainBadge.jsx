import { Shield, Check } from 'lucide-react';

const BlockchainBadge = ({ verified, txId, riskLevel }) => {
  // Only show blockchain badge for HIGH risk (level 2)
  if (!verified || riskLevel !== 2) return null;

  return (
    <div className="inline-flex items-center gap-2 px-3 py-1.5 bg-blue-500/10 border border-blue-500/30 rounded-lg">
      <Shield size={16} className="text-blue-400" />
      <span className="text-sm font-semibold text-blue-400">Verified</span>
      {txId && <Check size={14} className="text-blue-400" />}
    </div>
  );
};

export default BlockchainBadge;
