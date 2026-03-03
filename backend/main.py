from fastapi import FastAPI, HTTPException, Header
from fastapi.middleware.cors import CORSMiddleware
import pandas as pd
import uvicorn
from typing import List, Optional, Dict
import os
from datetime import datetime

from models import (
    ShipmentData, ShipmentResponse, ShipmentDetailResponse, 
    ActorResponse, RISK_LEVELS, CAUSE_CODES, CreateShipmentRequest,
    ShipmentStatus, IncidentReport, StatusUpdateRequest, RejectShipmentRequest
)
from risk_engine import risk_engine
from trust_engine import trust_engine
from ml_model import anomaly_detector
from agent_coordinator import agent_coordinator
from monitoring_engine import monitoring_engine
from blockchain_service import blockchain_service

# Initialize FastAPI app
app = FastAPI(
    title="Supply Chain Risk Monitor API",
    description="AI-Powered Supply Chain Risk Detection Backend",
    version="1.0.0"
)

# CORS middleware for frontend integration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Global storage for processed shipments
processed_shipments = {}
shipment_data_store = {}  # Store original shipment data for agent analysis
blockchain_transactions = {}


@app.on_event("startup")
async def startup_event():
    """
    Initialize system on startup:
    1. Train/load ML model
    2. Load and process shipment data
    3. Initialize trust scores
    4. Run AI agent analysis
    5. Log HIGH risk events to blockchain
    """
    print("🚀 Starting Supply Chain Risk Monitor Backend...")
    
    # Initialize ML model
    print("📊 Initializing ML Anomaly Detector...")
    anomaly_detector.train()
    
    # Load shipment data
    print("📦 Loading shipment data...")
    csv_path = "data/shipments.csv"  # Relative to backend directory
    if os.path.exists(csv_path):
        df = pd.read_csv(csv_path)
        
        # Process each shipment
        for _, row in df.iterrows():
            shipment = ShipmentData(**row.to_dict())
            
            # Store original shipment data
            shipment_data_store[shipment.shipment_id] = shipment
            
            # Initialize actors
            trust_engine.initialize_actor(shipment.supplier_id, "SUPPLIER")
            trust_engine.initialize_actor(shipment.carrier_id, "CARRIER")
            trust_engine.initialize_actor(shipment.distributor_id, "DISTRIBUTOR")
            
            # Step 1: Analyze shipment with risk engine
            analysis = risk_engine.analyze_shipment(shipment)
            processed_shipments[shipment.shipment_id] = analysis
            
            # Step 2: Update trust scores for involved actors
            for actor_type, actor_key in [
                ("SUPPLIER", "supplier_id"),
                ("CARRIER", "carrier_id"),
                ("DISTRIBUTOR", "distributor_id")
            ]:
                actor_id = analysis['actors'][actor_key]
                trust_engine.update_trust(
                    actor_id,
                    analysis['risk_level'],
                    analysis['impact_score']
                )
            
            # Step 3: ONLY log to blockchain if HIGH risk (risk_level == 2)
            if analysis['risk_level'] == 2:  # HIGH risk only
                try:
                    blockchain_result = blockchain_service.log_risk(
                        shipment_id=shipment.shipment_id,
                        risk_level=analysis['risk_level'],
                        cause_code=analysis['cause_code']
                    )
                    
                    if blockchain_result['blockchain_logged']:
                        blockchain_transactions[shipment.shipment_id] = blockchain_result['blockchain_tx_id']
                        
                except Exception as e:
                    # Fault-tolerant: blockchain failure doesn't break startup
                    print(f"⚠️ [Blockchain] Failed to log {shipment.shipment_id}: {e}")
        
        print(f"✓ Processed {len(processed_shipments)} shipments")
        print(f"✓ Initialized {len(trust_engine.trust_scores)} actors")
        print(f"✓ Logged {len(blockchain_transactions)} HIGH risk events to blockchain")
        print(f"✓ Agent Coordinator ready with 3 AI agents")
    else:
        print(f"⚠ Warning: CSV file not found at {csv_path}")
    
    print("✅ Backend ready!")


def get_shipment_by_id(shipment_id: str) -> ShipmentData:
    """Helper function to retrieve shipment data"""
    if shipment_id not in shipment_data_store:
        raise HTTPException(status_code=404, detail=f"Shipment {shipment_id} not found")
    return shipment_data_store[shipment_id]


@app.get("/")
async def root():
    """API health check"""
    return {
        "status": "online",
        "service": "Supply Chain Risk Monitor",
        "version": "1.0.0",
        "endpoints": ["/shipments", "/actors", "/shipment/{id}"]
    }


@app.get("/shipments", response_model=List[ShipmentResponse])
async def get_shipments():
    """
    Get all shipments with risk analysis
    REQUIRED API CONTRACT - DO NOT MODIFY RESPONSE FORMAT
    """
    shipments = []
    
    for shipment_id, analysis in processed_shipments.items():
        # Get original shipment data
        shipment_data = shipment_data_store.get(shipment_id)
        if not shipment_data:
            continue
            
        # Check if blockchain logged
        tx_id = blockchain_transactions.get(shipment_id)
        
        shipments.append(ShipmentResponse(
            shipment_id=shipment_id,
            supplier_id=shipment_data.supplier_id,
            carrier_id=shipment_data.carrier_id,
            distributor_id=shipment_data.distributor_id,
            origin=shipment_data.origin,
            destination=shipment_data.destination,
            shipment_status=shipment_data.shipment_status,
            risk_level=analysis['risk_level'],
            risk_label=analysis['risk_label'],
            cause_code=analysis['cause_code'],
            cause_label=analysis['cause_label'],
            anomaly_flag=analysis['anomaly_flag'],
            blockchain_logged=tx_id is not None,
            tx_id=tx_id,
            current_progress_ratio=0.65,  # Simulated progress
            delay_hours=analysis.get('delay_hours', 0.0)
        ))
    
    return shipments


