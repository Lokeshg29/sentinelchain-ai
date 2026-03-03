from datetime import datetime
from typing import Dict, Tuple
from models import ShipmentData, RISK_LEVELS, CAUSE_CODES
from ml_model import anomaly_detector


class RiskEngine:
    """
    Core risk detection engine with rule-based + ML anomaly detection
    
    Dynamic and configurable thresholds for risk classification
    """
    
    def __init__(self):
        self.ml_detector = anomaly_detector
        
        # CONFIGURABLE THRESHOLDS - Can be adjusted based on business needs
        self.thresholds = {
            # Delay thresholds (in hours)
            'delay_high': 24,      # > 24 hours = HIGH risk
            'delay_medium': 6,     # > 6 hours = MEDIUM risk
            
            # Temperature breach thresholds
            'temp_breach_high': 2,  # >= 2 breaches = HIGH risk
            'temp_breach_medium': 1, # >= 1 breach = MEDIUM risk
            
            # Payment anomaly thresholds
            'payment_split_high': 3,    # > 3 splits = potential fraud
            'payment_delay_high': 15,   # > 15 days = HIGH risk
            'payment_delay_medium': 7,  # > 7 days = MEDIUM risk
            
            # Route deviation thresholds (in km)
            'route_deviation_high': 150,   # > 150 km = HIGH risk
            'route_deviation_medium': 50,  # > 50 km = MEDIUM risk
            
            # Rest delay threshold (in hours)
            'rest_delay_medium': 6,  # > 6 hours = MEDIUM risk
            
            # ML anomaly score threshold
            'anomaly_score_threshold': 0.7  # > 0.7 = flag as anomaly
        }
    
    def update_thresholds(self, new_thresholds: dict):
        """
        Update risk thresholds dynamically
        Allows for business rule adjustments without code changes
        """
        self.thresholds.update(new_thresholds)
        print(f"[Risk Engine] Thresholds updated: {new_thresholds}")
    
    def get_thresholds(self) -> dict:
        """Get current threshold configuration"""
        return self.thresholds.copy()
    
    def calculate_delay(self, planned_arrival: str, actual_arrival: str) -> float:
        """
        Calculate delay in hours between planned and actual arrival
        """
        try:
            planned = datetime.fromisoformat(planned_arrival.replace('Z', '+00:00'))
            actual = datetime.fromisoformat(actual_arrival.replace('Z', '+00:00'))
            delay = (actual - planned).total_seconds() / 3600
            return max(0, delay)  # No negative delays
        except:
            return 0.0
    
    def extract_ml_features(self, shipment: ShipmentData, delay_hours: float) -> dict:
        """
        Extract features for ML anomaly detection
        """
        return {
            'delay_hours': delay_hours,
            'unscheduled_stop_hours': shipment.unscheduled_stop_hours,
            'rest_stop_duration': shipment.rest_stop_duration,
            'payment_split_count': shipment.payment_split_count,
            'payment_delay_days': shipment.payment_delay_days
        }
    
    def apply_decision_tree(self, shipment: ShipmentData, delay_hours: float, 
                           anomaly_result: dict) -> Tuple[int, int]:
        """
        Apply DYNAMIC decision tree logic to determine risk level and cause
        Uses configurable thresholds for flexible risk classification
        
        Returns:
            (risk_level: int, cause_code: int)
        """
        # Priority 1: Vehicle breakdown (always HIGH)
        if shipment.vehicle_breakdown:
            return (2, 5)  # HIGH, VEHICLE_BREAKDOWN
        
        # Priority 2: Temperature breach (DYNAMIC thresholds)
        if shipment.temp_breach_count >= self.thresholds['temp_breach_high']:
            return (2, 4)  # HIGH, TEMP_BREACH
        elif shipment.temp_breach_count >= self.thresholds['temp_breach_medium']:
            return (1, 4)  # MEDIUM, TEMP_BREACH
        
        # Priority 3: Payment anomaly (DYNAMIC thresholds)
        if (shipment.payment_split_count > self.thresholds['payment_split_high'] or 
            shipment.payment_delay_days > self.thresholds['payment_delay_medium']):
            if shipment.payment_delay_days > self.thresholds['payment_delay_high']:
                return (2, 3)  # HIGH, PAYMENT_ANOMALY
            else:
                return (1, 3)  # MEDIUM, PAYMENT_ANOMALY
        
        # Priority 4: Route deviation (DYNAMIC thresholds)
        if shipment.route_deviation_km > self.thresholds['route_deviation_medium']:
            if shipment.route_deviation_km > self.thresholds['route_deviation_high']:
                return (2, 2)  # HIGH, ROUTE_DEVIATION
            else:
                return (1, 2)  # MEDIUM, ROUTE_DEVIATION
        
        # Priority 5: Driver rest delay (DYNAMIC threshold)
        if shipment.rest_stop_duration > self.thresholds['rest_delay_medium']:
            return (1, 6)  # MEDIUM, DRIVER_REST_DELAY
        
        # Priority 6: Delay-based classification (DYNAMIC thresholds)
        if delay_hours > self.thresholds['delay_high']:
            return (2, 1)  # HIGH, DELAY
        elif delay_hours > self.thresholds['delay_medium']:
            return (1, 1)  # MEDIUM, DELAY
        
        # Priority 7: ML-detected anomaly without clear cause (DYNAMIC threshold)
        if anomaly_result['anomaly_flag']:
            if anomaly_result['anomaly_score'] > self.thresholds['anomaly_score_threshold']:
                return (1, 1)  # MEDIUM, DELAY
        
        # Default: LOW risk, DELAY (catch-all)
        return (0, 1)  # LOW, DELAY
    
    def calculate_impact_score(self, risk_level: int, delay_hours: float, 
                               anomaly_score: float, shipment: ShipmentData) -> float:
        """
        Calculate impact score (0-100) based on multiple factors
        Higher score = greater business impact
        """
        # Base score from risk level
        base_scores = {0: 10, 1: 40, 2: 70}
        score = base_scores[risk_level]
        
        # Add delay impact (up to +20)
        delay_impact = min(20, delay_hours * 0.5)
        score += delay_impact
        
        # Add anomaly score impact (up to +15)
        score += anomaly_score * 15
        
        # Add route deviation impact (up to +10)
        if shipment.route_deviation_km > 50:
            score += min(10, shipment.route_deviation_km / 20)
        
        # Add payment risk impact (up to +10)
        if shipment.payment_delay_days > 0:
            score += min(10, shipment.payment_delay_days * 0.5)
        
        # Critical multipliers
        if shipment.vehicle_breakdown:
            score *= 1.2
        if shipment.temp_breach_count > 0:
            score *= 1.1
        
        return round(min(100, score), 2)
    
    def analyze_shipment(self, shipment: ShipmentData) -> dict:
        """
        Main analysis pipeline for a shipment
        
        Returns comprehensive risk analysis with:
        - risk_level, risk_label
        - cause_code, cause_label
        - anomaly_score, anomaly_flag
        - impact_score
        - delay_hours
        """
        # Step 1: Calculate delay
        delay_hours = 0.0
        if shipment.actual_arrival:
            delay_hours = self.calculate_delay(
                shipment.planned_arrival, 
                shipment.actual_arrival
            )
        
        # Step 2: ML anomaly detection
        features = self.extract_ml_features(shipment, delay_hours)
        anomaly_result = self.ml_detector.predict(features)
        
        # Step 3: Apply decision tree logic
        risk_level, cause_code = self.apply_decision_tree(
            shipment, delay_hours, anomaly_result
        )
        
        # Step 4: Calculate impact score
        impact_score = self.calculate_impact_score(
            risk_level, delay_hours, 
            anomaly_result['anomaly_score'], 
            shipment
        )
        
        # Return complete analysis
        return {
            'shipment_id': shipment.shipment_id,
            'risk_level': risk_level,
            'risk_label': RISK_LEVELS[risk_level],
            'cause_code': cause_code,
            'cause_label': CAUSE_CODES[cause_code],
            'anomaly_score': anomaly_result['anomaly_score'],
            'anomaly_flag': anomaly_result['anomaly_flag'],
            'impact_score': impact_score,
            'delay_hours': round(delay_hours, 2),
            'actors': {
                'supplier_id': shipment.supplier_id,
                'carrier_id': shipment.carrier_id,
                'distributor_id': shipment.distributor_id
            }
        }


# Global risk engine instance
risk_engine = RiskEngine()
