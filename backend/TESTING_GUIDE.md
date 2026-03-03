# Backend Testing Guide

## Quick Start

### 1. Setup
```bash
# Windows
setup_blockchain.bat

# Linux/Mac
chmod +x setup_blockchain.sh
./setup_blockchain.sh
```

### 2. Configure Environment
Edit `.env` and add your Algorand mnemonic:
```env
ALGORAND_MNEMONIC=your 25 word mnemonic phrase here
```

### 3. Run Backend
```bash
python main.py
```

Expected output:
```
🚀 Starting Supply Chain Risk Monitor Backend...
✅ [Blockchain] Connected to Algorand TESTNET - App ID: 756429726
📊 Initializing ML Anomaly Detector...
📦 Loading shipment data...
✓ Processed 50 shipments
✓ Initialized 30 actors
✓ Logged 8 HIGH risk events to blockchain
✓ Agent Coordinator ready with 3 AI agents
✅ Backend ready!
```

## Test Scenarios

### Test 1: Health Check
```bash
curl http://localhost:8000/health
```

Expected response:
```json
{
  "status": "healthy",
  "ml_model_trained": true,
  "shipments_processed": 50,
  "actors_tracked": 30,
  "blockchain_events": 8,
  "blockchain_enabled": true
}
```

### Test 2: Get All Shipments
```bash
curl http://localhost:8000/shipments
```

Look for HIGH risk shipments with `blockchain_logged: true`:
```json
{
  "shipment_id": "SH001",
  "risk_level": 2,
  "risk_label": "HIGH",
  "blockchain_logged": true,
  "tx_id": "YBZT4GCM3XPELS52...",
  "cause_label": "DELAY"
}
```

### Test 3: Blockchain Logs
```bash
curl http://localhost:8000/blockchain
```

Expected response:
```json
{
  "total_logs": 8,
  "logs": [
    {
      "shipment_id": "SH001",
      "tx_id": "YBZT4GCM3XPELS52...",
      "risk_level": 2,
      "risk_label": "HIGH",
      "blockchain_verified": true,
      "event_count": 1
    }
  ],
  "blockchain_stats": {
    "enabled": true,
    "app_id": 756429726,
    "network": "testnet",
    "status": "operational"
  }
}
```

### Test 4: Verify Specific Shipment
```bash
# Find a HIGH risk shipment ID from /shipments
curl http://localhost:8000/blockchain/verify/SH001
```

Expected response:
```json
{
  "shipment_id": "SH001",
  "local_risk_level": 2,
  "local_risk_label": "HIGH",
  "blockchain_verification": {
    "blockchain_verified": true,
    "risk_level": 2,
    "risk_level_name": "HIGH",
    "cause_code": 1,
    "cause_code_name": "DELAY",
    "event_count": 1,
    "explorer_url": "https://testnet.algoexplorer.io/application/756429726"
  }
}
```

### Test 5: Blockchain Statistics
```bash
curl http://localhost:8000/blockchain/stats
```

Expected response:
```json
{
  "enabled": true,
  "app_id": 756429726,
  "app_address": "ALGORAND_APP_ADDRESS",
  "creator": "MC5DAH4U4JNFKA3T7OXTDFLHU3VIOSXOUNKUX7AYTE5LQUA6TUXIN3KRSE",
  "balance": 0.5,
  "network": "testnet",
  "status": "operational"
}
```

### Test 6: Shipment Detail with Blockchain
```bash
curl http://localhost:8000/shipment/SH001
```

Expected response includes blockchain fields:
```json
{
  "shipment_id": "SH001",
  "risk_level": 2,
  "blockchain_logged": true,
  "tx_id": "YBZT4GCM3XPELS52...",
  "supplier_trust": 85.5,
  "carrier_trust": 45.2,
  "distributor_trust": 92.1
}
```

### Test 7: Role-Specific Endpoints
```bash
# Supplier shipments
curl http://localhost:8000/supplier/SUP001/shipments

# Carrier shipments
curl http://localhost:8000/carrier/CAR001/shipments

# Distributor shipments
curl http://localhost:8000/distributor/DIST001/shipments
```