@app.get("/actors", response_model=List[ActorResponse])
async def get_actors():
    """
    Get all actors with trust scores and status
    REQUIRED API CONTRACT - DO NOT MODIFY RESPONSE FORMAT
    """
    actors = trust_engine.get_all_actors()
    
    return [
        ActorResponse(
            actor_id=actor['actor_id'],
            actor_type=actor['actor_type'],
            trust_score=actor['trust_score'],
            status=actor['status']
        )
        for actor in actors
    ]


@app.get("/shipment/{shipment_id}", response_model=ShipmentDetailResponse)
async def get_shipment_detail(shipment_id: str):
    """
    Get detailed risk analysis for specific shipment
    REQUIRED API CONTRACT - DO NOT MODIFY RESPONSE FORMAT
    """
    if shipment_id not in processed_shipments:
        raise HTTPException(status_code=404, detail=f"Shipment {shipment_id} not found")
    
    analysis = processed_shipments[shipment_id]
    shipment_data = get_shipment_by_id(shipment_id)
    tx_id = blockchain_transactions.get(shipment_id)
    
    # Get trust scores for all actors
    supplier_trust = trust_engine.get_trust_score(shipment_data.supplier_id)
    carrier_trust = trust_engine.get_trust_score(shipment_data.carrier_id)
    distributor_trust = trust_engine.get_trust_score(shipment_data.distributor_id)
    
    # Get monitoring state for progress
    monitoring_state = monitoring_engine.evaluate_shipment(shipment_data)
    
    return ShipmentDetailResponse(
        shipment_id=shipment_id,
        supplier_id=shipment_data.supplier_id,
        carrier_id=shipment_data.carrier_id,
        distributor_id=shipment_data.distributor_id,
        origin=shipment_data.origin,
        destination=shipment_data.destination,
        shipment_status=monitoring_state['shipment_status'],
        start_timestamp=shipment_data.start_timestamp,
        risk_level=analysis['risk_level'],
        cause_label=analysis['cause_label'],
        impact_score=analysis['impact_score'],
        anomaly_score=analysis['anomaly_score'],
        delay_hours=monitoring_state['delay_hours'],
        current_progress_ratio=monitoring_state['actual_progress'],
        blockchain_logged=tx_id is not None,
        tx_id=tx_id,
        supplier_trust=supplier_trust,
        carrier_trust=carrier_trust,
        distributor_trust=distributor_trust
    )


@app.get("/shipment/{shipment_id}/recommendations")
async def get_shipment_recommendations(shipment_id: str):
    """
    Get AI agent recommendations for specific shipment
    THIS IS THE KEY ENDPOINT FOR AI AGENT INTEGRATION
    
    Workflow:
    1. Get shipment data
    2. Get risk analysis
    3. Get monitoring state
    4. Get trust scores
    5. Call Agent Coordinator
    6. Return AI recommendations
    """
    if shipment_id not in processed_shipments:
        raise HTTPException(status_code=404, detail=f"Shipment {shipment_id} not found")
    
    # Get shipment data
    shipment = get_shipment_by_id(shipment_id)
    
    # Get risk analysis
    analysis = processed_shipments[shipment_id]
    
    # Get trust scores for all actors
    trust_scores = {
        'supplier': trust_engine.get_trust_score(shipment.supplier_id),
        'carrier': trust_engine.get_trust_score(shipment.carrier_id),
        'distributor': trust_engine.get_trust_score(shipment.distributor_id)
    }
    
    # Get monitoring state
    monitoring_state = monitoring_engine.evaluate_shipment(shipment)
    
    # Get actor history
    actor_history = {
        'carrier_events': trust_engine.event_counts.get(shipment.carrier_id, 0),
        'supplier_events': trust_engine.event_counts.get(shipment.supplier_id, 0),
        'distributor_events': trust_engine.event_counts.get(shipment.distributor_id, 0)
    }
    
    # Call Agent Coordinator - THIS IS WHERE AI MAGIC HAPPENS
    agent_analysis = agent_coordinator.analyze_shipment(
        shipment=shipment,
        risk_level=analysis['risk_level'],
        cause_code=analysis['cause_code'],
        impact_score=analysis['impact_score'],
        delay_hours=analysis['delay_hours'],
        trust_scores=trust_scores,
        actor_history=actor_history,
        monitoring_state=monitoring_state
    )
    
    # Format recommendations for frontend
    return {
        'shipment_id': shipment_id,
        'recommendations': [
            {
                'agent_type': rec.agent_type,
                'message': rec.message,
                'confidence': rec.confidence,
                'severity': rec.severity,
                'action_items': rec.action_items
            }
            for rec in agent_analysis['recommendations']
        ],
        'overall_severity': agent_analysis['overall_severity'],
        'agent_count': agent_analysis['agent_count'],
        'monitoring_state': monitoring_state
    }


