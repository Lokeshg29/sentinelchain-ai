from models import AgentRecommendation, ShipmentData
from monitoring_engine import monitoring_engine
from typing import Optional

class DelayAgent:
    def __init__(self):
        self.agent_type = 'DelayAgent'
        self.name = 'Delay Prediction Agent'
    
    def analyze(self, shipment: ShipmentData, current_delay: float, risk_level: int, monitoring_state: dict):
        eta_prediction = monitoring_engine.estimate_eta_variance(shipment, current_delay)
        projected_delay = eta_prediction['projected_final_delay']
        if projected_delay > 24:
            return AgentRecommendation(
                agent_type=self.agent_type,
                message=f'CRITICAL: Shipment {shipment.shipment_id} projected {projected_delay:.1f}h late',
                confidence=0.75,
                severity='CRITICAL',
                action_items=['Notify carrier immediately', 'Consider backup carrier']
            )
        elif projected_delay > 12:
            return AgentRecommendation(
                agent_type=self.agent_type,
                message=f'WARNING: Shipment {shipment.shipment_id} projected {projected_delay:.1f}h late',
                confidence=0.75,
                severity='HIGH',
                action_items=['Monitor closely', 'Prepare contingency']
            )
        elif projected_delay > 6:
            return AgentRecommendation(
                agent_type=self.agent_type,
                message=f'NOTICE: Shipment {shipment.shipment_id} projected {projected_delay:.1f}h late',
                confidence=0.85,
                severity='MEDIUM',
                action_items=['Continue monitoring']
            )
        return None
    
    def predict_booking_risk(self, carrier_id: str, planned_duration: float, carrier_history: dict):
        high_risk_count = carrier_history.get('high_risk_count', 0)
        total = carrier_history.get('total_shipments', 1)
        delay_pct = (high_risk_count / total) * 100 if total > 0 else 0
        if delay_pct > 40:
            return AgentRecommendation(
                agent_type=self.agent_type,
                message=f'CAUTION: Carrier {carrier_id} has {delay_pct:.1f}% delay rate',
                confidence=0.82,
                severity='HIGH',
                action_items=['Consider alternate carrier']
            )
        return None
