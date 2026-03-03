import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Package, AlertTriangle, Users, TrendingUp, Eye } from 'lucide-react';
import DashboardLayout from '../../components/layout/DashboardLayout';
import KPICard from '../../components/common/KPICard';
import RiskBadge from '../../components/common/RiskBadge';
import { shipmentAPI } from '../../services/api';
import { useAuth } from '../../context/AuthContext';

const DistributorDashboard = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [shipments, setShipments] = useState([]);
  const [myTrust, setMyTrust] = useState(90.2);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (user) {
      fetchData();
    }
  }, [user]);

  const fetchData = async () => {
    try {
      const [shipmentsData, trustData] = await Promise.all([
        shipmentAPI.getDistributorShipments(user.actor_id),
        shipmentAPI.getMyTrust(user.actor_id)
      ]);
      
      setShipments(Array.isArray(shipmentsData) ? shipmentsData : []);
      setMyTrust(trustData.trust_score);
    } catch (error) {
      console.error('Error fetching data:', error);
      setShipments([]);
    } finally {
      setLoading(false);
    }
  };

  const incomingShipments = shipments; // Already filtered by backend
  const highRiskIncoming = incomingShipments.filter(s => s.risk_level === 2).length;
  const onTimeRate = 85;

  return (
    <DashboardLayout role="distributor" title="Distributor Dashboard" trustScore={myTrust}>
      <div className="space-y-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <KPICard title="Incoming Shipments" value={incomingShipments.length} icon={Package} color="blue" />
          <KPICard title="High Risk Incoming" value={highRiskIncoming} icon={AlertTriangle} color="red" />
          <KPICard title="Avg Supplier Trust" value="87.5" icon={Users} color="green" />
          <KPICard title="On-Time Rate" value={`${onTimeRate}%`} icon={TrendingUp} color="amber" />
        </div>

        <div className="card">
          <h3 className="text-xl font-bold text-white mb-6">Incoming Orders</h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Shipment ID</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">From</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Risk Level</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Progress</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody>
                {incomingShipments.slice(0, 10).map((shipment) => (
                  <tr key={shipment.shipment_id} className="border-b border-slate-700/50 hover:bg-dark-lighter">
                    <td className="py-3 px-4 font-mono text-sm text-slate-300">{shipment.shipment_id}</td>
                    <td className="py-3 px-4 text-slate-300">{shipment.origin}</td>
                    <td className="py-3 px-4"><RiskBadge level={shipment.risk_level} /></td>
                    <td className="py-3 px-4 text-slate-300">{Math.round((shipment.current_progress_ratio || 0) * 100)}%</td>
                    <td className="py-3 px-4">
                      <button
                        onClick={() => navigate(`/shipment/${shipment.shipment_id}`)}
                        className="flex items-center gap-2 px-3 py-1.5 bg-primary/10 hover:bg-primary/20 text-primary rounded-lg transition-colors"
                      >
                        <Eye size={16} />
                        View
                      </button>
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
};

export default DistributorDashboard;
