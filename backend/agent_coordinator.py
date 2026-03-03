from agents.delay_agent import DelayAgent
from agents.escalation_agent import EscalationAgent
from agents.recovery_agent import RecoveryAgent
from models import AgentRecommendation, ShipmentData
from typing import List, Dict

class AgentCoordinator:
    """
    Central coordinator for all AI agents
    Dispatches analysis tasks to specialized agents and aggregates recommendations
    """
    
    def __init__(self):
        # Initialize all agents
        self.delay_agent = DelayAgent()
        self.escalation_agent = EscalationAgent()
        self.recovery_agent = RecoveryAgent()
        
        print("[Agent Coordinator] All agents initialized")
    
    def analyze_shipment(self, shipment: ShipmentData, risk_level: int, cause_code: int,
                        impact_score: float, delay_hours: float, trust_scores: dict,
                        actor_history: dict, monitoring_state: dict) -> Dict:
        """
        Coordinate analysis across all agents
        Returns aggregated recommendations
        """
        recommendations = []
        
        # 1. Delay Agent - Predict future delays
        delay_rec = self.delay_agent.analyze(
            shipment=shipment,
            current_delay=delay_hours,
            risk_level=risk_level,
            monitoring_state=monitoring_state
        )
        if delay_rec:
            recommendations.append(delay_rec)
        
        # 2. Escalation Agent - Monitor trust trends
        escalation_rec = self.escalation_agent.analyze(
            shipment=shipment,
            trust_scores=trust_scores,
            risk_level=risk_level,
            actor_history=actor_history
        )
        if escalation_rec:
            recommendations.append(escalation_rec)
        
        # 3. Recovery Agent - Suggest mitigation for HIGH risk
        recovery_rec = self.recovery_agent.analyze(
            shipment=shipment,
            risk_level=risk_level,
            cause_code=cause_code,
            impact_score=impact_score,
            trust_scores=trust_scores
        )
        if recovery_rec:
            recommendations.append(recovery_rec)
        
        # Determine overall severity
        overall_severity = self._determine_overall_severity(recommendations)
        
        # Aggregate all action items
        all_actions = []
        for rec in recommendations:
            all_actions.extend(rec.action_items)
        
        return {
            'recommendations': recommendations,
            'overall_severity': overall_severity,
            'recommended_actions': all_actions,
            'agent_count': len(recommendations)
        }
    
    def analyze_booking(self, carrier_id: str, planned_duration: float,
                       carrier_trust: float, carrier_history: dict) -> Dict:
        """
        Analyze carrier at booking stage
        Predict potential issues before shipment starts
        """
        recommendations = []
        
        # Delay Agent - Predict booking risk
        booking_rec = self.delay_agent.predict_booking_risk(
            carrier_id=carrier_id,
            planned_duration=planned_duration,
            carrier_history=carrier_history
        )
        if booking_rec:
            recommendations.append(booking_rec)
        
        # Determine if booking should be flagged
        should_flag = False
        if carrier_trust < 70:
            should_flag = True
            recommendations.append(AgentRecommendation(
                agent_type="EscalationAgent",
                message=f"BOOKING WARNING: Carrier {carrier_id} has trust score {carrier_trust:.1f} (High Risk). Recommend alternative carrier.",
                confidence=0.90,
                severity="HIGH",
                action_items=[
                    "Select carrier with trust score > 70",
                    "If proceeding, set up enhanced monitoring",
                    "Require daily status updates"
                ]
            ))
        
        overall_severity = self._determine_overall_severity(recommendations)
        
        return {
            'recommendations': recommendations,
            'overall_severity': overall_severity,
            'should_flag_booking': should_flag,
            'carrier_assessment': 'HIGH_RISK' if should_flag else 'ACCEPTABLE'
        }
    
    def handle_event(self, shipment_id: str, event_type: str, context: dict) -> List[AgentRecommendation]:
        """
        Event-driven agent dispatch
        Triggers appropriate agents based on shipment lifecycle events
        """
        recommendations = []
        
        # Extract shipment from context
        shipment = context.get('shipment')
        if not shipment:
            return recommendations
        
        # Dispatch based on event type
        if event_type in ["BOOKING_CREATED", "STATUS_IN_TRANSIT"]:
            # Delay prediction for new/in-transit shipments
            delay_rec = self.delay_agent.analyze(
                shipment=shipment,
                current_delay=context.get('delay_hours', 0),
                risk_level=context.get('risk_level', 0),
                monitoring_state=context.get('monitoring_state', {})
            )
            if delay_rec:
                recommendations.append(delay_rec)
        
        if event_type in ["INCIDENT", "DELAYED", "STATUS_DELAYED"]:
            # Escalation for serious issues
            escalation_rec = self.escalation_agent.analyze(
                shipment=shipment,
                trust_scores=context.get('trust_scores', {}),
                risk_level=context.get('risk_level', 0),
                actor_history=context.get('actor_history', {})
            )
            if escalation_rec:
                recommendations.append(escalation_rec)
            
            # Recovery suggestions
            recovery_rec = self.recovery_agent.analyze(
                shipment=shipment,
                risk_level=context.get('risk_level', 0),
                cause_code=context.get('cause_code', 0),
                impact_score=context.get('impact_score', 0),
                trust_scores=context.get('trust_scores', {})
            )
            if recovery_rec:
                recommendations.append(recovery_rec)
        
        if event_type == "STATUS_DELIVERED":
            # Final recovery assessment
            recovery_rec = self.recovery_agent.analyze(
                shipment=shipment,
                risk_level=context.get('risk_level', 0),
                cause_code=context.get('cause_code', 0),
                impact_score=context.get('impact_score', 0),
                trust_scores=context.get('trust_scores', {})
            )
            if recovery_rec:
                recommendations.append(recovery_rec)
        
        if event_type == "RISK_INCREASE_DETECTED":
            # All agents for risk escalation
            delay_rec = self.delay_agent.analyze(
                shipment=shipment,
                current_delay=context.get('delay_hours', 0),
                risk_level=context.get('risk_level', 0),
                monitoring_state=context.get('monitoring_state', {})
            )
            if delay_rec:
                recommendations.append(delay_rec)
            
            escalation_rec = self.escalation_agent.analyze(
                shipment=shipment,
                trust_scores=context.get('trust_scores', {}),
                risk_level=context.get('risk_level', 0),
                actor_history=context.get('actor_history', {})
            )
            if escalation_rec:
                recommendations.append(escalation_rec)
        
        return recommendations
    
    def continuous_monitoring(self, shipment_id: str, shipment: ShipmentData) -> List[AgentRecommendation]:
        """
        Periodic monitoring for in-transit shipments
        Called by background task or monitoring engine
        """
        from models import ShipmentStatus
        
        recommendations = []
        
        if shipment.shipment_status == ShipmentStatus.IN_TRANSIT:
            # Check for anomalies (would call risk engine here)
            # For now, return empty - this would be called by monitoring engine
            pass
        
        return recommendations
    
    def _determine_overall_severity(self, recommendations: List[AgentRecommendation]) -> str:
        """
        Determine overall severity from all recommendations
        """
        if not recommendations:
            return "NONE"
        
        severity_scores = {
            "CRITICAL": 4,
            "HIGH": 3,
            "MEDIUM": 2,
            "LOW": 1,
            "NONE": 0
        }
        
        max_severity = max(
            (severity_scores.get(rec.severity, 0) for rec in recommendations),
            default=0
        )
        
        # Reverse lookup
        for severity, score in severity_scores.items():
            if score == max_severity:
                return severity
        
        return "NONE"
    
    def get_agent_status(self) -> Dict:
        """
        Get status of all agents
        """
        return {
            'agents': [
                {
                    'type': self.delay_agent.agent_type,
                    'name': self.delay_agent.name,
                    'status': 'ACTIVE'
                },
                {
                    'type': self.escalation_agent.agent_type,
                    'name': self.escalation_agent.name,
                    'status': 'ACTIVE'
                },
                {
                    'type': self.recovery_agent.agent_type,
                    'name': self.recovery_agent.name,
                    'status': 'ACTIVE'
                }
            ],
            'total_agents': 3
        }


# Global agent coordinator instance
agent_coordinator = AgentCoordinator()
