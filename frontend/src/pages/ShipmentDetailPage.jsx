import { useState, useEffect } from 'react';
import { useParams, useNavigate } from 'react-router-dom';
import { ArrowLeft, Clock, TrendingDown, Shield, AlertCircle } from 'lucide-react';
import RiskBadge from '../components/common/RiskBadge';
import BlockchainBadge from '../components/common/BlockchainBadge';
import ProgressBar from '../components/common/ProgressBar';
import TrustScoreBar from '../components/common/TrustScoreBar';
import { shipmentAPI } from '../services/api';
import { getSeverityColor, getAgentIcon } from '../utils/helpers';

const ShipmentDetailPage = () => {
  const { id } = useParams();
  const navigate = useNavigate();
  const [shipment, setShipment] = useState(null);
  const [recommendations, setRecommendations] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchShipmentData();
  }, [id]);

  const fetchShipmentData = async () => {
    try {
      const [shipmentData, recommendationsData] = await Promise.all([
        shipmentAPI.getShipmentDetails(id),
        shipmentAPI.getRecommendations(id),
      ]);
      setShipment(shipmentData);
      setRecommendations(recommendationsData);
    } catch (error) {
      console.error('Error fetching shipment:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-dark flex items-center justify-center">
        <div className="text-slate-400">Loading shipment details...</div>
      </div>
    );
  }

  if (!shipment) {
    return (
      <div className="min-h-screen bg-dark flex items-center justify-center">
        <div className="text-slate-400">Shipment not found</div>
      </div>
    );
  }

  const timeline = [
    { label: 'Booking Created', time: shipment.start_timestamp, completed: true },
    { label: 'Monitoring Started', time: shipment.start_timestamp, completed: true },
    { label: 'Risk Detected', time: shipment.risk_level > 0 ? 'Recently' : null, completed: shipment.risk_level > 0 },
    { label: 'Blockchain Logged', time: shipment.blockchain_logged ? 'Verified' : null, completed: shipment.blockchain_logged },
  ];

  return (
    <div className="min-h-screen bg-dark p-8">
      <div className="max-w-7xl mx-auto space-y-6">
        <button
          onClick={() => navigate(-1)}
          className="flex items-center gap-2 text-slate-400 hover:text-white transition-colors"
        >
          <ArrowLeft size={20} />
          Back to Dashboard
        </button>

        <div className="card">
          <div className="flex items-start justify-between mb-6">
            <div>
              <h1 className="text-3xl font-bold text-white mb-2">
                Shipment {shipment.shipment_id}
              </h1>
              <p className="text-slate-400">
                {shipment.origin} → {shipment.destination}
              </p>
            </div>
            <div className="flex items-center gap-3">
              <RiskBadge level={shipment.risk_level} />
              {shipment.risk_level === 2 && shipment.blockchain_logged && (
                <BlockchainBadge verified={true} txId={shipment.tx_id} riskLevel={shipment.risk_level} />
              )}
            </div>
          </div>

          <div className="grid md:grid-cols-3 gap-6">
            <div className="p-4 bg-dark rounded-lg border border-slate-700">
              <p className="text-sm text-slate-400 mb-1">Status</p>
              <p className="text-xl font-semibold text-white">{shipment.shipment_status}</p>
            </div>
            <div className="p-4 bg-dark rounded-lg border border-slate-700">
              <p className="text-sm text-slate-400 mb-1">Delay</p>
              <p className="text-xl font-semibold text-red-400">{shipment.delay_hours?.toFixed(1) || 0}h</p>
            </div>
            <div className="p-4 bg-dark rounded-lg border border-slate-700">
              <p className="text-sm text-slate-400 mb-1">Anomaly Score</p>
              <p className="text-xl font-semibold text-amber-400">{shipment.anomaly_score}</p>
            </div>
          </div>
        </div>

        <div className="grid lg:grid-cols-2 gap-6">
          <div className="card">
            <h3 className="text-xl font-bold text-white mb-6 flex items-center gap-2">
              <Clock className="text-blue-400" size={24} />
              Progress & Timeline
            </h3>
            
            <ProgressBar
              progress={shipment.current_progress_ratio || 0}
              label="Current Progress"
              status={shipment.shipment_status}
            />

            <div className="mt-8 space-y-4">
              {timeline.map((event, index) => (
                <div key={index} className="flex items-start gap-4">
                  <div className={`w-8 h-8 rounded-full flex items-center justify-center ${
                    event.completed ? 'bg-green-500/20 border-2 border-green-500' : 'bg-slate-700 border-2 border-slate-600'
                  }`}>
                    {event.completed && <span className="text-green-400 text-sm">✓</span>}
                  </div>
                  <div className="flex-1">
                    <p className={`font-semibold ${event.completed ? 'text-white' : 'text-slate-500'}`}>
                      {event.label}
                    </p>
                    {event.time && <p className="text-sm text-slate-400">{event.time}</p>}
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="card">
            <h3 className="text-xl font-bold text-white mb-6 flex items-center gap-2">
              <TrendingDown className="text-amber-400" size={24} />
              Trust Scores
            </h3>
            
            <div className="space-y-6">
              <TrustScoreBar
                score={shipment.supplier_trust || 85}
                label="Supplier Trust"
              />
              <TrustScoreBar
                score={shipment.carrier_trust || 75}
                label="Carrier Trust"
              />
              <TrustScoreBar
                score={shipment.distributor_trust || 90}
                label="Distributor Trust"
              />
            </div>

            {shipment.risk_level === 2 && shipment.blockchain_logged && shipment.tx_id && (
              <div className="mt-6 p-4 bg-blue-500/10 border border-blue-500/30 rounded-lg">
                <p className="text-sm text-slate-400 mb-2">Blockchain Transaction</p>
                <p className="font-mono text-xs text-blue-400 break-all">{shipment.tx_id}</p>
                <button className="mt-3 text-sm text-blue-400 hover:text-blue-300 underline">
                  View on Explorer
                </button>
              </div>
            )}
          </div>
        </div>

        {recommendations && recommendations.recommendations && recommendations.recommendations.length > 0 && (
          <div className="card">
            <h3 className="text-xl font-bold text-white mb-6 flex items-center gap-2">
              <Shield className="text-cyan-400" size={24} />
              AI Agent Recommendations
            </h3>

            <div className="grid gap-4">
              {recommendations.recommendations.map((rec, index) => (
                <div
                  key={index}
                  className="p-5 bg-dark rounded-lg border border-slate-700 hover:border-slate-600 transition-colors"
                >
                  <div className="flex items-start justify-between mb-4">
                    <div className="flex items-center gap-3">
                      <span className="text-2xl">{getAgentIcon(rec.agent_type)}</span>
                      <div>
                        <p className="font-semibold text-white capitalize">{rec.agent_type} Agent</p>
                        <p className="text-sm text-slate-400">Confidence: {rec.confidence}%</p>
                      </div>
                    </div>
                    <span className={`badge ${rec.severity === 'CRITICAL' ? 'badge-high' : rec.severity === 'HIGH' ? 'badge-high' : rec.severity === 'MEDIUM' ? 'badge-medium' : 'badge-low'}`}>
                      {rec.severity}
                    </span>
                  </div>

                  <p className="text-slate-300 mb-4">{rec.message}</p>

                  {rec.action_items && rec.action_items.length > 0 && (
                    <div className="pl-4 border-l-2 border-primary">
                      <p className="text-sm font-semibold text-slate-400 mb-2">Recommended Actions:</p>
                      <ul className="space-y-1">
                        {rec.action_items.map((action, i) => (
                          <li key={i} className="text-sm text-slate-300 flex items-start gap-2">
                            <AlertCircle size={14} className="text-primary mt-0.5 flex-shrink-0" />
                            <span>{action}</span>
                          </li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              ))}
            </div>

            {recommendations.recommended_actions && recommendations.recommended_actions.length > 0 && (
              <div className="mt-6 p-4 bg-amber-500/10 border border-amber-500/30 rounded-lg">
                <p className="font-semibold text-amber-400 mb-2">Overall Recommended Actions:</p>
                <ul className="space-y-1">
                  {recommendations.recommended_actions.map((action, i) => (
                    <li key={i} className="text-sm text-slate-300">• {action}</li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  );
};

export default ShipmentDetailPage;
