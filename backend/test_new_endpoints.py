import requests
import json

BASE_URL = "http://localhost:8000"

print("=" * 70)
print("TESTING NEW ENDPOINTS")
print("=" * 70)

# Test 1: Supplier Trust Overview
print("\n1. Testing Supplier Trust Overview")
print("-" * 70)
response = requests.get(f"{BASE_URL}/supplier/SUP001/trust-overview")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Supplier: {data['supplier_id']}")
    print(f"Carriers: {len(data['carriers'])}")
    print(f"Distributors: {len(data['distributors'])}")
    print(f"Total Shipments: {data['total_shipments']}")
    print("\nCarriers:")
    for carrier in data['carriers']:
        print(f"  - {carrier['actor_id']}: Trust={carrier['trust_score']}, Status={carrier['status']}")

# Test 2: Carrier Trust Overview
print("\n2. Testing Carrier Trust Overview")
print("-" * 70)
response = requests.get(f"{BASE_URL}/carrier/CAR001/trust-overview")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Carrier: {data['carrier_id']}")
    print(f"Suppliers: {len(data['suppliers'])}")
    print(f"Distributors: {len(data['distributors'])}")

# Test 3: Distributor Trust Overview
print("\n3. Testing Distributor Trust Overview")
print("-" * 70)
response = requests.get(f"{BASE_URL}/distributor/DIST001/trust-overview")
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Distributor: {data['distributor_id']}")
    print(f"Suppliers: {len(data['suppliers'])}")
    print(f"Carriers: {len(data['carriers'])}")

# Test 4: Create Shipment
print("\n4. Testing Create Shipment")
print("-" * 70)
new_shipment = {
    "shipment_id": "TEST_NEW_001",
    "supplier_id": "SUP001",
    "carrier_id": "CAR001",
    "distributor_id": "DIST001",
    "origin": "New York",
    "destination": "Los Angeles",
    "planned_duration_hours": 48,
    "start_timestamp": "2026-03-01T10:00:00",
    "planned_arrival": "2026-03-03T10:00:00",
    "billed_amount": 5000,
    "invoice_id": "INV_TEST_001",
    "payment_due_days": 30,
    "payment_delay_days": 0,
    "vehicle_breakdown": False,
    "route_deviation_km": 0,
    "temp_breach_count": 0,
    "rest_delay_hours": 0,
    "unscheduled_stop_hours": 0,
    "payment_split_count": 1,
    "shipment_status": "IN_TRANSIT"
}

response = requests.post(f"{BASE_URL}/shipments/create", json=new_shipment)
print(f"Status: {response.status_code}")
if response.status_code == 200:
    data = response.json()
    print(f"Success: {data['success']}")
    print(f"Shipment ID: {data['shipment_id']}")
    print(f"Risk Level: {data['analysis']['risk_level']} ({data['analysis']['risk_label']})")
    print(f"Anomaly Score: {data['analysis']['anomaly_score']}")
    print(f"Blockchain Logged: {data['blockchain']['logged']}")
    print(f"Trust Scores:")
    print(f"  - Supplier: {data['trust_scores']['supplier']}")
    print(f"  - Carrier: {data['trust_scores']['carrier']}")
    print(f"  - Distributor: {data['trust_scores']['distributor']}")

print("\n" + "=" * 70)
print("✅ ALL TESTS COMPLETED")
print("=" * 70)