All should include blockchain fields for HIGH risk shipments.

## Fault Tolerance Testing

### Test 8: Backend Without Blockchain
1. Remove `.env` file or set invalid mnemonic
2. Start backend
3. Check health endpoint

Expected:
```json
{
  "status": "healthy",
  "blockchain_enabled": false
}
```

Backend should continue working, but `blockchain_logged` will be `false` for all shipments.

### Test 9: Verify Non-Existent Shipment
```bash
curl http://localhost:8000/blockchain/verify/INVALID_ID
```

Expected: 404 error (shipment not found in system)

### Test 10: Verify LOW Risk Shipment
```bash
# Find a LOW risk shipment from /shipments
curl http://localhost:8000/blockchain/verify/SH_LOW_RISK
```

Expected:
```json
{
  "blockchain_verification": {
    "blockchain_verified": false,
    "reason": "Not found on blockchain"
  }
}
```

## Integration Testing with Frontend

### Test 11: CORS Headers
```bash
curl -H "Origin: http://localhost:5173" \
     -H "Access-Control-Request-Method: GET" \
     -H "Access-Control-Request-Headers: Content-Type" \
     -X OPTIONS \
     http://localhost:8000/shipments
```

Should return CORS headers allowing frontend access.

### Test 12: Full Workflow Simulation
1. Start backend: `python main.py`
2. Get all shipments: `curl http://localhost:8000/shipments`
3. Find HIGH risk shipment with `blockchain_logged: true`
4. Copy `tx_id` from response
5. Visit explorer: `https://testnet.algoexplorer.io/tx/{tx_id}`
6. Verify transaction exists on blockchain

## Performance Testing

### Test 13: Response Time
```bash
# Test read performance (should be <200ms)
time curl http://localhost:8000/blockchain/verify/SH001
```

### Test 14: Concurrent Requests
```bash
# Test multiple simultaneous requests
for i in {1..10}; do
  curl http://localhost:8000/shipments &
done
wait
```

## Expected Results Summary

| Test | Expected Result | Blockchain Required |
|------|----------------|-------------------|
| Health Check | Status: healthy | No |
| Get Shipments | List with blockchain fields | No |
| Blockchain Logs | HIGH risk events only | Yes |
| Verify Shipment | Blockchain verification data | Yes |
| Blockchain Stats | App info and balance | Yes |
| Shipment Detail | Full data with blockchain | No |
| Role Endpoints | Filtered shipments | No |
| Without Blockchain | System continues | No |
| CORS | Headers present | No |
| Performance | <200ms reads | Yes |

## Troubleshooting

### Issue: "ALGORAND_MNEMONIC not set"
**Solution**: Create `.env` file with mnemonic

### Issue: "RiskPassportApp.arc56.json not found"
**Solution**: Ensure you're running from backend directory and contracts/ exists

### Issue: "blockchain_enabled: false"
**Check**:
1. `.env` file exists
2. Mnemonic is correct (25 words)
3. Check backend logs for initialization error

### Issue: "blockchain_verified: false" for HIGH risk
**Check**:
1. App account has balance (0.5 ALGO minimum)
2. Network connectivity to TestNet
3. App ID is correct (756429726)

### Issue: Slow blockchain logging
**Normal**: Blockchain writes take 2-3 seconds (transaction confirmation)
**Optimization**: Reads are optimized (<200ms) using direct box access

## Success Criteria

✅ Backend starts successfully
✅ Blockchain connection established
✅ HIGH risk shipments logged to blockchain
✅ Transaction IDs returned in API responses
✅ Verification endpoints working
✅ Frontend can display blockchain badges
✅ System continues if blockchain fails (fault-tolerant)

## Next Steps

After all tests pass:
1. Test with frontend application
2. Verify blockchain badges display correctly
3. Test end-to-end user workflow
4. Prepare for demo/presentation
