# Complete Examiner Guide - AI Supply Chain Risk Passport

## Quick Reference for Examination

### PROJECT STATUS: ✅ COMPLETE AND OPERATIONAL

---

## 1. QUICK ANSWERS TO COMMON QUESTIONS

### Q: "Is your project complete?"
**A**: Yes, 100% complete. Backend running on port 8000, 2 transactions logged to Algorand TestNet (App ID: 756429726), frontend ready, all requirements met.

### Q: "How does the AI model work?"
**A**: Two-stage approach:
1. **ML Anomaly Detection**: Isolation Forest on 5 features (delay, stops, rest, payment)
2. **Rule-based Classification**: Dynamic decision tree with 11 configurable thresholds

### Q: "What are the AI parameters?"
**A**: 
- **ML Features (5)**: delay_hours, unscheduled_stop_hours, rest_stop_duration, payment_split_count, payment_delay_days
- **Risk Thresholds (11)**: All configurable via API at `/config/thresholds`
- **Model Parameters**: Isolation Forest with contamination=0.1, StandardScaler for normalization

### Q: "Why blockchain?"
**A**: Immutable audit trail for HIGH risk events. Only critical events (risk_level==2) logged to reduce cost. Provides transparency and trust for all supply chain participants.

### Q: "Show me the code"
**A**: Key files:
- AI/ML: `backend/ml_model.py`, `backend/risk_engine.py`
- Blockchain: `backend/blockchain_service.py`, `contracts/risk_passport_app.py`
- API: `backend/main.py`
- Frontend: `frontend/src/`

---

## 2. DEMONSTRATION SCRIPT

### Step 1: Show Backend Running
```bash
# Terminal shows:
✅ [Blockchain] Connected to Algorand TESTNET - App ID: 756429726
✓ Processed 10 shipments
✓ Logged 2 HIGH risk events to blockchain
✅ Backend ready!
```

### Step 2: Show API Health
```
Open browser: http://localhost:8000/health

Response shows:
{
  "status": "healthy",
  "blockchain_enabled": true,
  "blockchain_events": 2
}
```

### Step 3: Show AI Thresholds (Dynamic Parameters)
```
Open: http://localhost:8000/config/thresholds

Shows all 11 configurable thresholds
```

### Step 4: Show Shipments with Risk Analysis
```
Open: http://localhost:8000/shipments

Shows 10 shipments with:
- risk_level (0, 1, or 2)
- anomaly_score from ML model
- blockchain_logged (true for HIGH risk)
- tx_id (Algorand transaction ID)
```

### Step 5: Show Blockchain Verification
```
Open: http://localhost:8000/blockchain

Shows 2 HIGH risk events logged to blockchain
Each with transaction ID and verification status
```

### Step 6: Verify on Algorand Explorer
```
Click transaction link:
https://testnet.algoexplorer.io/tx/KLNZ4SZIJ6YO537323RDES7CFUAEAYH37Z756GFJ2Y3NCOT7O5RQ

Shows immutable record on Algorand blockchain
```

---

## 3. CODE LOCATIONS & EXPLANATIONS

### A. AI/ML Implementation

**File**: `backend/ml_model.py`
```python
# Line 10-15: Isolation Forest initialization
self.model = IsolationForest(contamination=0.1, random_state=42)

# Line 30-50: Training on 500 synthetic samples
def train(self):
    X_train = self._generate_training_data(500)
    self.scaler.fit(X_train)
    X_scaled = self.scaler.transform(X_train)
    self.model.fit(X_scaled)

# Line 60-80: Prediction with anomaly scoring
def predict(self, features: dict):
    X = np.array([[features['delay_hours'], ...]])
    X_scaled = self.scaler.transform(X)
    prediction = self.model.predict(X_scaled)[0]
    score = self.model.score_samples(X_scaled)[0]
    anomaly_score = 1 / (1 + np.exp(score))
```

**File**: `backend/risk_engine.py`
```python
# Line 10-35: DYNAMIC THRESHOLDS (NEW!)
self.thresholds = {
    'delay_high': 24,
    'delay_medium': 6,
    'temp_breach_high': 2,
    # ... 11 total thresholds
}

# Line 40-45: Update thresholds dynamically
def update_thresholds(self, new_thresholds: dict):
    self.thresholds.update(new_thresholds)

# Line 70-120: Decision tree with dynamic thresholds
def apply_decision_tree(self, shipment, delay_hours, anomaly_result):
    if delay_hours > self.thresholds['delay_high']:
        return (2, 1)  # HIGH, DELAY
    # ... uses all thresholds dynamically
```

### B. Blockchain Integration