@app.post("/shipments/booking-analysis")
async def analyze_booking(carrier_id: str, planned_duration: float):
    """
    Analyze carrier at booking stage (BEFORE shipment starts)
    
    This endpoint helps suppliers make informed decisions:
    - Check carrier trust score
    - Get AI predictions about potential issues
    - Receive booking recommendations
    """
    # Get carrier trust score
    carrier_trust = trust_engine.get_trust_score(carrier_id)
    
    # Get carrier history
    carrier_history = {
        'event_count': trust_engine.event_counts.get(carrier_id, 0),
        'trust_score': carrier_trust
    }
    
    # Call Agent Coordinator for booking analysis
    analysis = agent_coordinator.analyze_booking(
        carrier_id=carrier_id,
        planned_duration=planned_duration,
        carrier_trust=carrier_trust,
        carrier_history=carrier_history
    )
    
    return {
        'carrier_id': carrier_id,
        'carrier_trust': carrier_trust,
        'carrier_status': trust_engine.get_actor_status(carrier_id),
        'assessment': analysis['carrier_assessment'],
        'should_flag': analysis['should_flag_booking'],
        'overall_severity': analysis['overall_severity'],
        'recommendations': [
            {
                'agent_type': rec.agent_type,
                'message': rec.message,
                'confidence': rec.confidence,
                'severity': rec.severity,
                'action_items': rec.action_items
            }
            for rec in analysis['recommendations']
        ]
    }


@app.get("/blockchain")
async def get_blockchain_logs():
    """
    Get all blockchain transaction logs
    Only HIGH risk events are logged to blockchain
    """
    logs = []
    
    for shipment_id, tx_id in blockchain_transactions.items():
        if shipment_id in processed_shipments:
            analysis = processed_shipments[shipment_id]
            shipment = get_shipment_by_id(shipment_id)
            
            # Get blockchain verification
            verification = blockchain_service.verify_risk(shipment_id)
            
            logs.append({
                'shipment_id': shipment_id,
                'tx_id': tx_id,
                'risk_level': analysis['risk_level'],
                'risk_label': analysis['risk_label'],
                'cause_label': analysis['cause_label'],
                'impact_score': analysis['impact_score'],
                'carrier_id': shipment.carrier_id,
                'timestamp': shipment.start_timestamp,
                'blockchain_verified': verification.get('blockchain_verified', False),
                'event_count': verification.get('event_count', 0)
            })
    
    return {
        'total_logs': len(logs),
        'logs': logs,
        'blockchain_stats': blockchain_service.get_stats()
    }


@app.get("/health")
async def health_check():
    """Detailed health check"""
    return {
        "status": "healthy",
        "ml_model_trained": anomaly_detector.is_trained,
        "shipments_processed": len(processed_shipments),
        "actors_tracked": len(trust_engine.trust_scores),
        "blockchain_events": len(blockchain_transactions),
        "blockchain_enabled": blockchain_service.enabled
    }


@app.get("/blockchain/verify/{shipment_id}")
async def verify_blockchain(shipment_id: str):
    """
    Verify if a shipment exists on blockchain and get its data.
    Uses optimized direct box read (FREE, no transaction cost).
    """
    if shipment_id not in processed_shipments:
        raise HTTPException(status_code=404, detail=f"Shipment {shipment_id} not found")
    
    # Get blockchain verification
    verification = blockchain_service.verify_risk(shipment_id)
    
    # Get local analysis for comparison
    analysis = processed_shipments[shipment_id]
    
    return {
        'shipment_id': shipment_id,
        'local_risk_level': analysis['risk_level'],
        'local_risk_label': analysis['risk_label'],
        'local_cause_label': analysis['cause_label'],
        'blockchain_verification': verification
    }


@app.get("/blockchain/stats")
async def get_blockchain_stats():
    """Get blockchain service statistics and health"""
    return blockchain_service.get_stats()


# ============================================================================
# ROLE-SPECIFIC ENDPOINTS
# ============================================================================

@app.get("/supplier/{supplier_id}/shipments")
async def get_supplier_shipments(supplier_id: str):
    """Get all shipments for a specific supplier"""
    supplier_shipments = []
    
    for shipment_id, analysis in processed_shipments.items():
        shipment_data = shipment_data_store.get(shipment_id)
        if not shipment_data or shipment_data.supplier_id != supplier_id:
            continue
            
        tx_id = blockchain_transactions.get(shipment_id)
        
        supplier_shipments.append(ShipmentResponse(
            shipment_id=shipment_id,
            supplier_id=shipment_data.supplier_id,
            carrier_id=shipment_data.carrier_id,
            distributor_id=shipment_data.distributor_id,
            origin=shipment_data.origin,
            destination=shipment_data.destination,
            shipment_status=shipment_data.shipment_status,
            risk_level=analysis['risk_level'],
            risk_label=analysis['risk_label'],
            cause_code=analysis['cause_code'],
            cause_label=analysis['cause_label'],
            anomaly_flag=analysis['anomaly_flag'],
            blockchain_logged=tx_id is not None,
            tx_id=tx_id,
            current_progress_ratio=0.65,
            delay_hours=analysis.get('delay_hours', 0.0)
        ))
    
    return supplier_shipments


