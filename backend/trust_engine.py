from typing import Dict
from models import get_trust_status


class TrustEngine:
    """
    Manages trust score evolution for supply chain actors
    Actor types: SUPPLIER, CARRIER, DISTRIBUTOR
    """
    
    def __init__(self):
        # Initialize trust scores (default: 85 = Reliable)
        self.trust_scores: Dict[str, float] = {}
        self.actor_types: Dict[str, str] = {}
        self.event_counts: Dict[str, int] = {}
    
    def initialize_actor(self, actor_id: str, actor_type: str, initial_score: float = 85.0):
        """Register a new actor with initial trust score"""
        if actor_id not in self.trust_scores:
            self.trust_scores[actor_id] = initial_score
            self.actor_types[actor_id] = actor_type
            self.event_counts[actor_id] = 0
    
    def update_trust(self, actor_id: str, risk_level: int, impact_score: float):
        """
        Update trust score based on risk event
        
        Risk Level Impact:
        - LOW (0): +0.5 to +1.0 (reward good behavior)
        - MEDIUM (1): -1.0 to -3.0 (minor penalty)
        - HIGH (2): -5.0 to -15.0 (major penalty, scaled by impact)
        """
        if actor_id not in self.trust_scores:
            return
        
        current_score = self.trust_scores[actor_id]
        self.event_counts[actor_id] += 1
        
        # Calculate trust delta (STRICT BUSINESS RULES)
        if risk_level == 0:  # LOW
            delta = 0.5  # Small reward
        elif risk_level == 1:  # MEDIUM
            delta = -2.0  # Moderate penalty
        else:  # HIGH
            delta = -8.0  # Major penalty
        
        # Apply decay factor for repeated issues
        if self.event_counts[actor_id] > 5:
            penalty_multiplier = 1 + (self.event_counts[actor_id] - 5) * 0.1
            if delta < 0:
                delta *= penalty_multiplier
        
        # Update score with bounds [0, 100]
        new_score = max(0.0, min(100.0, current_score + delta))
        self.trust_scores[actor_id] = round(new_score, 2)
    
    def get_trust_score(self, actor_id: str) -> float:
        """Get current trust score for actor"""
        return self.trust_scores.get(actor_id, 85.0)
    
    def get_actor_status(self, actor_id: str) -> str:
        """Get trust status label for actor"""
        score = self.get_trust_score(actor_id)
        return get_trust_status(score)
    
    def get_all_actors(self) -> list:
        """Get all actors with their trust scores and status"""
        actors = []
        for actor_id in self.trust_scores:
            actors.append({
                'actor_id': actor_id,
                'actor_type': self.actor_types.get(actor_id, 'UNKNOWN'),
                'trust_score': self.trust_scores[actor_id],
                'status': self.get_actor_status(actor_id)
            })
        return actors
    
    def should_log_to_blockchain(self, actor_id: str, risk_level: int) -> bool:
        """
        Determine if event should be logged to blockchain
        Criteria: ONLY HIGH risk (2)
        
        Trust warnings shown in dashboard without blockchain logging.
        """
        return risk_level == 2  # Only HIGH risk events


# Global trust engine instance
trust_engine = TrustEngine()