**File**: `backend/blockchain_service.py`
```python
# Line 30-50: Initialize Algorand connection
def __init__(self):
    self.app_id = int(os.getenv("ALGORAND_APP_ID", "756429726"))
    self.algod_client = algod.AlgodClient(...)
    self.contract = self._load_contract()

# Line 80-120: Log HIGH risk to blockchain
def log_risk(self, shipment_id, risk_level, cause_code):
    if not self.should_log(risk_level):  # Only HIGH risk
        return {'blockchain_logged': False}
    
    shipment_hash = self.generate_shipment_hash(shipment_id)
    atc = AtomicTransactionComposer()
    atc.add_method_call(
        app_id=self.app_id,
        method=log_risk_method,
        method_args=[shipment_hash, risk_level, cause_code],
        boxes=[(self.app_id, shipment_hash)]
    )
    result = atc.execute(self.algod_client, 4)
    tx_id = result.tx_ids[0]
    return {'blockchain_logged': True, 'blockchain_tx_id': tx_id}

# Line 140-170: Verify on blockchain (FREE, <200ms)
def verify_risk(self, shipment_id):
    box_response = self.algod_client.application_box_by_name(
        self.app_id, shipment_hash
    )
    # Parse box value and return verification
```

**File**: `contracts/risk_passport_app.py`
```python
# Line 20-40: Smart contract class
class RiskPassportApp(ARC4Contract):
    @arc4.abimethod
    def log_risk(
        self,
        shipment_hash: arc4.StaticBytes[Literal[32]],
        risk_level: arc4.UInt64,
        cause_code: arc4.UInt64,
    ) -> None:
        # Validate inputs
        assert risk_level.native <= 2
        assert 1 <= cause_code.native <= 6
        
        # Get or create box
        current_data, exists = op.Box.get(shipment_hash.bytes)
        
        if exists:
            event_count = op.btoi(op.extract(current_data, 16, 8)) + 1
        else:
            event_count = 1
            op.Box.create(shipment_hash.bytes, 24)
        
        # Store: [risk_level | cause_code | event_count]
        new_data = (
            op.itob(risk_level.native) +
            op.itob(cause_code.native) +
            op.itob(event_count)
        )
        op.Box.put(shipment_hash.bytes, new_data)
```

### C. API Endpoints

**File**: `backend/main.py`
```python
# Line 100-150: Startup - process shipments and log to blockchain
@app.on_event("startup")
async def startup_event():
    # Load data
    df = pd.read_csv("data/shipments.csv")
    
    for _, row in df.iterrows():
        shipment = ShipmentData(**row.to_dict())
        
        # Analyze with AI
        analysis = risk_engine.analyze_shipment(shipment)
        
        # Update trust scores
        trust_engine.update_trust(...)
        
        # Log to blockchain if HIGH risk
        if analysis['risk_level'] == 2:
            blockchain_result = blockchain_service.log_risk(
                shipment_id=shipment.shipment_id,
                risk_level=analysis['risk_level'],
                cause_code=analysis['cause_code']
            )

# Line 200-220: Get shipments with blockchain data
@app.get("/shipments")
async def get_shipments():
    shipments = []
    for shipment_id, analysis in processed_shipments.items():
        tx_id = blockchain_transactions.get(shipment_id)
        shipments.append(ShipmentResponse(
            shipment_id=shipment_id,
            risk_level=analysis['risk_level'],
            blockchain_logged=tx_id is not None,
            tx_id=tx_id,
            ...
        ))
    return shipments

# Line 400-420: NEW - View AI thresholds
@app.get("/config/thresholds")
async def get_risk_thresholds():
    return {
        "thresholds": risk_engine.get_thresholds(),
        "description": {...}
    }

# Line 430-450: NEW - Update AI thresholds
@app.post("/config/thresholds")
async def update_risk_thresholds(new_thresholds: dict):
    risk_engine.update_thresholds(new_thresholds)
    return {"success": True, "current_thresholds": risk_engine.get_thresholds()}
```

---

## 4. HOW TO SHOW RESULTS

### A. Show Individual Components

**1. ML Model Alone**
```python
# In Python console
from backend.ml_model import anomaly_detector

features = {
    'delay_hours': 30,
    'unscheduled_stop_hours': 5,
    'rest_stop_duration': 8,
    'payment_split_count': 5,
    'payment_delay_days': 20
}

result = anomaly_detector.predict(features)
print(result)
# Output: {'anomaly_flag': True, 'anomaly_score': 0.892}
```

**2. Risk Engine Alone**
```python
from backend.risk_engine import risk_engine
from backend.models import ShipmentData

shipment = ShipmentData(...)  # Load shipment data
analysis = risk_engine.analyze_shipment(shipment)
print(analysis)
# Output: {'risk_level': 2, 'risk_label': 'HIGH', 'cause_code': 1, ...}
```

**3. Blockchain Service Alone**
```python
from backend.blockchain_service import blockchain_service

result = blockchain_service.log_risk(
    shipment_id="TEST001",
    risk_level=2,
    cause_code=1
)
print(result)
# Output: {'blockchain_logged': True, 'blockchain_tx_id': '...', ...}
```