@app.get("/carrier/{carrier_id}/shipments")
async def get_carrier_shipments(carrier_id: str):
    """Get all shipments assigned to a specific carrier"""
    carrier_shipments = []
    
    for shipment_id, analysis in processed_shipments.items():
        shipment_data = shipment_data_store.get(shipment_id)
        if not shipment_data or shipment_data.carrier_id != carrier_id:
            continue
            
        tx_id = blockchain_transactions.get(shipment_id)
        
        carrier_shipments.append(ShipmentResponse(
            shipment_id=shipment_id,
            supplier_id=shipment_data.supplier_id,
            carrier_id=shipment_data.carrier_id,
            distributor_id=shipment_data.distributor_id,
            origin=shipment_data.origin,
            destination=shipment_data.destination,
            shipment_status=shipment_data.shipment_status,
            risk_level=analysis['risk_level'],
            risk_label=analysis['risk_label'],
            cause_code=analysis['cause_code'],
            cause_label=analysis['cause_label'],
            anomaly_flag=analysis['anomaly_flag'],
            blockchain_logged=tx_id is not None,
            tx_id=tx_id,
            current_progress_ratio=0.65,
            delay_hours=analysis.get('delay_hours', 0.0)
        ))
    
    return carrier_shipments


@app.get("/distributor/{distributor_id}/shipments")
async def get_distributor_shipments(distributor_id: str):
    """Get all shipments for a specific distributor"""
    distributor_shipments = []
    
    for shipment_id, analysis in processed_shipments.items():
        shipment_data = shipment_data_store.get(shipment_id)
        if not shipment_data or shipment_data.distributor_id != distributor_id:
            continue
            
        tx_id = blockchain_transactions.get(shipment_id)
        
        distributor_shipments.append(ShipmentResponse(
            shipment_id=shipment_id,
            supplier_id=shipment_data.supplier_id,
            carrier_id=shipment_data.carrier_id,
            distributor_id=shipment_data.distributor_id,
            origin=shipment_data.origin,
            destination=shipment_data.destination,
            shipment_status=shipment_data.shipment_status,
            risk_level=analysis['risk_level'],
            risk_label=analysis['risk_label'],
            cause_code=analysis['cause_code'],
            cause_label=analysis['cause_label'],
            anomaly_flag=analysis['anomaly_flag'],
            blockchain_logged=tx_id is not None,
            tx_id=tx_id,
            current_progress_ratio=0.65,
            delay_hours=analysis.get('delay_hours', 0.0)
        ))
    
    return distributor_shipments


@app.get("/actor/{actor_id}/trust")
async def get_actor_trust(actor_id: str):
    """Get trust score and details for a specific actor"""
    if actor_id not in trust_engine.trust_scores:
        raise HTTPException(status_code=404, detail=f"Actor {actor_id} not found")
    
    return {
        "actor_id": actor_id,
        "actor_type": trust_engine.actor_types.get(actor_id, "UNKNOWN"),
        "trust_score": trust_engine.get_trust_score(actor_id),
        "status": trust_engine.get_actor_status(actor_id),
        "event_count": trust_engine.event_counts.get(actor_id, 0)
    }


@app.get("/supplier/{supplier_id}/trust-overview")
async def get_supplier_trust_overview(supplier_id: str):
    """
    Get trust overview for supplier - shows carriers and distributors they work with
    """
    # Get all shipments for this supplier
    supplier_shipments = [
        shipment_data_store[sid] for sid in shipment_data_store
        if shipment_data_store[sid].supplier_id == supplier_id
    ]
    
    # Collect unique carriers and distributors
    carriers = {}
    distributors = {}
    
    for shipment in supplier_shipments:
        carrier_id = shipment.carrier_id
        distributor_id = shipment.distributor_id
        
        if carrier_id not in carriers:
            carriers[carrier_id] = {
                "actor_id": carrier_id,
                "actor_type": "CARRIER",
                "trust_score": trust_engine.get_trust_score(carrier_id),
                "status": trust_engine.get_actor_status(carrier_id),
                "shipment_count": 0
            }
        carriers[carrier_id]["shipment_count"] += 1
        
        if distributor_id not in distributors:
            distributors[distributor_id] = {
                "actor_id": distributor_id,
                "actor_type": "DISTRIBUTOR",
                "trust_score": trust_engine.get_trust_score(distributor_id),
                "status": trust_engine.get_actor_status(distributor_id),
                "shipment_count": 0
            }
        distributors[distributor_id]["shipment_count"] += 1
    
    return {
        "supplier_id": supplier_id,
        "carriers": list(carriers.values()),
        "distributors": list(distributors.values()),
        "total_shipments": len(supplier_shipments)
    }


@app.get("/carrier/{carrier_id}/trust-overview")
async def get_carrier_trust_overview(carrier_id: str):
    """
    Get trust overview for carrier - shows suppliers and distributors they work with
    """
    # Get all shipments for this carrier
    carrier_shipments = [
        shipment_data_store[sid] for sid in shipment_data_store
        if shipment_data_store[sid].carrier_id == carrier_id
    ]
    
    # Collect unique suppliers and distributors
    suppliers = {}
    distributors = {}
    
    for shipment in carrier_shipments:
        supplier_id = shipment.supplier_id
        distributor_id = shipment.distributor_id
        
        if supplier_id not in suppliers:
            suppliers[supplier_id] = {
                "actor_id": supplier_id,
                "actor_type": "SUPPLIER",
                "trust_score": trust_engine.get_trust_score(supplier_id),
                "status": trust_engine.get_actor_status(supplier_id),
                "shipment_count": 0
            }
        suppliers[supplier_id]["shipment_count"] += 1
        
        if distributor_id not in distributors:
            distributors[distributor_id] = {
                "actor_id": distributor_id,
                "actor_type": "DISTRIBUTOR",
                "trust_score": trust_engine.get_trust_score(distributor_id),
                "status": trust_engine.get_actor_status(distributor_id),
                "shipment_count": 0
            }
        distributors[distributor_id]["shipment_count"] += 1
    
    return {
        "carrier_id": carrier_id,
        "suppliers": list(suppliers.values()),
        "distributors": list(distributors.values()),
        "total_shipments": len(carrier_shipments)
    }


