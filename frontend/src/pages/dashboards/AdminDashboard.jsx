import { useState, useEffect } from 'react';
import { Shield, Package, AlertTriangle, Users } from 'lucide-react';
import DashboardLayout from '../../components/layout/DashboardLayout';
import { api } from '../../services/api';
import KPICard from '../../components/common/KPICard';
import RiskBadge from '../../components/common/RiskBadge';
import TrustScoreBar from '../../components/common/TrustScoreBar';

export default function AdminDashboard() {
  const [stats, setStats] = useState(null);
  const [actors, setActors] = useState([]);
  const [blockchainLogs, setBlockchainLogs] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboardData();
  }, []);

  const loadDashboardData = async () => {
    try {
      setLoading(true);
      const [statsData, actorsData, blockchainData] = await Promise.all([
        api.getSystemStats(),
        api.getActors(),
        api.getBlockchainLogs()
      ]);
      
      setStats(statsData);
      setActors(actorsData);
      setBlockchainLogs(blockchainData.logs || []);
    } catch (error) {
      console.error('Failed to load admin dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <DashboardLayout role="admin" title="Admin Dashboard">
        <div className="flex items-center justify-center h-64">
          <div className="text-xl text-slate-400">Loading admin dashboard...</div>
        </div>
      </DashboardLayout>
    );
  }

  // Filter suspended actors (trust < 40)
  const suspendedActors = actors.filter(a => a.trust_score < 40);
  
  // Sort actors by trust score for leaderboard
  const trustLeaderboard = [...actors]
    .sort((a, b) => b.trust_score - a.trust_score)
    .slice(0, 10);

  return (
    <DashboardLayout role="admin" title="Admin Dashboard">
      <div className="space-y-6">
        {/* Header */}
        <div className="flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-white">Admin Dashboard</h1>
            <p className="text-slate-400">System-wide monitoring and oversight</p>
          </div>
          <button
            onClick={loadDashboardData}
            className="px-4 py-2 bg-primary hover:bg-primary-dark text-white rounded-lg transition-colors"
          >
            Refresh Data
          </button>
        </div>

        {/* KPI Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
          <KPICard
            title="Total Shipments"
            value={stats?.total_shipments || 0}
            icon={Package}
            color="blue"
          />
          <KPICard
            title="High Risk Alerts"
            value={stats?.high_risk_count || 0}
            icon={AlertTriangle}
            color="red"
          />
          <KPICard
            title="Blockchain Logs"
            value={stats?.blockchain_logged || 0}
            icon={Shield}
            color="green"
          />
          <KPICard
            title="Total Actors"
            value={stats?.total_actors || 0}
            icon={Users}
            color="purple"
          />
        </div>

        {/* Risk Distribution */}
        <div className="card">
          <h2 className="text-xl font-bold text-white mb-4">Risk Distribution</h2>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center p-4 bg-red-500/10 border border-red-500/20 rounded-lg">
              <div className="text-3xl font-bold text-red-400">
                {stats?.high_risk_count || 0}
              </div>
              <div className="text-sm text-slate-400">HIGH Risk</div>
            </div>
            <div className="text-center p-4 bg-yellow-500/10 border border-yellow-500/20 rounded-lg">
              <div className="text-3xl font-bold text-yellow-400">
                {stats?.medium_risk_count || 0}
              </div>
              <div className="text-sm text-slate-400">MEDIUM Risk</div>
            </div>
            <div className="text-center p-4 bg-green-500/10 border border-green-500/20 rounded-lg">
              <div className="text-3xl font-bold text-green-400">
                {stats?.low_risk_count || 0}
              </div>
              <div className="text-sm text-slate-400">LOW Risk</div>
            </div>
          </div>
        </div>

        {/* Actor Statistics */}
        <div className="card">
          <h2 className="text-xl font-bold text-white mb-4">Actor Statistics</h2>
          <div className="grid grid-cols-3 gap-4">
            <div className="text-center p-4 border border-slate-700 rounded-lg">
              <div className="text-2xl font-bold text-white">{stats?.suppliers_count || 0}</div>
              <div className="text-sm text-slate-400">Suppliers</div>
            </div>
            <div className="text-center p-4 border border-slate-700 rounded-lg">
              <div className="text-2xl font-bold text-white">{stats?.carriers_count || 0}</div>
              <div className="text-sm text-slate-400">Carriers</div>
            </div>
            <div className="text-center p-4 border border-slate-700 rounded-lg">
              <div className="text-2xl font-bold text-white">{stats?.distributors_count || 0}</div>
              <div className="text-sm text-slate-400">Distributors</div>
            </div>
          </div>
          <div className="mt-4 text-center p-4 bg-blue-500/10 border border-blue-500/20 rounded-lg">
            <div className="text-lg font-semibold text-white">
              Average Trust Score: <span className="text-blue-400">{stats?.avg_trust_score || 0}</span>
            </div>
          </div>
        </div>

        {/* Trust Leaderboard */}
        <div className="card">
          <h2 className="text-xl font-bold text-white mb-4">Trust Leaderboard (Top 10)</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead className="bg-slate-800/50">
                <tr>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Rank</th>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Actor ID</th>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Type</th>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Trust Score</th>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700">
                {trustLeaderboard.map((actor, index) => (
                  <tr key={actor.actor_id} className="hover:bg-slate-800/30">
                    <td className="px-4 py-2 text-white">
                      {index === 0 && '🥇'}
                      {index === 1 && '🥈'}
                      {index === 2 && '🥉'}
                      {index > 2 && `#${index + 1}`}
                    </td>
                    <td className="px-4 py-2 font-mono text-slate-300">{actor.actor_id}</td>
                    <td className="px-4 py-2">
                      <span className="px-2 py-1 bg-blue-500/20 text-blue-400 rounded text-sm">
                        {actor.actor_type}
                      </span>
                    </td>
                    <td className="px-4 py-2">
                      <TrustScoreBar score={actor.trust_score} />
                    </td>
                    <td className="px-4 py-2">
                      <span className={`px-2 py-1 rounded text-sm ${
                        actor.status === 'Reliable' ? 'bg-green-500/20 text-green-400' :
                        actor.status === 'Monitor' ? 'bg-yellow-500/20 text-yellow-400' :
                        actor.status === 'High Risk' ? 'bg-orange-500/20 text-orange-400' :
                        'bg-red-500/20 text-red-400'
                      }`}>
                        {actor.status}
                      </span>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        {/* Suspended Actors */}
        {suspendedActors.length > 0 && (
          <div className="card bg-red-500/10 border-red-500/20">
            <h2 className="text-xl font-bold text-red-400 mb-4">
              ⚠️ Suspended Actors (Trust &lt; 40)
            </h2>
            <div className="space-y-2">
              {suspendedActors.map(actor => (
                <div key={actor.actor_id} className="bg-slate-800/50 p-4 rounded-lg flex justify-between items-center border border-red-500/20">
                  <div>
                    <div className="font-mono font-bold text-white">{actor.actor_id}</div>
                    <div className="text-sm text-slate-400">{actor.actor_type}</div>
                  </div>
                  <div className="text-right">
                    <div className="text-2xl font-bold text-red-400">
                      {actor.trust_score}
                    </div>
                    <div className="text-sm text-red-400">CRITICAL</div>
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Recent Blockchain Logs */}
        <div className="card">
          <h2 className="text-xl font-bold text-white mb-4">Recent Blockchain Logs (HIGH Risk Only)</h2>
          <div className="overflow-x-auto">
            <table className="min-w-full">
              <thead className="bg-slate-800/50">
                <tr>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Shipment ID</th>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Risk</th>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Cause</th>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Carrier</th>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Impact</th>
                  <th className="px-4 py-2 text-left text-slate-400 font-semibold">Blockchain TX</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-700">
                {blockchainLogs.slice(0, 10).map(log => (
                  <tr key={log.shipment_id} className="hover:bg-slate-800/30">
                    <td className="px-4 py-2 font-mono text-slate-300">{log.shipment_id}</td>
                    <td className="px-4 py-2">
                      <RiskBadge level={log.risk_level} label={log.risk_label} />
                    </td>
                    <td className="px-4 py-2 text-slate-300">{log.cause_label}</td>
                    <td className="px-4 py-2 font-mono text-sm text-slate-400">{log.carrier_id}</td>
                    <td className="px-4 py-2">
                      <span className="font-bold text-white">{log.impact_score}</span>
                    </td>
                    <td className="px-4 py-2">
                      <a
                        href={`https://testnet.algoexplorer.io/tx/${log.tx_id}`}
                        target="_blank"
                        rel="noopener noreferrer"
                        className="text-blue-400 hover:text-blue-300 hover:underline text-sm font-mono"
                      >
                        {log.tx_id?.substring(0, 8)}...
                      </a>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      </div>
    </DashboardLayout>
  );
}