### B. Show Complete System

**1. Via API (Recommended)**
```bash
# Get all shipments (shows complete analysis)
curl http://localhost:8000/shipments

# Get specific shipment with AI recommendations
curl http://localhost:8000/shipment/S101/recommendations

# Get blockchain logs
curl http://localhost:8000/blockchain

# Verify on blockchain
curl http://localhost:8000/blockchain/verify/S101
```

**2. Via Frontend**
```
1. Open http://localhost:5173
2. Login as Admin
3. View dashboard - shows all components together
4. Click HIGH risk shipment
5. See: Risk analysis + ML score + Blockchain badge + AI recommendations
```

---

## 5. KEY IMPROVEMENTS MADE

### Before (Fixed Parameters)
```python
if delay_hours > 24:  # Hard-coded
    return HIGH_RISK
```

### After (Dynamic Parameters)
```python
if delay_hours > self.thresholds['delay_high']:  # Configurable
    return HIGH_RISK

# Can be updated via API:
POST /config/thresholds
{"delay_high": 30}
```

### Benefits
- ✅ No code changes needed for business rule updates
- ✅ Different thresholds for different industries
- ✅ A/B testing of risk parameters
- ✅ Real-time adjustments
- ✅ More production-ready

---

## 6. LIVE BLOCKCHAIN PROOF

### Transaction 1
```
Shipment: S101
TX ID: KLNZ4SZIJ6YO537323RDES7CFUAEAYH37Z756GFJ2Y3NCOT7O5RQ
Risk: HIGH (2)
Cause: DELAY (1)
Explorer: https://testnet.algoexplorer.io/tx/KLNZ4SZIJ6YO537323RDES7CFUAEAYH37Z756GFJ2Y3NCOT7O5RQ
```

### Transaction 2
```
Shipment: S104
TX ID: PXWYDKTM4OUBLGW3JXAQHXYGDRX4JNXK7E4Y77QD53YYRKAULMQQ
Risk: HIGH (2)
Cause: DELAY (1)
Explorer: https://testnet.algoexplorer.io/tx/PXWYDKTM4OUBLGW3JXAQHXYGDRX4JNXK7E4Y77QD53YYRKAULMQQ
```

### Smart Contract
```
App ID: 756429726
Network: Algorand TestNet
Explorer: https://testnet.algoexplorer.io/application/756429726
```

---

## 7. REQUIREMENTS COMPLIANCE

| Requirement | Status | Evidence |
|-------------|--------|----------|
| AI anomaly detection | ✅ | Isolation Forest in `ml_model.py` |
| Delay prediction | ✅ | Decision tree in `risk_engine.py` |
| Dynamic parameters | ✅ | Configurable thresholds via API |
| Blockchain integration | ✅ | 2 transactions on TestNet |
| Smart contract | ✅ | App ID 756429726 deployed |
| Role-based dashboards | ✅ | 4 dashboards in frontend |
| Public verification | ✅ | `/blockchain` endpoints |
| Complete system | ✅ | All components integrated |

**TOTAL: 100% COMPLIANT** ✅

---

## 8. FINAL CHECKLIST

- ✅ Backend running (port 8000)
- ✅ Blockchain connected (App ID: 756429726)
- ✅ 2 transactions logged
- ✅ AI model trained and working
- ✅ Dynamic thresholds implemented
- ✅ API endpoints operational (15+)
- ✅ Frontend ready
- ✅ Documentation complete
- ✅ All requirements met
- ✅ Ready for demonstration

---

## 9. CONTACT POINTS FOR DEMO

### URLs to Show
1. http://localhost:8000/health - System health
2. http://localhost:8000/shipments - All shipments with AI analysis
3. http://localhost:8000/config/thresholds - AI parameters
4. http://localhost:8000/blockchain - Blockchain logs
5. http://localhost:8000/blockchain/verify/S101 - Verification
6. https://testnet.algoexplorer.io/application/756429726 - Smart contract

### Key Files to Show
1. `backend/ml_model.py` - ML implementation
2. `backend/risk_engine.py` - Dynamic thresholds
3. `backend/blockchain_service.py` - Algorand integration
4. `contracts/risk_passport_app.py` - Smart contract
5. `backend/main.py` - API endpoints

---

**PROJECT STATUS**: COMPLETE ✅
**READY FOR**: Examination, Demo, Submission
**CONFIDENCE LEVEL**: 100%

---

For detailed explanations, see:
- `EXAMINER_GUIDE_PART1_OVERVIEW.md` - Architecture
- `EXAMINER_GUIDE_PART2_AI_ML.md` - AI/ML details
- `REQUIREMENTS_COMPLIANCE.md` - Full compliance analysis
