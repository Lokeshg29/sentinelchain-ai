import { useState, useEffect } from 'react';
import { useNavigate, useParams } from 'react-router-dom';
import { Package, Eye, Filter } from 'lucide-react';
import DashboardLayout from '../components/layout/DashboardLayout';
import RiskBadge from '../components/common/RiskBadge';
import BlockchainBadge from '../components/common/BlockchainBadge';
import { shipmentAPI } from '../services/api';
import { useAuth } from '../context/AuthContext';

const ShipmentsPage = () => {
  const { role } = useParams();
  const { user } = useAuth();
  const navigate = useNavigate();
  const [shipments, setShipments] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchShipments();
  }, [user]);

  const fetchShipments = async () => {
    try {
      let data;
      
      // ROLE-BASED DATA LOADING
      if (user?.role === 'SUPPLIER') {
        data = await shipmentAPI.getSupplierShipments(user.actor_id);
      } else if (user?.role === 'CARRIER') {
        data = await shipmentAPI.getCarrierShipments(user.actor_id);
      } else if (user?.role === 'DISTRIBUTOR') {
        data = await shipmentAPI.getDistributorShipments(user.actor_id);
      } else if (user?.role === 'ADMIN') {
        data = await shipmentAPI.getShipments();
      } else {
        data = [];
      }
      
      setShipments(Array.isArray(data) ? data : []);
    } catch (error) {
      console.error('Error fetching shipments:', error);
      setShipments([]);
    } finally {
      setLoading(false);
    }
  };

  const filteredShipments = shipments.filter(s => {
    if (filter === 'all') return true;
    if (filter === 'high') return s.risk_level === 2;
    if (filter === 'medium') return s.risk_level === 1;
    if (filter === 'low') return s.risk_level === 0;
    if (filter === 'blockchain') return s.blockchain_logged;
    return true;
  });

  // Check if any shipment has HIGH risk (for blockchain column)
  const hasHighRisk = shipments.some(s => s.risk_level === 2);

  // Role-specific titles
  const getTitleByRole = () => {
    switch (user?.role) {
      case 'SUPPLIER':
        return { title: 'Outgoing Shipments', subtitle: 'Shipments you initiated' };
      case 'CARRIER':
        return { title: 'Assigned Shipments', subtitle: 'Shipments you are transporting' };
      case 'DISTRIBUTOR':
        return { title: 'Incoming Shipments', subtitle: 'Shipments being delivered to you' };
      case 'ADMIN':
        return { title: 'All Shipments', subtitle: 'System-wide shipment overview' };
      default:
        return { title: 'Shipments', subtitle: 'View shipments' };
    }
  };

  const { title, subtitle } = getTitleByRole();

  if (loading) {
    return (
      <DashboardLayout role={role} title={title}>
        <div className="flex items-center justify-center h-64">
          <div className="text-slate-400">Loading shipments...</div>
        </div>
      </DashboardLayout>
    );
  }

  return (
    <DashboardLayout role={role} title={title}>
      <div className="space-y-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-4">
            <Package className="text-primary" size={32} />
            <div>
              <h2 className="text-2xl font-bold text-white">{title}</h2>
              <p className="text-slate-400">{subtitle}</p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <Filter size={20} className="text-slate-400" />
            <select
              value={filter}
              onChange={(e) => setFilter(e.target.value)}
              className="input-field"
            >
              <option value="all">All ({shipments.length})</option>
              <option value="high">High Risk ({shipments.filter(s => s.risk_level === 2).length})</option>
              <option value="medium">Medium Risk ({shipments.filter(s => s.risk_level === 1).length})</option>
              <option value="low">Low Risk ({shipments.filter(s => s.risk_level === 0).length})</option>
              {hasHighRisk && (
                <option value="blockchain">Blockchain Logged ({shipments.filter(s => s.blockchain_logged).length})</option>
              )}
            </select>
          </div>
        </div>

        <div className="grid md:grid-cols-4 gap-4">
          <div className="card">
            <p className="text-sm text-slate-400 mb-1">Total Shipments</p>
            <p className="text-3xl font-bold text-white">{shipments.length}</p>
          </div>
          <div className="card">
            <p className="text-sm text-slate-400 mb-1">High Risk</p>
            <p className="text-3xl font-bold text-red-400">{shipments.filter(s => s.risk_level === 2).length}</p>
          </div>
          <div className="card">
            <p className="text-sm text-slate-400 mb-1">Medium Risk</p>
            <p className="text-3xl font-bold text-amber-400">{shipments.filter(s => s.risk_level === 1).length}</p>
          </div>
          {hasHighRisk && (
            <div className="card">
              <p className="text-sm text-slate-400 mb-1">Blockchain Logged</p>
              <p className="text-3xl font-bold text-blue-400">{shipments.filter(s => s.blockchain_logged).length}</p>
            </div>
          )}
        </div>

        <div className="card">
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-slate-700">
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Shipment ID</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Route</th>
                  
                  {/* Role-specific columns */}
                  {user?.role === 'SUPPLIER' && (
                    <th className="text-left py-3 px-4 text-slate-400 font-semibold">Carrier</th>
                  )}
                  {user?.role === 'DISTRIBUTOR' && (
                    <>
                      <th className="text-left py-3 px-4 text-slate-400 font-semibold">Supplier</th>
                      <th className="text-left py-3 px-4 text-slate-400 font-semibold">Carrier</th>
                    </>
                  )}
                  {user?.role === 'CARRIER' && (
                    <th className="text-left py-3 px-4 text-slate-400 font-semibold">Progress</th>
                  )}
                  {user?.role === 'ADMIN' && (
                    <>
                      <th className="text-left py-3 px-4 text-slate-400 font-semibold">Supplier</th>
                      <th className="text-left py-3 px-4 text-slate-400 font-semibold">Carrier</th>
                    </>
                  )}
                  
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Risk Level</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Cause</th>
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Status</th>
                  
                  {/* Only show blockchain column if HIGH risk exists */}
                  {hasHighRisk && user?.role !== 'CARRIER' && (
                    <th className="text-left py-3 px-4 text-slate-400 font-semibold">Blockchain</th>
                  )}
                  
                  <th className="text-left py-3 px-4 text-slate-400 font-semibold">Actions</th>
                </tr>
              </thead>
              <tbody>
                {filteredShipments.map((shipment) => (
                  <tr key={shipment.shipment_id} className="border-b border-slate-700/50 hover:bg-dark-lighter transition-colors">
                    <td className="py-3 px-4 font-mono text-sm text-slate-300">
                      {shipment.shipment_id}
                    </td>
                    <td className="py-3 px-4 text-slate-300">
                      {shipment.origin} → {shipment.destination}
                    </td>
                    
                    {/* Role-specific data */}
                    {user?.role === 'SUPPLIER' && (
                      <td className="py-3 px-4 text-slate-300">{shipment.carrier_id}</td>
                    )}
                    {user?.role === 'DISTRIBUTOR' && (
                      <>
                        <td className="py-3 px-4 text-slate-300">{shipment.supplier_id}</td>
                        <td className="py-3 px-4 text-slate-300">{shipment.carrier_id}</td>
                      </>
                    )}
                    {user?.role === 'CARRIER' && (
                      <td className="py-3 px-4 text-slate-300">
                        {Math.round((shipment.current_progress_ratio || 0) * 100)}%
                      </td>
                    )}
                    {user?.role === 'ADMIN' && (
                      <>
                        <td className="py-3 px-4 text-slate-300">{shipment.supplier_id}</td>
                        <td className="py-3 px-4 text-slate-300">{shipment.carrier_id}</td>
                      </>
                    )}
                    
                    <td className="py-3 px-4">
                      <RiskBadge level={shipment.risk_level} />
                    </td>
                    <td className="py-3 px-4 text-slate-300">
                      {shipment.cause_label}
                    </td>
                    <td className="py-3 px-4 text-slate-300">
                      {shipment.shipment_status}
                    </td>
                    
                    {/* Only show blockchain for HIGH risk and non-carrier roles */}
                    {hasHighRisk && user?.role !== 'CARRIER' && (
                      <td className="py-3 px-4">
                        {shipment.risk_level === 2 ? (
                          <BlockchainBadge verified={shipment.blockchain_logged} txId={shipment.tx_id} riskLevel={shipment.risk_level} />
                        ) : (
                          <span className="text-slate-500 text-sm">—</span>
                        )}
                      </td>
                    )}
                    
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

export default ShipmentsPage;
