import { useState, useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { Users, TrendingUp, TrendingDown, AlertTriangle, Shield } from 'lucide-react';
import DashboardLayout from '../components/layout/DashboardLayout';
import TrustScoreBar from '../components/common/TrustScoreBar';
import { shipmentAPI } from '../services/api';
import { getTrustStatus } from '../utils/helpers';
import { useAuth } from '../context/AuthContext';

const TrustOverviewPage = () => {
  const { role } = useParams();
  const { user } = useAuth();
  const [trustData, setTrustData] = useState(null);
  const [myTrust, setMyTrust] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchTrustData();
  }, [user]);

  const fetchTrustData = async () => {
    try {
      let data;
      let myTrustData;
      
      // ROLE-BASED TRUST DATA LOADING
      if (user?.role === 'SUPPLIER') {
        // Supplier sees: Carriers and Distributors they work with
        data = await shipmentAPI.getSupplierTrustOverview(user.actor_id);
        myTrustData = await shipmentAPI.getMyTrust(user.actor_id);
      } else if (user?.role === 'CARRIER') {
        // Carrier sees: Suppliers and Distributors they work with
        data = await shipmentAPI.getCarrierTrustOverview(user.actor_id);
        myTrustData = await shipmentAPI.getMyTrust(user.actor_id);
      } else if (user?.role === 'DISTRIBUTOR') {
        // Distributor sees: Suppliers and Carriers they work with
        data = await shipmentAPI.getDistributorTrustOverview(user.actor_id);
        myTrustData = await shipmentAPI.getMyTrust(user.actor_id);
      } else if (user?.role === 'ADMIN') {
        // Admin sees: All actors
        const allActors = await shipmentAPI.getActorsTrust();
        data = {
          suppliers: allActors.filter(a => a.actor_type === 'SUPPLIER'),
          carriers: allActors.filter(a => a.actor_type === 'CARRIER'),
          distributors: allActors.filter(a => a.actor_type === 'DISTRIBUTOR')
        };
      } else {
        data = { suppliers: [], carriers: [], distributors: [] };
      }
      
      setTrustData(data);
      setMyTrust(myTrustData);
    } catch (error) {
      console.error('Error fetching trust data:', error);
      setTrustData({ suppliers: [], carriers: [], distributors: [] });
    } finally {
      setLoading(false);
    }
  };

  // Role-specific titles
  const getTitleByRole = () => {
    switch (user?.role) {
      case 'SUPPLIER':
        return { 
          title: 'Partner Trust Overview', 
          subtitle: 'Monitor carriers and distributors you work with' 
        };
      case 'CARRIER':
        return { 
          title: 'Partner Trust Overview', 
          subtitle: 'Monitor suppliers and distributors you work with' 
        };
      case 'DISTRIBUTOR':
        return { 
          title: 'Partner Trust Overview', 
          subtitle: 'Monitor suppliers and carriers you work with' 
        };
      case 'ADMIN':
        return { 
          title: 'System Trust Overview', 
          subtitle: 'Monitor all actors in the supply chain' 
        };
      default:
        return { title: 'Trust Overview', subtitle: 'View trust scores' };
    }
  };

  const { title, subtitle } = getTitleByRole();

  if (loading) {
    return (
      <DashboardLayout role={role} title={title}>
        <div className="flex items-center justify-center h-64">
          <div className="text-slate-400">Loading trust data...</div>
        </div>
      </DashboardLayout>
    );
  }

  const suppliers = trustData?.suppliers || [];
  const carriers = trustData?.carriers || [];
  const distributors = trustData?.distributors || [];

  // Calculate averages
  const avgSupplierTrust = suppliers.length > 0 
    ? suppliers.reduce((sum, a) => sum + a.trust_score, 0) / suppliers.length 
    : 0;
  const avgCarrierTrust = carriers.length > 0 
    ? carriers.reduce((sum, a) => sum + a.trust_score, 0) / carriers.length 
    : 0;
  const avgDistributorTrust = distributors.length > 0 
    ? distributors.reduce((sum, a) => sum + a.trust_score, 0) / distributors.length 
    : 0;

  // High risk actors (trust < 70)
  const highRiskSuppliers = suppliers.filter(a => a.trust_score < 70);
  const highRiskCarriers = carriers.filter(a => a.trust_score < 70);
  const highRiskDistributors = distributors.filter(a => a.trust_score < 70);

  return (
    <DashboardLayout role={role} title={title}>
      <div className="space-y-6">
        <div className="flex items-center gap-4">
          <Users className="text-primary" size={32} />
          <div>
            <h2 className="text-2xl font-bold text-white">{title}</h2>
            <p className="text-slate-400">{subtitle}</p>
          </div>
        </div>

        {/* My Trust Score (for non-admin) */}
        {user?.role !== 'ADMIN' && myTrust && (
          <div className="card bg-gradient-to-r from-primary/10 to-primary/5 border-primary/20">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-slate-400 mb-1">My Trust Score</p>
                <p className="text-4xl font-bold text-white">{myTrust.trust_score.toFixed(1)}</p>
                <p className="text-sm text-primary mt-1">{getTrustStatus(myTrust.trust_score)}</p>
              </div>
              <Shield className="text-primary" size={64} />
            </div>
            <div className="mt-4">
              <TrustScoreBar score={myTrust.trust_score} label="" showStatus={false} />
            </div>
          </div>
        )}

        {/* KPI Cards - Role-specific */}
        <div className="grid md:grid-cols-4 gap-4">
          {user?.role === 'SUPPLIER' && (
            <>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Carriers</p>
                <p className="text-3xl font-bold text-white">{carriers.length}</p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Avg Carrier Trust</p>
                <p className="text-3xl font-bold text-blue-400">{avgCarrierTrust.toFixed(1)}</p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Distributors</p>
                <p className="text-3xl font-bold text-white">{distributors.length}</p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">High Risk Partners</p>
                <p className="text-3xl font-bold text-red-400">
                  {highRiskCarriers.length + highRiskDistributors.length}
                </p>
              </div>
            </>
          )}

          {user?.role === 'CARRIER' && (
            <>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Suppliers</p>
                <p className="text-3xl font-bold text-white">{suppliers.length}</p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Avg Supplier Trust</p>
                <p className="text-3xl font-bold text-blue-400">{avgSupplierTrust.toFixed(1)}</p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Distributors</p>
                <p className="text-3xl font-bold text-white">{distributors.length}</p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">High Risk Partners</p>
                <p className="text-3xl font-bold text-red-400">
                  {highRiskSuppliers.length + highRiskDistributors.length}
                </p>
              </div>
            </>
          )}

          {user?.role === 'DISTRIBUTOR' && (
            <>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Suppliers</p>
                <p className="text-3xl font-bold text-white">{suppliers.length}</p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Avg Supplier Trust</p>
                <p className="text-3xl font-bold text-blue-400">{avgSupplierTrust.toFixed(1)}</p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Carriers</p>
                <p className="text-3xl font-bold text-white">{carriers.length}</p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">High Risk Partners</p>
                <p className="text-3xl font-bold text-red-400">
                  {highRiskSuppliers.length + highRiskCarriers.length}
                </p>
              </div>
            </>
          )}

          {user?.role === 'ADMIN' && (
            <>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Total Actors</p>
                <p className="text-3xl font-bold text-white">
                  {suppliers.length + carriers.length + distributors.length}
                </p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Average Trust</p>
                <p className="text-3xl font-bold text-blue-400">
                  {((avgSupplierTrust + avgCarrierTrust + avgDistributorTrust) / 3).toFixed(1)}
                </p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">Reliable Actors</p>
                <p className="text-3xl font-bold text-green-400">
                  {[...suppliers, ...carriers, ...distributors].filter(a => a.trust_score >= 85).length}
                </p>
              </div>
              <div className="card">
                <p className="text-sm text-slate-400 mb-1">High Risk Actors</p>
                <p className="text-3xl font-bold text-red-400">
                  {highRiskSuppliers.length + highRiskCarriers.length + highRiskDistributors.length}
                </p>
              </div>
            </>
          )}
        </div>

        {/* Actor Lists - Role-specific display */}
        <div className="grid lg:grid-cols-2 gap-6">
          {/* Show Suppliers (for Carrier, Distributor, Admin) */}
          {(user?.role === 'CARRIER' || user?.role === 'DISTRIBUTOR' || user?.role === 'ADMIN') && suppliers.length > 0 && (
            <div className="card">
              <h3 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                <TrendingUp className="text-green-400" size={24} />
                Suppliers ({suppliers.length})
              </h3>
              <div className="space-y-4 max-h-96 overflow-y-auto">
                {suppliers.map((actor) => (
                  <div key={actor.actor_id} className="p-4 bg-dark rounded-lg border border-slate-700">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="font-semibold text-white">{actor.actor_id}</p>
                        <p className="text-sm text-slate-400">{getTrustStatus(actor.trust_score)}</p>
                        {actor.shipment_count && (
                          <p className="text-xs text-slate-500 mt-1">{actor.shipment_count} shipments</p>
                        )}
                      </div>
                      <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                        actor.trust_score >= 85 ? 'bg-green-500/20 text-green-400' :
                        actor.trust_score >= 70 ? 'bg-blue-500/20 text-blue-400' :
                        actor.trust_score >= 50 ? 'bg-amber-500/20 text-amber-400' :
                        'bg-red-500/20 text-red-400'
                      }`}>
                        {actor.trust_score.toFixed(1)}
                      </span>
                    </div>
                    <TrustScoreBar score={actor.trust_score} label="" showStatus={false} />
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Show Carriers (for Supplier, Distributor, Admin) */}
          {(user?.role === 'SUPPLIER' || user?.role === 'DISTRIBUTOR' || user?.role === 'ADMIN') && carriers.length > 0 && (
            <div className="card">
              <h3 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                <TrendingDown className="text-amber-400" size={24} />
                Carriers ({carriers.length})
              </h3>
              <div className="space-y-4 max-h-96 overflow-y-auto">
                {carriers.map((actor) => (
                  <div key={actor.actor_id} className="p-4 bg-dark rounded-lg border border-slate-700">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="font-semibold text-white">{actor.actor_id}</p>
                        <p className="text-sm text-slate-400">{getTrustStatus(actor.trust_score)}</p>
                        {actor.shipment_count && (
                          <p className="text-xs text-slate-500 mt-1">{actor.shipment_count} shipments</p>
                        )}
                      </div>
                      <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                        actor.trust_score >= 85 ? 'bg-green-500/20 text-green-400' :
                        actor.trust_score >= 70 ? 'bg-blue-500/20 text-blue-400' :
                        actor.trust_score >= 50 ? 'bg-amber-500/20 text-amber-400' :
                        'bg-red-500/20 text-red-400'
                      }`}>
                        {actor.trust_score.toFixed(1)}
                      </span>
                    </div>
                    <TrustScoreBar score={actor.trust_score} label="" showStatus={false} />
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Show Distributors (for Supplier, Carrier, Admin) */}
          {(user?.role === 'SUPPLIER' || user?.role === 'CARRIER' || user?.role === 'ADMIN') && distributors.length > 0 && (
            <div className="card">
              <h3 className="text-xl font-bold text-white mb-4 flex items-center gap-2">
                <AlertTriangle className="text-blue-400" size={24} />
                Distributors ({distributors.length})
              </h3>
              <div className="space-y-4 max-h-96 overflow-y-auto">
                {distributors.map((actor) => (
                  <div key={actor.actor_id} className="p-4 bg-dark rounded-lg border border-slate-700">
                    <div className="flex items-center justify-between mb-3">
                      <div>
                        <p className="font-semibold text-white">{actor.actor_id}</p>
                        <p className="text-sm text-slate-400">{getTrustStatus(actor.trust_score)}</p>
                        {actor.shipment_count && (
                          <p className="text-xs text-slate-500 mt-1">{actor.shipment_count} shipments</p>
                        )}
                      </div>
                      <span className={`px-3 py-1 rounded-full text-sm font-semibold ${
                        actor.trust_score >= 85 ? 'bg-green-500/20 text-green-400' :
                        actor.trust_score >= 70 ? 'bg-blue-500/20 text-blue-400' :
                        actor.trust_score >= 50 ? 'bg-amber-500/20 text-amber-400' :
                        'bg-red-500/20 text-red-400'
                      }`}>
                        {actor.trust_score.toFixed(1)}
                      </span>
                    </div>
                    <TrustScoreBar score={actor.trust_score} label="" showStatus={false} />
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      </div>
    </DashboardLayout>
  );
};

export default TrustOverviewPage;
