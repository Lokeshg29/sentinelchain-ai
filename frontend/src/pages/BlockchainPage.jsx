import { useState, useEffect } from 'react';
import { Shield, ExternalLink, Clock } from 'lucide-react';
import RiskBadge from '../components/common/RiskBadge';
import { shipmentAPI } from '../services/api';
import { formatTimestamp } from '../utils/helpers';

const BlockchainPage = () => {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchLogs();
  }, []);

  const fetchLogs = async () => {
    try {
      const data = await shipmentAPI.getBlockchainLogs();
      setLogs(data.logs || []);
    } catch (error) {
      console.error('Error fetching blockchain logs:', error);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-dark p-8">
      <div className="max-w-7xl mx-auto space-y-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-3xl font-bold text-white mb-2">Blockchain Audit Trail</h1>
            <p className="text-slate-400">Critical events secured on Algorand blockchain</p>
          </div>
          <div className="flex items-center gap-2 px-4 py-2 bg-blue-500/10 border border-blue-500/30 rounded-lg">
            <Shield className="text-blue-400" size={20} />
            <span className="font-semibold text-blue-400">Algorand Network</span>
          </div>
        </div>

        <div className="card bg-gradient-to-r from-blue-500/10 to-cyan-500/10 border-blue-500/30">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-blue-500/20 rounded-lg">
              <Shield className="text-blue-400" size={32} />
            </div>
            <div>
              <h3 className="text-xl font-bold text-white">Immutable Risk Verification</h3>
              <p className="text-slate-300 mt-1">
                Only critical HIGH-risk events are logged to blockchain for maximum transparency and auditability
              </p>
            </div>
          </div>
        </div>

        {loading ? (
          <div className="card">
            <div className="text-center py-12 text-slate-400">
              Loading blockchain logs...
            </div>
          </div>
        ) : logs.length === 0 ? (
          <div className="card">
            <div className="text-center py-12 text-slate-400">
              No blockchain events logged yet
            </div>
          </div>
        ) : (
          <div className="card">
            <h3 className="text-xl font-bold text-white mb-6">Logged Events ({logs.length})</h3>
            
            <div className="overflow-x-auto">
              <table className="w-full">
                <thead>
                  <tr className="border-b border-slate-700">
                    <th className="text-left py-3 px-4 text-slate-400 font-semibold">Shipment ID</th>
                    <th className="text-left py-3 px-4 text-slate-400 font-semibold">Risk Level</th>
                    <th className="text-left py-3 px-4 text-slate-400 font-semibold">Cause</th>
                    <th className="text-left py-3 px-4 text-slate-400 font-semibold">Timestamp</th>
                    <th className="text-left py-3 px-4 text-slate-400 font-semibold">TX ID</th>
                    <th className="text-left py-3 px-4 text-slate-400 font-semibold">Actions</th>
                  </tr>
                </thead>
                <tbody>
                  {logs.map((log) => (
                    <tr key={log.shipment_id} className="border-b border-slate-700/50 hover:bg-dark-lighter transition-colors">
                      <td className="py-4 px-4">
                        <span className="font-mono text-sm text-slate-300">
                          {log.shipment_id}
                        </span>
                      </td>
                      <td className="py-4 px-4">
                        <RiskBadge level={log.risk_level} />
                      </td>
                      <td className="py-4 px-4">
                        <span className="text-slate-300">{log.cause_label}</span>
                      </td>
                      <td className="py-4 px-4">
                        <div className="flex items-center gap-2 text-slate-400 text-sm">
                          <Clock size={14} />
                          <span>{formatTimestamp(log.timestamp || new Date().toISOString())}</span>
                        </div>
                      </td>
                      <td className="py-4 px-4">
                        <div className="font-mono text-xs text-blue-400 max-w-xs truncate">
                          {log.tx_id || 'N/A'}
                        </div>
                      </td>
                      <td className="py-4 px-4">
                        <button
                          className="flex items-center gap-2 px-3 py-1.5 bg-blue-500/10 hover:bg-blue-500/20 text-blue-400 rounded-lg transition-colors"
                          onClick={() => alert('Blockchain explorer integration coming soon')}
                        >
                          <ExternalLink size={16} />
                          Explorer
                        </button>
                      </td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>
        )}

        <div className="grid md:grid-cols-3 gap-6">
          <div className="card">
            <p className="text-sm text-slate-400 mb-2">Total Events Logged</p>
            <p className="text-3xl font-bold text-white">{logs.length}</p>
          </div>
          <div className="card">
            <p className="text-sm text-slate-400 mb-2">Network</p>
            <p className="text-xl font-semibold text-blue-400">Algorand</p>
          </div>
          <div className="card">
            <p className="text-sm text-slate-400 mb-2">Verification Status</p>
            <p className="text-xl font-semibold text-green-400">All Verified</p>
          </div>
        </div>
      </div>
    </div>
  );
};

export default BlockchainPage;
