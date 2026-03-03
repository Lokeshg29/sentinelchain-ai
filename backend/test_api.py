import requests
import json

BASE_URL = "http://localhost:8000"

print("=" * 70)
print("TESTING BACKEND API WITH BLOCKCHAIN INTEGRATION")
print("=" * 70)

# Test 1: Health Check
print("\n1. Health Check")
print("-" * 70)
response = requests.get(f"{BASE_URL}/health")
data = response.json()
print(json.dumps(data, indent=2))
print(f"✅ Blockchain Enabled: {data.get('blockchain_enabled', False)}")

# Test 2: Get All Shipments
print("\n2. Get All Shipments")
print("-" * 70)
response = requests.get(f"{BASE_URL}/shipments")
shipments = response.json()
print(f"Total Shipments: {len(shipments)}")

# Find HIGH risk shipments with blockchain
high_risk_with_blockchain = [s for s in shipments if s['risk_level'] == 2 and s['blockchain_logged']]
print(f"HIGH Risk Shipments with Blockchain: {len(high_risk_with_blockchain)}")

if high_risk_with_blockchain:
    print("\nSample HIGH Risk Shipment:")
    sample = high_risk_with_blockchain[0]
    print(f"  Shipment ID: {sample['shipment_id']}")
    print(f"  Risk Level: {sample['risk_level']} ({sample['risk_label']})")
    print(f"  Cause: {sample['cause_label']}")
    print(f"  Blockchain Logged: {sample['blockchain_logged']}")
    print(f"  TX ID: {sample['tx_id']}")

# Test 3: Blockchain Logs
print("\n3. Blockchain Logs")
print("-" * 70)
response = requests.get(f"{BASE_URL}/blockchain")
blockchain_data = response.json()
print(f"Total Blockchain Logs: {blockchain_data['total_logs']}")

if blockchain_data['logs']:
    print("\nBlockchain Logged Events:")
    for log in blockchain_data['logs']:
        print(f"  • {log['shipment_id']}: {log['risk_label']} - {log['cause_label']}")
        print(f"    TX: {log['tx_id']}")
        print(f"    Verified: {log.get('blockchain_verified', 'N/A')}")

# Test 4: Blockchain Stats
print("\n4. Blockchain Statistics")
print("-" * 70)
response = requests.get(f"{BASE_URL}/blockchain/stats")
stats = response.json()
print(json.dumps(stats, indent=2))

# Test 5: Verify Specific Shipment
if high_risk_with_blockchain:
    print("\n5. Verify Specific Shipment on Blockchain")
    print("-" * 70)
    shipment_id = high_risk_with_blockchain[0]['shipment_id']
    response = requests.get(f"{BASE_URL}/blockchain/verify/{shipment_id}")
    verification = response.json()
    print(f"Shipment: {shipment_id}")
    print(f"Local Risk: {verification['local_risk_label']}")
    print(f"Blockchain Verified: {verification['blockchain_verification'].get('blockchain_verified', False)}")
    if verification['blockchain_verification'].get('blockchain_verified'):
        print(f"Blockchain Risk: {verification['blockchain_verification']['risk_level_name']}")
        print(f"Blockchain Cause: {verification['blockchain_verification']['cause_code_name']}")
        print(f"Event Count: {verification['blockchain_verification']['event_count']}")
        print(f"Explorer: {verification['blockchain_verification']['explorer_url']}")

print("\n" + "=" * 70)
print("✅ ALL TESTS COMPLETED SUCCESSFULLY!")
print("=" * 70)
