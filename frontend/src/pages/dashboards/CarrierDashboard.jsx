import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Package, AlertTriangle, TrendingUp, Eye } from 'lucide-react';
import DashboardLayout from '../../components/layout/DashboardLayout';
import KPICard from '../../components/common/KPICard';
import RiskBadge from '../../components/common/RiskBadge';
import { shipmentAPI } from '../../services/api';
import { useAuth } from '../../context/AuthContext';

const CarrierDashboard = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [shipments, setShipments] = useState([]);
  const [myTrust, setMyTrust] = useState(75.3);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    if (user) {
      fetchData();
    }
  }, [user]);

  const fetchData = async () => {
    try {
      const [shipmentsData, trustData] = await Promise.all([
        shipmentAPI.getCarrierShipments(user.actor_id),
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

  const assignedShipments = shipments; // Already filtered by backend
  const highRiskCount = assignedShipments.filter(s => s.risk_level === 2).length;
  const performance = assignedShipments.length > 0 
    ? ((assignedShipments.length - highRiskCount) / assignedShipments.length * 100) 
    : 0;

  return (
    <DashboardLayout role="carrier" title="Carrier Dashboard" trustScore={myTrust}>
      <div className="space-y-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <KPICard title="Assigned Shipments" value={assignedShipments.length} icon={Package} color="blue" />
          <KPICard title="High Risk Flags" value={highRiskCount} icon={AlertTriangle} color="red" />
          <KPICard title="Trust Score" value={myTrust.toFixed(1)} icon={TrendingUp} color="green" />
          <KPICard title="Performance %" value={performance.toFixed(0) + '%'} icon={TrendingUp} color="amber" />
        </div>

        <div className="card">
          <h3 className="text-xl font-bold text-white mb-6">My Shipments</h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Shipment ID</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Route</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Risk Level</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Status</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody>
                {assignedShipments.map((shipment) => (
                  <tr key={shipment.shipment_id} className="border-b border-slate-700/50 hover:bg-dark-lighter">
                    <td className="py-3 px-4 font-mono text-sm text-slate-300">{shipment.shipment_id}</td>
                    <td className="py-3 px-4 text-slate-300">{shipment.origin} → {shipment.destination}</td>
                    <td className="py-3 px-4"><RiskBadge level={shipment.risk_level} /></td>
                    <td className="py-3 px-4 text-slate-300">{shipment.shipment_status}</td>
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

export default CarrierDashboard;