@app.get("/distributor/{distributor_id}/trust-overview")
async def get_distributor_trust_overview(distributor_id: str):
    """
    Get trust overview for distributor - shows suppliers and carriers they work with
    """
    # Get all shipments for this distributor
    distributor_shipments = [
        shipment_data_store[sid] for sid in shipment_data_store
        if shipment_data_store[sid].distributor_id == distributor_id
    ]
    
    # Collect unique suppliers and carriers
    suppliers = {}
    carriers = {}
    
    for shipment in distributor_shipments:
        supplier_id = shipment.supplier_id
        carrier_id = shipment.carrier_id
        
        if supplier_id not in suppliers:
            suppliers[supplier_id] = {
                "actor_id": supplier_id,
                "actor_type": "SUPPLIER",
                "trust_score": trust_engine.get_trust_score(supplier_id),
                "status": trust_engine.get_actor_status(supplier_id),
                "shipment_count": 0
            }
        suppliers[supplier_id]["shipment_count"] += 1
        
        if carrier_id not in carriers:
            carriers[carrier_id] = {
                "actor_id": carrier_id,
                "actor_type": "CARRIER",
                "trust_score": trust_engine.get_trust_score(carrier_id),
                "status": trust_engine.get_actor_status(carrier_id),
                "shipment_count": 0
            }
        carriers[carrier_id]["shipment_count"] += 1
    
    return {
        "distributor_id": distributor_id,
        "suppliers": list(suppliers.values()),
        "carriers": list(carriers.values()),
        "total_shipments": len(distributor_shipments)
    }


@app.get("/stats/system")
async def get_system_stats():
    """Get system-wide statistics (admin only)"""
    high_risk = sum(1 for a in processed_shipments.values() if a['risk_level'] == 2)
    medium_risk = sum(1 for a in processed_shipments.values() if a['risk_level'] == 1)
    low_risk = sum(1 for a in processed_shipments.values() if a['risk_level'] == 0)
    
    avg_trust = (sum(trust_engine.trust_scores.values()) / len(trust_engine.trust_scores)) if trust_engine.trust_scores else 0
    
    return {
        "total_shipments": len(processed_shipments),
        "high_risk_count": high_risk,
        "medium_risk_count": medium_risk,
        "low_risk_count": low_risk,
        "blockchain_logged": len(blockchain_transactions),
        "avg_trust_score": round(avg_trust, 2),
        "total_actors": len(trust_engine.trust_scores),
        "suppliers_count": sum(1 for t in trust_engine.actor_types.values() if t == "SUPPLIER"),
        "carriers_count": sum(1 for t in trust_engine.actor_types.values() if t == "CARRIER"),
        "distributors_count": sum(1 for t in trust_engine.actor_types.values() if t == "DISTRIBUTOR")
    }


@app.get("/config/thresholds")
async def get_risk_thresholds():
    """
    Get current risk classification thresholds
    Shows the dynamic parameters used by the AI model
    """
    return {
        "thresholds": risk_engine.get_thresholds(),
        "description": {
            "delay_high": "Delay hours threshold for HIGH risk classification",
            "delay_medium": "Delay hours threshold for MEDIUM risk classification",
            "temp_breach_high": "Temperature breach count for HIGH risk",
            "temp_breach_medium": "Temperature breach count for MEDIUM risk",
            "payment_split_high": "Payment split count indicating potential fraud",
            "payment_delay_high": "Payment delay days for HIGH risk",
            "payment_delay_medium": "Payment delay days for MEDIUM risk",
            "route_deviation_high": "Route deviation km for HIGH risk",
            "route_deviation_medium": "Route deviation km for MEDIUM risk",
            "rest_delay_medium": "Rest delay hours for MEDIUM risk",
            "anomaly_score_threshold": "ML anomaly score threshold for flagging"
        }
    }


