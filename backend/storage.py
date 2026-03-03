"""
Simple JSON file-based storage for shipments and actors
"""
import json
from pathlib import Path
from typing import List, Optional
from models import ShipmentData, ShipmentStatus
from fastapi import HTTPException

DATA_DIR = Path("data")
DATA_DIR.mkdir(exist_ok=True)

SHIPMENTS_FILE = DATA_DIR / "shipments_storage.json"
ACTORS_FILE = DATA_DIR / "actors_storage.json"


def save_shipment(shipment: ShipmentData):
    """Save or update a shipment"""
    # Load existing shipments
    if SHIPMENTS_FILE.exists():
        with open(SHIPMENTS_FILE, 'r') as f:
            shipments = json.load(f)
    else:
        shipments = []
    
    # Convert to dict
    shipment_dict = shipment.dict()
    
    # Update or append
    existing_index = next(
        (i for i, s in enumerate(shipments) if s['shipment_id'] == shipment.shipment_id),
        None
    )
    
    if existing_index is not None:
        shipments[existing_index] = shipment_dict
    else:
        shipments.append(shipment_dict)
    
    # Save
    with open(SHIPMENTS_FILE, 'w') as f:
        json.dump(shipments, f, indent=2)
    
    return shipment


def get_shipment(shipment_id: str) -> ShipmentData:
    """Get a shipment by ID"""
    if not SHIPMENTS_FILE.exists():
        raise HTTPException(status_code=404, detail="Shipment not found")
    
    with open(SHIPMENTS_FILE, 'r') as f:
        shipments = json.load(f)
    
    shipment_data = next(
        (s for s in shipments if s['shipment_id'] == shipment_id),
        None
    )
    
    if not shipment_data:
        raise HTTPException(status_code=404, detail="Shipment not found")
    
    return ShipmentData(**shipment_data)


def get_all_shipments() -> List[ShipmentData]:
    """Get all shipments"""
    if not SHIPMENTS_FILE.exists():
        return []
    
    with open(SHIPMENTS_FILE, 'r') as f:
        shipments = json.load(f)
    
    return [ShipmentData(**s) for s in shipments]


def get_shipments_by_status(status: ShipmentStatus) -> List[ShipmentData]:
    """Get shipments by status"""
    all_shipments = get_all_shipments()
    return [s for s in all_shipments if s.shipment_status == status]


def get_shipments_by_actor(actor_id: str, role: str) -> List[ShipmentData]:
    """Get shipments for a specific actor based on their role"""
    all_shipments = get_all_shipments()
    
    if role == "supplier":
        return [s for s in all_shipments if s.supplier_id == actor_id]
    elif role == "carrier":
        return [s for s in all_shipments if s.carrier_id == actor_id]
    elif role == "distributor":
        return [s for s in all_shipments if s.distributor_id == actor_id]
    else:
        return all_shipments  # Admin sees all


def save_actor(actor: dict):
    """Save or update an actor"""
    # Load existing actors
    if ACTORS_FILE.exists():
        with open(ACTORS_FILE, 'r') as f:
            actors = json.load(f)
    else:
        actors = []
    
    # Update or append
    existing_index = next(
        (i for i, a in enumerate(actors) if a['actor_id'] == actor['actor_id']),
        None
    )
    
    if existing_index is not None:
        actors[existing_index] = actor
    else:
        actors.append(actor)
    
    # Save
    with open(ACTORS_FILE, 'w') as f:
        json.dump(actors, f, indent=2)
    
    return actor


def get_actor(actor_id: str) -> dict:
    """Get an actor by ID"""
    if not ACTORS_FILE.exists():
        raise HTTPException(status_code=404, detail="Actor not found")
    
    with open(ACTORS_FILE, 'r') as f:
        actors = json.load(f)
    
    actor = next(
        (a for a in actors if a['actor_id'] == actor_id),
        None
    )
    
    if not actor:
        raise HTTPException(status_code=404, detail="Actor not found")
    
    return actor


def get_all_actors() -> List[dict]:
    """Get all actors"""
    if not ACTORS_FILE.exists():
        return []
    
    with open(ACTORS_FILE, 'r') as f:
        actors = json.load(f)
    
    return actors


def initialize_storage_from_csv():
    """
    Initialize storage from existing CSV data if storage files don't exist
    This ensures backward compatibility
    """
    import pandas as pd
    
    # Only initialize if storage doesn't exist
    if SHIPMENTS_FILE.exists():
        return
    
    try:
        # Load from CSV
        df = pd.read_csv(DATA_DIR / "shipments.csv")
        
        shipments = []
        for _, row in df.iterrows():
            shipment_dict = row.to_dict()
            # Ensure shipment_status exists
            if 'shipment_status' not in shipment_dict:
                shipment_dict['shipment_status'] = ShipmentStatus.IN_TRANSIT
            shipments.append(shipment_dict)
        
        # Save to JSON
        with open(SHIPMENTS_FILE, 'w') as f:
            json.dump(shipments, f, indent=2)
        
        print(f"✅ Initialized storage with {len(shipments)} shipments from CSV")
    except Exception as e:
        print(f"⚠️  Could not initialize from CSV: {e}")
