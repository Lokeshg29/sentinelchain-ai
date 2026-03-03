from models import AgentRecommendation, ShipmentData, CAUSE_CODES
from typing import Optional

class RecoveryAgent:
    """
    Risk Recovery and Mitigation Agent
    Purpose: Suggest corrective actions and mitigation strategies for HIGH risk events
    Triggers: When risk_level = HIGH or critical situations detected
    """
    
    def __init__(self):
        self.agent_type = "RecoveryAgent"
        self.name = "Recovery & Mitigation Agent"
    
    def analyze(self, shipment: ShipmentData, risk_level: int, cause_code: int,
                impact_score: float, trust_scores: dict) -> Optional[AgentRecommendation]:
        """
        Analyze HIGH risk situations and recommend recovery strategies
        """
        if risk_level != 2:  # Only activate for HIGH risk
            return None
        
        cause_label = CAUSE_CODES.get(cause_code, "UNKNOWN")
        carrier_trust = trust_scores.get(shipment.carrier_id, 100)
        
        # Generate recovery strategy based on cause
        if cause_code == 5:  # VEHICLE_BREAKDOWN
            return self._handle_vehicle_breakdown(shipment, impact_score, carrier_trust)
        
        elif cause_code == 4:  # TEMP_BREACH
            return self._handle_temp_breach(shipment, impact_score)
        
        elif cause_code == 2:  # ROUTE_DEVIATION
            return self._handle_route_deviation(shipment, impact_score)
        
        elif cause_code == 3:  # PAYMENT_ANOMALY
            return self._handle_payment_anomaly(shipment, impact_score, trust_scores)
        
        elif cause_code == 1:  # DELAY
            return self._handle_severe_delay(shipment, impact_score, carrier_trust)
        
        else:
            return self._handle_generic_high_risk(shipment, cause_label, impact_score)
    
    def _handle_vehicle_breakdown(self, shipment: ShipmentData, impact: float,
                                  carrier_trust: float) -> AgentRecommendation:
        """Recovery strategy for vehicle breakdown"""
        severity = "CRITICAL"
        message = (
            f"CRITICAL RECOVERY NEEDED: Vehicle breakdown for shipment {shipment.shipment_id}. "
            f"Business impact: {impact:.1f}/100. Carrier {shipment.carrier_id} trust: {carrier_trust:.1f}. "
            f"Immediate replacement vehicle required."
        )
        
        actions = [
            "IMMEDIATE: Contact carrier for replacement vehicle ETA",
            "Identify backup carriers in the area",
            "Assess cargo condition and temperature (if applicable)",
            "Notify distributor of delay and provide updated ETA",
            "Document incident for insurance/claims"
        ]
        
        if carrier_trust < 70:
            actions.append("RECOMMEND: Switch to alternate carrier immediately")
            actions.append("Flag this carrier for performance review")
        
        return AgentRecommendation(
            agent_type=self.agent_type,
            message=message,
            confidence=0.95,
            severity=severity,
            action_items=actions
        )
    
    def _handle_temp_breach(self, shipment: ShipmentData, impact: float) -> AgentRecommendation:
        """Recovery strategy for temperature breach"""
        breach_count = shipment.temp_breach_count
        severity = "CRITICAL" if breach_count >= 2 else "HIGH"
        
        message = (
            f"TEMPERATURE BREACH ALERT: Shipment {shipment.shipment_id} has {breach_count} temperature breaches. "
            f"Business impact: {impact:.1f}/100. "
            f"Product quality may be compromised."
        )
        
        actions = [
            "IMMEDIATE: Verify current temperature status",
            "Assess product viability and safety",
            "Document breach incidents with timestamps",
            "Notify quality control team",
            "Contact carrier to check refrigeration system",
            "Consider rerouting to nearest inspection facility"
        ]
        
        if breach_count >= 2:
            actions.append("RECOMMEND: Reject shipment and file claim")
            actions.append("Arrange return logistics or disposal")
        
        return AgentRecommendation(
            agent_type=self.agent_type,
            message=message,
            confidence=0.92,
            severity=severity,
            action_items=actions
        )
    
    def _handle_route_deviation(self, shipment: ShipmentData, impact: float) -> AgentRecommendation:
        """Recovery strategy for major route deviation"""
        deviation = shipment.route_deviation_km
        
        message = (
            f"ROUTE DEVIATION ALERT: Shipment {shipment.shipment_id} deviated {deviation:.0f}km from planned route. "
            f"Business impact: {impact:.1f}/100. "
            f"Investigate cause and redirect if necessary."
        )
        
        actions = [
            f"Contact carrier immediately - explain {deviation:.0f}km deviation",
            "Verify cargo security and seal integrity",
            "Request carrier justification for route change",
            "Calculate updated ETA based on current location",
            "Monitor shipment continuously until back on route",
            "Document incident for audit trail"
        ]
        
        if deviation > 150:
            actions.append("RECOMMEND: Request immediate route correction")
        
        return AgentRecommendation(
            agent_type=self.agent_type,
            message=message,
            confidence=0.88,
            severity="HIGH",
            action_items=actions
        )
    
    def _handle_payment_anomaly(self, shipment: ShipmentData, impact: float,
                                trust_scores: dict) -> AgentRecommendation:
        """Recovery strategy for payment anomalies"""
        delay_days = shipment.payment_delay_days
        splits = shipment.payment_split_count
        supplier_trust = trust_scores.get(shipment.supplier_id, 100)
        
        message = (
            f"PAYMENT ANOMALY: Shipment {shipment.shipment_id} has payment delay of {delay_days:.0f} days "
            f"with {splits} payment splits. Business impact: {impact:.1f}/100. "
            f"Supplier {shipment.supplier_id} trust: {supplier_trust:.1f}."
        )
        
        actions = [
            "Contact supplier accounting department immediately",
            "Request payment plan with concrete dates",
            "Verify invoice accuracy and disputes",
            "Escalate to finance team for collection"
        ]
        
        if delay_days > 30:
            actions.append("RECOMMEND: Suspend new orders until payment received")
        
        return AgentRecommendation(
            agent_type=self.agent_type,
            message=message,
            confidence=0.85,
            severity="HIGH",
            action_items=actions
        )
    
    def _handle_severe_delay(self, shipment: ShipmentData, impact: float,
                            carrier_trust: float) -> AgentRecommendation:
        """Recovery strategy for severe delays"""
        message = (
            f"SEVERE DELAY: Shipment {shipment.shipment_id} critically delayed. "
            f"Business impact: {impact:.1f}/100. Carrier trust: {carrier_trust:.1f}. "
            f"Immediate action needed to minimize losses."
        )
        
        actions = [
            "Request immediate status update from carrier",
            "Calculate realistic revised ETA",
            "Notify all stakeholders of delay",
            "Assess customer impact and prepare compensation",
            "Document delay for SLA breach claims"
        ]
        
        if carrier_trust < 70:
            actions.append("Consider rerouting shipment to alternate carrier")
        
        return AgentRecommendation(
            agent_type=self.agent_type,
            message=message,
            confidence=0.82,
            severity="HIGH",
            action_items=actions
        )
    
    def _handle_generic_high_risk(self, shipment: ShipmentData, cause: str,
                                  impact: float) -> AgentRecommendation:
        """Generic recovery strategy for HIGH risk"""
        message = (
            f"HIGH RISK EVENT: Shipment {shipment.shipment_id} flagged for {cause}. "
            f"Business impact: {impact:.1f}/100. Review and mitigate immediately."
        )
        
        actions = [
            "Investigate root cause of high risk classification",
            "Contact all involved parties for status update",
            "Assess options for mitigation",
            "Document incident details",
            "Monitor shipment closely until resolution"
        ]
        
        return AgentRecommendation(
            agent_type=self.agent_type,
            message=message,
            confidence=0.75,
            severity="HIGH",
            action_items=actions
        )