@app.post("/config/thresholds")
async def update_risk_thresholds(new_thresholds: dict):
    """
    Update risk classification thresholds dynamically
    Allows business rules to be adjusted without code changes
    
    Example:
    {
        "delay_high": 30,
        "payment_delay_high": 20
    }
    """
    try:
        risk_engine.update_thresholds(new_thresholds)
        return {
            "success": True,
            "message": "Thresholds updated successfully",
            "updated_thresholds": new_thresholds,
            "current_thresholds": risk_engine.get_thresholds()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@app.post("/shipments/create")
async def create_shipment(request: CreateShipmentRequest):
    """
    Create a new shipment and analyze it in real-time
    
    This endpoint:
    1. Receives simplified shipment data from frontend
    2. Generates shipment ID and timestamps
    3. Analyzes with AI/ML
    4. Updates trust scores
    5. Logs to blockchain if HIGH risk
    6. Returns complete analysis
    """
    try:
        from datetime import datetime, timedelta
        import uuid
        
        # Generate shipment ID
        shipment_id = f"S{len(shipment_data_store) + 1:03d}"
        
        # Generate timestamps
        start_time = datetime.now()
        planned_arrival_time = start_time + timedelta(hours=request.planned_duration_hours)
        
        # Generate invoice ID if not provided
        invoice_id = request.invoice_id or f"INV{len(shipment_data_store) + 1:03d}"
        
        # Create full ShipmentData object
        shipment = ShipmentData(
            shipment_id=shipment_id,
            supplier_id=request.supplier_id,
            carrier_id=request.carrier_id,
            distributor_id=request.distributor_id,
            origin=request.get_origin,
            destination=request.get_destination,
            planned_duration_hours=request.planned_duration_hours,
            start_timestamp=start_time.isoformat(),
            planned_arrival=planned_arrival_time.isoformat(),
            billed_amount=request.billed_amount,
            invoice_id=invoice_id,
            payment_due_days=request.payment_due_days,
            payment_delay_days=0.0,
            vehicle_breakdown=request.vehicle_breakdown,
            route_deviation_km=request.route_deviation_km,
            temp_breach_count=request.temp_breach_count,
            rest_delay_hours=request.rest_delay_hours,
            unscheduled_stop_hours=request.unscheduled_stop_hours,
            payment_split_count=request.payment_split_count,
            shipment_status="IN_TRANSIT"
        )
        
        # Store shipment data
        shipment_data_store[shipment.shipment_id] = shipment
        
        # Initialize actors if new
        trust_engine.initialize_actor(shipment.supplier_id, "SUPPLIER")
        trust_engine.initialize_actor(shipment.carrier_id, "CARRIER")
        trust_engine.initialize_actor(shipment.distributor_id, "DISTRIBUTOR")
        
        # Analyze shipment with risk engine
        analysis = risk_engine.analyze_shipment(shipment)
        processed_shipments[shipment.shipment_id] = analysis
        
        # Update trust scores for involved actors
        for actor_type, actor_key in [
            ("SUPPLIER", "supplier_id"),
            ("CARRIER", "carrier_id"),
            ("DISTRIBUTOR", "distributor_id")
        ]:
            actor_id = analysis['actors'][actor_key]
            trust_engine.update_trust(
                actor_id,
                analysis['risk_level'],
                analysis['impact_score']
            )
        
        # Log to blockchain if HIGH risk
        blockchain_result = {'blockchain_logged': False, 'blockchain_tx_id': None}
        if analysis['risk_level'] == 2:  # HIGH risk only
            try:
                blockchain_result = blockchain_service.log_risk(
                    shipment_id=shipment.shipment_id,
                    risk_level=analysis['risk_level'],
                    cause_code=analysis['cause_code']
                )
                
                if blockchain_result.get('blockchain_logged'):
                    blockchain_transactions[shipment.shipment_id] = blockchain_result['blockchain_tx_id']
                    
            except Exception as e:
                print(f"⚠️ [Blockchain] Failed to log {shipment.shipment_id}: {e}")
        
        # Return complete analysis
        return {
            "success": True,
            "message": "Shipment created and analyzed successfully",
            "shipment_id": shipment.shipment_id,
            "analysis": {
                "risk_level": analysis['risk_level'],
                "risk_label": analysis['risk_label'],
                "cause_code": analysis['cause_code'],
                "cause_label": analysis['cause_label'],
                "anomaly_score": analysis['anomaly_score'],
                "anomaly_flag": analysis['anomaly_flag'],
                "impact_score": analysis['impact_score'],
                "delay_hours": analysis['delay_hours']
            },
            "blockchain": {
                "logged": blockchain_result.get('blockchain_logged', False),
                "tx_id": blockchain_result.get('blockchain_tx_id'),
                "explorer_url": blockchain_result.get('explorer_url')
            },
            "trust_scores": {
                "supplier": trust_engine.get_trust_score(shipment.supplier_id),
                "carrier": trust_engine.get_trust_score(shipment.carrier_id),
                "distributor": trust_engine.get_trust_score(shipment.distributor_id)
            }
        }
        
    except Exception as e:
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=f"Failed to create shipment: {str(e)}")


# ============================================================================
# LIFECYCLE MANAGEMENT ENDPOINTS (NEW)
# ============================================================================

