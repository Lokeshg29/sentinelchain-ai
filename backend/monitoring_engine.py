from datetime import datetime, timedelta
from typing import Dict
import random
from models import ShipmentData

class MonitoringEngine:
    """
    Periodic monitoring simulation engine
    Simulates shipment progress using time-based logic (NO GPS)
    """
    
    def __init__(self):
        # Track last evaluation time for each shipment
        self.last_evaluation = {}
        # Simulation variance (to create realistic scenarios)
        self.simulation_mode = True
    
    def calculate_elapsed_time(self, start_timestamp: str) -> float:
        """
        Calculate hours elapsed since shipment started
        """
        try:
            start = datetime.fromisoformat(start_timestamp.replace('Z', '+00:00'))
            now = datetime.now(start.tzinfo)
            elapsed = (now - start).total_seconds() / 3600
            return max(0, elapsed)
        except:
            return 0.0
    
    def calculate_expected_progress(self, elapsed_hours: float, planned_duration: float) -> float:
        """
        Calculate expected progress ratio (0-1)
        """
        if planned_duration == 0:
            return 0.0
        progress = elapsed_hours / planned_duration
        return min(1.0, progress)  # Cap at 100%
    
    def simulate_actual_progress(self, expected_progress: float, shipment: ShipmentData) -> float:
        """
        Simulate actual progress with realistic variance
        Factors that slow down progress:
        - vehicle_breakdown: stops progress
        - route_deviation: adds delay
        - rest_delay: slows progress
        - unscheduled_stop: adds delay
        """
        actual = expected_progress
        
        # Apply operational issues
        if shipment.vehicle_breakdown:
            # Vehicle breakdown: massive delay
            actual *= 0.4  # Only 40% of expected progress
        
        if shipment.route_deviation_km > 50:
            # Route deviation slows progress
            deviation_factor = 1 - (min(shipment.route_deviation_km, 200) / 400)
            actual *= deviation_factor
        
        if shipment.rest_delay_hours > 0:
            # Rest delays reduce progress
            delay_factor = 1 - (min(shipment.rest_delay_hours, 10) / 50)
            actual *= delay_factor
        
        if shipment.unscheduled_stop_hours > 0:
            # Unscheduled stops reduce progress
            stop_factor = 1 - (min(shipment.unscheduled_stop_hours, 20) / 100)
            actual *= stop_factor
        
        # Add small random variance for realism (±5%)
        if self.simulation_mode:
            variance = random.uniform(-0.05, 0.05)
            actual += variance
        
        return max(0.0, min(1.0, actual))  # Keep in [0, 1] range
    
    def calculate_delay_hours(self, expected_progress: float, actual_progress: float, 
                             planned_duration: float) -> float:
        """
        Calculate delay in hours based on progress difference
        """
        if expected_progress == 0:
            return 0.0
        
        progress_gap = expected_progress - actual_progress
        delay = progress_gap * planned_duration
        return max(0.0, delay)
    
    def evaluate_shipment(self, shipment: ShipmentData) -> Dict:
        """
        Main monitoring evaluation cycle
        Returns updated monitoring state
        """
        # Calculate elapsed time
        elapsed_hours = self.calculate_elapsed_time(shipment.start_timestamp)
        
        # Calculate expected progress
        expected_progress = self.calculate_expected_progress(
            elapsed_hours, 
            shipment.planned_duration_hours
        )
        
        # Simulate actual progress
        actual_progress = self.simulate_actual_progress(expected_progress, shipment)
        
        # Calculate delay
        delay_hours = self.calculate_delay_hours(
            expected_progress, 
            actual_progress, 
            shipment.planned_duration_hours
        )
        
        # Determine shipment status
        if actual_progress >= 1.0:
            status = "DELIVERED"
        elif delay_hours > 12:
            status = "AT_RISK"
        elif delay_hours > 6:
            status = "DELAYED"
        elif actual_progress > 0:
            status = "IN_TRANSIT"
        else:
            status = "BOOKED"
        
        # Store evaluation timestamp
        self.last_evaluation[shipment.shipment_id] = datetime.now().isoformat()
        
        return {
            'elapsed_hours': round(elapsed_hours, 2),
            'expected_progress': round(expected_progress, 3),
            'actual_progress': round(actual_progress, 3),
            'delay_hours': round(delay_hours, 2),
            'shipment_status': status,
            'last_evaluated': self.last_evaluation[shipment.shipment_id]
        }
    
    def estimate_eta_variance(self, shipment: ShipmentData, current_delay: float) -> Dict:
        """
        Estimate future delay (for Delay Agent)
        Predicts if delay will worsen
        """
        # Get current progress
        elapsed = self.calculate_elapsed_time(shipment.start_timestamp)
        expected = self.calculate_expected_progress(elapsed, shipment.planned_duration_hours)
        
        # If already significantly delayed, predict worsening
        if current_delay > 6:
            # Extrapolate delay trend
            remaining_portion = 1 - expected
            projected_additional_delay = current_delay * remaining_portion * 0.5
            total_projected_delay = current_delay + projected_additional_delay
            
            return {
                'current_delay': current_delay,
                'projected_final_delay': round(total_projected_delay, 2),
                'will_worsen': total_projected_delay > current_delay * 1.2,
                'confidence': 0.75
            }
        else:
            return {
                'current_delay': current_delay,
                'projected_final_delay': round(current_delay * 1.1, 2),
                'will_worsen': False,
                'confidence': 0.85
            }
    
    def check_completion(self, shipment: ShipmentData) -> bool:
        """
        Check if shipment should be marked as delivered
        """
        elapsed = self.calculate_elapsed_time(shipment.start_timestamp)
        expected = self.calculate_expected_progress(elapsed, shipment.planned_duration_hours)
        return expected >= 1.0


# Global monitoring engine instance
monitoring_engine = MonitoringEngine()
