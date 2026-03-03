from models import AgentRecommendation, ShipmentData
from typing import Optional

class EscalationAgent:
    """
    Trust Escalation Monitoring Agent
    Purpose: Monitor trust score decline trends and identify repeat offenders
    Triggers: When trust scores drop or show declining patterns
    """
    
    def __init__(self):
        self.agent_type = "EscalationAgent"
        self.name = "Trust Escalation Agent"
        # Track trust score history for trend analysis
        self.trust_history = {}
    
    def analyze(self, shipment: ShipmentData, trust_scores: dict, 
                risk_level: int, actor_history: dict) -> Optional[AgentRecommendation]:
        """
        Analyze trust score trends and identify escalation needs
        """
        carrier_id = shipment.carrier_id
        carrier_trust = trust_scores.get(carrier_id, 100)
        carrier_events = actor_history.get(carrier_id, {})
        
        total_events = carrier_events.get('total_events', 0)
        high_risk_events = carrier_events.get('high_risk_count', 0)
        recent_trend = carrier_events.get('recent_trend', 'stable')  # improving, stable, declining
        
        # Calculate risk ratio
        risk_ratio = (high_risk_events / total_events * 100) if total_events > 0 else 0
        
        # Track trust decline
        if carrier_id not in self.trust_history:
            self.trust_history[carrier_id] = []
        self.trust_history[carrier_id].append(carrier_trust)
        
        # Keep only last 10 records
        if len(self.trust_history[carrier_id]) > 10:
            self.trust_history[carrier_id].pop(0)
        
        # Analyze trust trend
        is_declining = self._is_trust_declining(carrier_id)
        
        # Critical threshold breach
        if carrier_trust < 50:
            severity = "CRITICAL"
            message = (
                f"CRITICAL ESCALATION: Carrier {carrier_id} trust score has fallen to {carrier_trust:.1f} (CRITICAL status). "
                f"High-risk event rate: {risk_ratio:.1f}%. Total incidents: {high_risk_events}/{total_events}. "
                f"Trust trend: {'DECLINING' if is_declining else 'STABLE'}. "
                f"IMMEDIATE ACTION REQUIRED - Consider suspension."
            )
            actions = [
                "Suspend carrier from new bookings",
                "Review all active shipments with this carrier",
                "Initiate formal performance review",
                "Notify all stakeholders",
                "Prepare alternative carrier list"
            ]
            confidence = 0.95
        
        elif carrier_trust < 70:
            severity = "HIGH"
            message = (
                f"HIGH ESCALATION: Carrier {carrier_id} trust score is {carrier_trust:.1f} (High Risk status). "
                f"High-risk event rate: {risk_ratio:.1f}%. "
                f"Trust trend: {'DECLINING' if is_declining else 'STABLE'}. "
                f"Recommend increased monitoring and intervention."
            )
            actions = [
                "Flag carrier for enhanced monitoring",
                "Require daily status updates for active shipments",
                "Schedule performance review meeting",
                "Consider reducing shipment volume with this carrier"
            ]
            confidence = 0.88
        
        elif carrier_trust < 85 and is_declining:
            severity = "MEDIUM"
            message = (
                f"ESCALATION ALERT: Carrier {carrier_id} trust score is {carrier_trust:.1f} (Monitor status) and DECLINING. "
                f"Risk pattern detected across {total_events} shipments. "
                f"Early intervention recommended."
            )
            actions = [
                "Set up weekly performance check-ins",
                "Monitor next 3 shipments closely",
                "Document performance issues"
            ]
            confidence = 0.78
        
        elif risk_level == 2 and total_events >= 3:
            # Repeat offender detection
            severity = "MEDIUM"
            message = (
                f"REPEAT OFFENDER ALERT: Carrier {carrier_id} has {high_risk_events} high-risk events out of {total_events} shipments. "
                f"Current trust: {carrier_trust:.1f}. Pattern of recurring issues detected."
            )
            actions = [
                "Document recurring issue patterns",
                "Require corrective action plan from carrier",
                "Consider probationary status"
            ]
            confidence = 0.82
        
        else:
            # No escalation needed
            return None
        
        return AgentRecommendation(
            agent_type=self.agent_type,
            message=message,
            confidence=confidence,
            severity=severity,
            action_items=actions
        )
    
    def _is_trust_declining(self, actor_id: str) -> bool:
        """
        Determine if trust score is on a declining trend
        """
        if actor_id not in self.trust_history or len(self.trust_history[actor_id]) < 3:
            return False
        
        recent_scores = self.trust_history[actor_id][-3:]
        
        # Check if each score is lower than the previous
        declining_count = 0
        for i in range(1, len(recent_scores)):
            if recent_scores[i] < recent_scores[i-1]:
                declining_count += 1
        
        # Consider declining if 2 out of 3 comparisons show decline
        return declining_count >= 2