@app.post("/shipments/{shipment_id}/accept")
async def accept_shipment(shipment_id: str, x_user_role: Optional[str] = None):
    """
    Accept shipment (Distributor only)
    Changes status from CREATED to ACCEPTED
    """
    from models import ShipmentStatus
    from storage import get_shipment, save_shipment
    from datetime import datetime
    
    # Role check
    user_role = (x_user_role or "guest").lower()
    if user_role != "distributor":
        raise HTTPException(status_code=403, detail="Only distributors can accept shipments")
    
    try:
        shipment = get_shipment(shipment_id)
    except:
        # Fallback to in-memory store
        if shipment_id not in shipment_data_store:
            raise HTTPException(status_code=404, detail="Shipment not found")
        shipment = shipment_data_store[shipment_id]
    
    if shipment.shipment_status != ShipmentStatus.CREATED:
        raise HTTPException(status_code=400, detail=f"Shipment cannot be accepted in current state: {shipment.shipment_status}")
    
    # Update status
    shipment.shipment_status = ShipmentStatus.ACCEPTED
    if not hasattr(shipment, 'updated_at') or not shipment.updated_at:
        shipment.updated_at = datetime.now().isoformat()
    
    # Save
    try:
        save_shipment(shipment)
    except:
        shipment_data_store[shipment_id] = shipment
    
    # Update trust scores (positive for acceptance)
    trust_engine.update_trust(shipment.supplier_id, 0, 0.5)  # Small reward
    trust_engine.update_trust(shipment.distributor_id, 0, 0.3)
    
    # Trigger AI agents
    try:
        context = {
            'shipment': shipment,
            'risk_level': processed_shipments.get(shipment_id, {}).get('risk_level', 0)
        }
        recommendations = agent_coordinator.handle_event(shipment_id, "ACCEPTED", context)
    except:
        recommendations = []
    
    return {
        "status": "accepted",
        "shipment_id": shipment_id,
        "shipment_status": shipment.shipment_status,
        "message": "Shipment accepted successfully",
        "recommendations": [
            {
                'agent_type': rec.agent_type,
                'message': rec.message,
                'confidence': rec.confidence,
                'severity': rec.severity,
                'action_items': rec.action_items
            }
            for rec in recommendations
        ]
    }


@app.post("/shipments/{shipment_id}/reject")
async def reject_shipment(shipment_id: str, request: dict, x_user_role: Optional[str] = None):
    """
    Reject shipment (Distributor only)
    Changes status from CREATED to REJECTED
    """
    from models import ShipmentStatus
    from storage import get_shipment, save_shipment
    from datetime import datetime
    
    # Role check
    user_role = (x_user_role or "guest").lower()
    if user_role != "distributor":
        raise HTTPException(status_code=403, detail="Only distributors can reject shipments")
    
    reason = request.get('reason', 'No reason provided')
    
    try:
        shipment = get_shipment(shipment_id)
    except:
        if shipment_id not in shipment_data_store:
            raise HTTPException(status_code=404, detail="Shipment not found")
        shipment = shipment_data_store[shipment_id]
    
    # Update status
    shipment.shipment_status = ShipmentStatus.REJECTED
    if not hasattr(shipment, 'rejection_reason'):
        shipment.rejection_reason = reason
    if not hasattr(shipment, 'updated_at') or not shipment.updated_at:
        shipment.updated_at = datetime.now().isoformat()
    
    # Save
    try:
        save_shipment(shipment)
    except:
        shipment_data_store[shipment_id] = shipment
    
    # Update trust scores (negative for rejection)
    trust_engine.update_trust(shipment.supplier_id, 1, -1.0)  # Penalty
    trust_engine.update_trust(shipment.distributor_id, 1, -0.5)
    
    return {
        "status": "rejected",
        "shipment_id": shipment_id,
        "shipment_status": shipment.shipment_status,
        "reason": reason,
        "message": "Shipment rejected"
    }


@app.put("/shipments/{shipment_id}/status")
async def update_shipment_status(shipment_id: str, request: dict, x_user_role: Optional[str] = None):
    """
    Update shipment status (Carrier only)
    Allows carrier to update status to IN_TRANSIT, DELIVERED, etc.
    """
    from models import ShipmentStatus
    from storage import get_shipment, save_shipment
    from datetime import datetime
    
    # Role check
    user_role = (x_user_role or "guest").lower()
    if user_role != "carrier":
        raise HTTPException(status_code=403, detail="Only carriers can update shipment status")
    
    new_status = request.get('new_status')
    if not new_status:
        raise HTTPException(status_code=400, detail="new_status is required")
    
    try:
        shipment = get_shipment(shipment_id)
    except:
        if shipment_id not in shipment_data_store:
            raise HTTPException(status_code=404, detail="Shipment not found")
        shipment = shipment_data_store[shipment_id]
    
    old_status = shipment.shipment_status
    shipment.shipment_status = new_status
    if not hasattr(shipment, 'updated_at') or not shipment.updated_at:
        shipment.updated_at = datetime.now().isoformat()
    
    # Re-evaluate risk on status change
    analysis = risk_engine.analyze_shipment(shipment)
    processed_shipments[shipment_id] = analysis
    
    # Save
    try:
        save_shipment(shipment)
    except:
        shipment_data_store[shipment_id] = shipment
    
    # Update trust based on status change
    if new_status == ShipmentStatus.IN_TRANSIT:
        trust_engine.update_trust(shipment.carrier_id, 0, 0.2)  # Small reward
    elif new_status == ShipmentStatus.DELIVERED:
        trust_engine.update_trust(shipment.carrier_id, 0, 1.0)  # Good reward
        trust_engine.update_trust(shipment.supplier_id, 0, 0.5)
    
    # Trigger AI agents
    try:
        context = {
            'shipment': shipment,
            'risk_level': analysis['risk_level'],
            'cause_code': analysis['cause_code'],
            'impact_score': analysis['impact_score'],
            'delay_hours': analysis.get('delay_hours', 0)
        }
        recommendations = agent_coordinator.handle_event(
            shipment_id,
            f"STATUS_{new_status}",
            context
        )
    except:
        recommendations = []
    
    # Blockchain logging for HIGH risk
    blockchain_result = {'blockchain_logged': False}
    if analysis['risk_level'] == 2 and shipment_id not in blockchain_transactions:
        try:
            blockchain_result = blockchain_service.log_risk(
                shipment_id=shipment_id,
                risk_level=analysis['risk_level'],
                cause_code=analysis['cause_code']
            )
            if blockchain_result.get('blockchain_logged'):
                blockchain_transactions[shipment_id] = blockchain_result['blockchain_tx_id']
        except Exception as e:
            print(f"⚠️ [Blockchain] Failed to log {shipment_id}: {e}")
    
    return {
        "status": "updated",
        "shipment_id": shipment_id,
        "old_status": old_status,
        "new_status": new_status,
        "risk_level": analysis['risk_level'],
        "risk_label": analysis['risk_label'],
        "blockchain_logged": blockchain_result.get('blockchain_logged', False),
        "recommendations": [
            {
                'agent_type': rec.agent_type,
                'message': rec.message,
                'confidence': rec.confidence,
                'severity': rec.severity,
                'action_items': rec.action_items
            }
            for rec in recommendations
        ]
    }


