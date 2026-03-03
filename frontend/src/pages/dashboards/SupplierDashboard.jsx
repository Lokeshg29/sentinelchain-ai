import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { Package, AlertTriangle, Users, Shield, Plus, Eye } from 'lucide-react';
import DashboardLayout from '../../components/layout/DashboardLayout';
import KPICard from '../../components/common/KPICard';
import RiskBadge from '../../components/common/RiskBadge';
import TrustScoreBar from '../../components/common/TrustScoreBar';
import BlockchainBadge from '../../components/common/BlockchainBadge';
import { shipmentAPI } from '../../services/api';
import { getTrustStatus } from '../../utils/helpers';
import { useAuth } from '../../context/AuthContext';

const SupplierDashboard = () => {
  const navigate = useNavigate();
  const { user } = useAuth();
  const [shipments, setShipments] = useState([]);
  const [actors, setActors] = useState([]);
  const [myTrust, setMyTrust] = useState(85.5);
  const [loading, setLoading] = useState(true);
  const [showBookingForm, setShowBookingForm] = useState(false);
  const [bookingData, setBookingData] = useState({
    carrier_id: '',
    pickup_location: '',
    delivery_location: '',
    planned_duration_hours: 48,
    billed_amount: 5000,
  });

  useEffect(() => {
    if (user) {
      fetchData();
    }
  }, [user]);

  const fetchData = async () => {
    try {
      const [shipmentsData, actorsData, trustData] = await Promise.all([
        shipmentAPI.getSupplierShipments(user.actor_id),
        shipmentAPI.getActorsTrust(),
        shipmentAPI.getMyTrust(user.actor_id)
      ]);
      
      setShipments(Array.isArray(shipmentsData) ? shipmentsData : []);
      setActors(Array.isArray(actorsData) ? actorsData : []);
      setMyTrust(trustData.trust_score);
    } catch (error) {
      console.error('Error fetching data:', error);
      setShipments([]);
      setActors([]);
    } finally {
      setLoading(false);
    }
  };

  const handleBookingSubmit = async (e) => {
    e.preventDefault();
    try {
      await shipmentAPI.createShipment({
        supplier_id: 'SUP001',
        distributor_id: 'DIST001',
        ...bookingData,
      });
      setShowBookingForm(false);
      fetchData();
    } catch (error) {
      console.error('Error creating shipment:', error);
    }
  };

  const activeShipments = shipments.filter(s => s.shipment_status !== 'DELIVERED');
  const highRiskShipments = shipments.filter(s => s.risk_level === 2 || s.risk_level === 'HIGH');
  const blockchainLogged = shipments.filter(s => s.blockchain_logged).length;
  const carriers = actors.filter(a => a.actor_type === 'CARRIER');
  const avgCarrierTrust = carriers.length > 0 
    ? carriers.reduce((sum, c) => sum + c.trust_score, 0) / carriers.length 
    : 0;

  if (loading) {
    return (
      <DashboardLayout role="supplier" title="Supplier Dashboard">
        <div className="flex items-center justify-center h-64">
          <div className="text-slate-400">Loading...</div>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout role="supplier" title="Supplier Dashboard" trustScore={myTrust}>
      <div className="space-y-8">
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
          <KPICard
            title="Active Shipments"
            value={activeShipments.length}
            icon={Package}
            color="blue"
          />
          <KPICard
            title="High Risk Alerts"
            value={highRiskShipments.length}
            icon={AlertTriangle}
            color="red"
          />
          <KPICard
            title="Avg Carrier Trust"
            value={avgCarrierTrust.toFixed(1)}
            icon={Users}
            color="green"
          />
          <KPICard
            title="Blockchain Logged"
            value={blockchainLogged}
            icon={Shield}
            color="amber"
          />
        </div>

        <div className="grid lg:grid-cols-2 gap-8">
          <div className="card">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-bold text-white">Carrier Intelligence</h3>
            </div>
            
            <div className="space-y-4">
              {carriers.slice(0, 5).map((carrier) => (
                <div key={carrier.actor_id} className="p-4 bg-dark rounded-lg border border-slate-700">
                  <div className="flex items-center justify-between mb-3">
                    <div>
                      <p className="font-semibold text-white">{carrier.actor_id}</p>
                      <p className="text-sm text-slate-400">{getTrustStatus(carrier.trust_score)}</p>
                    </div>
                    <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                      carrier.trust_score >= 85 ? 'bg-green-500/20 text-green-400' :
                      carrier.trust_score >= 70 ? 'bg-blue-500/20 text-blue-400' :
                      carrier.trust_score >= 50 ? 'bg-amber-500/20 text-amber-400' :
                      'bg-red-500/20 text-red-400'
                    }`}>
                      {carrier.trust_score.toFixed(1)}
                    </span>
                  </div>
                  <TrustScoreBar score={carrier.trust_score} label="Trust Score" showStatus={false} />
                </div>
              ))}
            </div>
          </div>

          <div className="card">
            <div className="flex items-center justify-between mb-6">
              <h3 className="text-xl font-bold text-white">Create Shipment</h3>
              <button
                onClick={() => setShowBookingForm(!showBookingForm)}
                className="btn-primary flex items-center gap-2"
              >
                <Plus size={18} />
                New Booking
              </button>
            </div>

            {showBookingForm ? (
              <form onSubmit={handleBookingSubmit} className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-slate-300 mb-2">
                    Select Carrier
                  </label>
                  <select
                    value={bookingData.carrier_id}
                    onChange={(e) => setBookingData({...bookingData, carrier_id: e.target.value})}
                    className="input-field w-full"
                    required
                  >
                    <option value="">Choose carrier...</option>
                    {carriers.map(c => (
                      <option key={c.actor_id} value={c.actor_id}>
                        {c.actor_id} - Trust: {c.trust_score.toFixed(1)}
                      </option>
                    ))}
                  </select>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-2">
                      Pickup Location
                    </label>
                    <input
                      type="text"
                      value={bookingData.pickup_location}
                      onChange={(e) => setBookingData({...bookingData, pickup_location: e.target.value})}
                      className="input-field w-full"
                      placeholder="e.g., New York"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-2">
                      Delivery Location
                    </label>
                    <input
                      type="text"
                      value={bookingData.delivery_location}
                      onChange={(e) => setBookingData({...bookingData, delivery_location: e.target.value})}
                      className="input-field w-full"
                      placeholder="e.g., Los Angeles"
                      required
                    />
                  </div>
                </div>

                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-2">
                      Duration (hours)
                    </label>
                    <input
                      type="number"
                      value={bookingData.planned_duration_hours}
                      onChange={(e) => setBookingData({...bookingData, planned_duration_hours: parseInt(e.target.value)})}
                      className="input-field w-full"
                      required
                    />
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-slate-300 mb-2">
                      Amount ($)
                    </label>
                    <input
                      type="number"
                      value={bookingData.billed_amount}
                      onChange={(e) => setBookingData({...bookingData, billed_amount: parseInt(e.target.value)})}
                      className="input-field w-full"
                      required
                    />
                  </div>
                </div>

                <button type="submit" className="btn-primary w-full">
                  Create Shipment
                </button>
              </form>
            ) : (
              <div className="text-center py-8 text-slate-400">
                Click "New Booking" to create a shipment
              </div>
            )}
          </div>
        </div>

        <div className="card">
          <h3 className="text-xl font-bold text-white mb-6">Active Shipments</h3>
          
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Shipment ID</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Risk Level</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Cause</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Progress</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Blockchain</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody>
                {shipments.slice(0, 8).map((shipment) => (
                  <tr key={shipment.shipment_id} className="border-b border-slate-700/50 hover:bg-dark-lighter">
                    <td className="py-3 px-4 font-mono text-sm text-slate-300">
                      {shipment.shipment_id}
                    </td>
                    <td className="py-3 px-4">
                      <RiskBadge level={shipment.risk_level} />
                    </td>
                    <td className="py-3 px-4 text-slate-300">
                      {shipment.cause_label || 'Normal Operation'}
                    </td>
                    <td className="py-3 px-4 text-slate-300">
                      {Math.round((shipment.current_progress_ratio || 0) * 100)}%
                    </td>
                    <td className="py-3 px-4">
                      <BlockchainBadge verified={shipment.blockchain_logged} txId={shipment.tx_id} riskLevel={shipment.risk_level} />
                    </td>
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

export default SupplierDashboard;
