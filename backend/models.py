from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from enum import Enum

# Shipment Status Enum
class ShipmentStatus(str, Enum):
    CREATED = "CREATED"           # Supplier creates booking
    ACCEPTED = "ACCEPTED"         # Distributor accepts
    REJECTED = "REJECTED"         # Distributor rejects
    IN_TRANSIT = "IN_TRANSIT"     # Carrier starts transport
    DELAYED = "DELAYED"           # Incident reported
    DELIVERED = "DELIVERED"       # Successfully delivered
    CANCELLED = "CANCELLED"       # Cancelled by any party

# Risk Level Mapping (Fixed)
RISK_LEVELS = {
    0: "LOW",
    1: "MEDIUM",
    2: "HIGH"
}

# Cause Codes (Fixed)
CAUSE_CODES = {
    1: "DELAY",
    2: "ROUTE_DEVIATION",
    3: "PAYMENT_ANOMALY",
    4: "TEMP_BREACH",
    5: "VEHICLE_BREAKDOWN",
    6: "DRIVER_REST_DELAY"
}

# Trust Status Mapping
TRUST_STATUS = {
    "RELIABLE": (85, 100),
    "MONITOR": (70, 84),
    "HIGH_RISK": (50, 69),
    "CRITICAL": (0, 49)
}


class ShipmentData(BaseModel):
    shipment_id: str
    supplier_id: str
    carrier_id: str
    distributor_id: str
    origin: str
    destination: str
    planned_duration_hours: float
    start_timestamp: str
    planned_arrival: str
    billed_amount: float = 0.0
    invoice_id: str = ""
    payment_due_days: int = 30
    payment_delay_days: float = 0.0
    vehicle_breakdown: bool = False
    route_deviation_km: float = 0.0
    temp_breach_count: int = 0
    rest_delay_hours: float = 0.0
    unscheduled_stop_hours: float = 0.0
    payment_split_count: int = 1
    shipment_status: str = ShipmentStatus.IN_TRANSIT  # Updated to use enum
    # Optional field for actual arrival (not in CSV)
    actual_arrival: Optional[str] = None
    # New fields for lifecycle management
    created_at: Optional[str] = None
    updated_at: Optional[str] = None
    incidents: List[dict] = []
    rejection_reason: Optional[str] = None
    
    # Computed field for rest stop duration (alias for rest_delay_hours)
    @property
    def rest_stop_duration(self) -> float:
        return self.rest_delay_hours


class CreateShipmentRequest(BaseModel):
    """Simplified model for creating shipments from frontend"""
    supplier_id: str
    carrier_id: str
    distributor_id: str
    
    # Accept both frontend and backend field names
    origin: Optional[str] = None
    destination: Optional[str] = None
    pickup_location: Optional[str] = None
    delivery_location: Optional[str] = None
    
    planned_duration_hours: float
    billed_amount: Optional[float] = 5000.0
    
    # Optional fields with defaults
    invoice_id: Optional[str] = None
    payment_due_days: Optional[int] = 30
    vehicle_breakdown: Optional[bool] = False
    route_deviation_km: Optional[float] = 0.0
    temp_breach_count: Optional[int] = 0
    rest_delay_hours: Optional[float] = 0.0
    unscheduled_stop_hours: Optional[float] = 0.0
    payment_split_count: Optional[int] = 1
    
    @property
    def get_origin(self) -> str:
        """Get origin from either field name"""
        return self.origin or self.pickup_location or "Unknown"
    
    @property
    def get_destination(self) -> str:
        """Get destination from either field name"""
        return self.destination or self.delivery_location or "Unknown"


class AgentRecommendation(BaseModel):
    """Model for AI agent recommendations"""
    agent_type: str
    message: str
    confidence: float
    severity: str
    action_items: List[str]


class ShipmentResponse(BaseModel):
    shipment_id: str
    supplier_id: str
    carrier_id: str
    distributor_id: str
    origin: str
    destination: str
    shipment_status: str
    risk_level: int
    risk_label: str
    cause_code: int
    cause_label: str
    anomaly_flag: bool
    blockchain_logged: bool = False
    tx_id: Optional[str] = None
    # Optional fields for display
    current_progress_ratio: Optional[float] = None
    delay_hours: Optional[float] = None


class ShipmentDetailResponse(BaseModel):
    shipment_id: str
    supplier_id: str
    carrier_id: str
    distributor_id: str
    origin: str
    destination: str
    shipment_status: str
    start_timestamp: str
    risk_level: int
    cause_label: str
    impact_score: float
    anomaly_score: float
    delay_hours: float
    current_progress_ratio: float
    blockchain_logged: bool
    tx_id: Optional[str] = None
    # Trust scores for actors
    supplier_trust: float
    carrier_trust: float
    distributor_trust: float


class ActorResponse(BaseModel):
    actor_id: str
    actor_type: str
    trust_score: float
    status: str


class IncidentReport(BaseModel):
    """Model for reporting incidents"""
    type: str  # DELAY, BREAKDOWN, WEATHER, etc.
    description: str
    severity: Optional[str] = "MEDIUM"


class StatusUpdateRequest(BaseModel):
    """Model for updating shipment status"""
    new_status: ShipmentStatus


class RejectShipmentRequest(BaseModel):
    """Model for rejecting shipment"""
    reason: str


def get_trust_status(score: float) -> str:
    """Convert trust score to status label"""
    if score >= 85:
        return "Reliable"
    elif score >= 70:
        return "Monitor"
    elif score >= 50:
        return "High Risk"
    else:
        return "Critical"