@app.post("/shipments/{shipment_id}/report-incident")
async def report_incident(shipment_id: str, request: dict, x_user_role: Optional[str] = None):
    """
    Report incident (Carrier/Supplier only)
    Changes status to DELAYED and triggers AI analysis
    """
    from models import ShipmentStatus
    from storage import get_shipment, save_shipment
    from datetime import datetime
    
    # Role check
    user_role = (x_user_role or "guest").lower()
    if user_role not in ["carrier", "supplier"]:
        raise HTTPException(status_code=403, detail="Only carriers/suppliers can report incidents")
    
    incident_type = request.get('type', 'UNKNOWN')
    description = request.get('description', 'No description provided')
    
    try:
        shipment = get_shipment(shipment_id)
    except:
        if shipment_id not in shipment_data_store:
            raise HTTPException(status_code=404, detail="Shipment not found")
        shipment = shipment_data_store[shipment_id]
    
    # Update status
    shipment.shipment_status = ShipmentStatus.DELAYED
    if not hasattr(shipment, 'incidents'):
        shipment.incidents = []
    shipment.incidents.append({
        "type": incident_type,
        "description": description,
        "reported_by": user_role,
        "timestamp": datetime.now().isoformat()
    })
    if not hasattr(shipment, 'updated_at') or not shipment.updated_at:
        shipment.updated_at = datetime.now().isoformat()
    
    # Re-evaluate risk (incidents increase risk)
    analysis = risk_engine.analyze_shipment(shipment)
    processed_shipments[shipment_id] = analysis
    
    # Save
    try:
        save_shipment(shipment)
    except:
        shipment_data_store[shipment_id] = shipment
    
    # Update trust (negative for incidents)
    trust_engine.update_trust(shipment.carrier_id, 1, -2.0)  # Penalty
    if user_role == "supplier":
        trust_engine.update_trust(shipment.supplier_id, 1, -1.0)
    
    # Trigger AI agents (especially Escalation and Recovery)
    try:
        context = {
            'shipment': shipment,
            'risk_level': analysis['risk_level'],
            'cause_code': analysis['cause_code'],
            'impact_score': analysis['impact_score'],
            'incident': {
                'type': incident_type,
                'description': description
            }
        }
        recommendations = agent_coordinator.handle_event(shipment_id, "INCIDENT", context)
    except:
        recommendations = []
    
    # Blockchain logging for HIGH risk incidents
    blockchain_result = {'blockchain_logged': False}
    if analysis['risk_level'] == 2:
        try:
            blockchain_result = blockchain_service.log_risk(
                shipment_id=shipment_id,
                risk_level=analysis['risk_level'],
                cause_code=analysis['cause_code']
            )
            if blockchain_result.get('blockchain_logged'):
                blockchain_transactions[shipment_id] = blockchain_result['blockchain_tx_id']
        except Exception as e:
            print(f"⚠️ [Blockchain] Failed to log {shipment_id}: {e}")
    
    return {
        "status": "incident_reported",
        "shipment_id": shipment_id,
        "shipment_status": shipment.shipment_status,
        "incident_type": incident_type,
        "risk_level": analysis['risk_level'],
        "risk_label": analysis['risk_label'],
        "blockchain_logged": blockchain_result.get('blockchain_logged', False),
        "recommendations": [
            {
                'agent_type': rec.agent_type,
                'message': rec.message,
                'confidence': rec.confidence,
                'severity': rec.severity,
                'action_items': rec.action_items
            }
            for rec in recommendations
        ]
    }


@app.get("/actors/{actor_id}/trust-history")
async def get_trust_history(actor_id: str):
    """
    Get trust score history for an actor
    Shows how trust has evolved over time
    """
    if actor_id not in trust_engine.trust_scores:
        raise HTTPException(status_code=404, detail="Actor not found")
    
    # For now, return current state
    # In production, this would query historical data
    return {
        "actor_id": actor_id,
        "actor_type": trust_engine.actor_types.get(actor_id, "UNKNOWN"),
        "current_trust": trust_engine.get_trust_score(actor_id),
        "status": trust_engine.get_actor_status(actor_id),
        "event_count": trust_engine.event_counts.get(actor_id, 0),
        "history": [
            {
                "timestamp": datetime.now().isoformat(),
                "trust_score": trust_engine.get_trust_score(actor_id),
                "event": "current_state"
            }
        ]
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True
    )

