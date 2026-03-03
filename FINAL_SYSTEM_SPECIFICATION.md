# 🏗 FINAL OFFICIAL SYSTEM SPECIFICATION

## SYSTEM PURPOSE

An AI-driven supply chain risk intelligence platform that:
- Monitors shipments in real-time
- Detects risks using Rules + ML
- Provides AI agent recommendations
- Tracks actor trust scores
- Logs ONLY HIGH risk events to blockchain as immutable audit proof

## CLEAN ARCHITECTURE

```
Frontend (React)
     ↓
FastAPI Backend
     ↓
Monitoring Engine (Progress Simulation)
     ↓
Risk Engine (Rules + ML Detection)
     ↓
Agentic AI Layer (Advisory Only)
     ↓
Trust Engine (Behavioral Scoring)
     ↓
Database (Primary Storage)
     ↓
IF risk_level == HIGH
     ↓
Blockchain Service (Algorand)
     ↓
Store tx_id in DB
     ↓
Return Response
```

## CRITICAL RULES

1. **Frontend NEVER calls blockchain directly**
2. **AI runs for all shipments**
3. **Blockchain runs ONLY for HIGH risk**
4. **Trust updates happen BEFORE blockchain call**
5. **Agentic AI does NOT change risk level** (advisory only)
6. **Database is operational truth, blockchain is audit layer**

## ROLE-BASED WORKFLOWS

### A. SUPPLIER WORKFLOW

#### Step 1: Create Shipment
**Supplier submits:**
- Distributor
- Carrier
- Origin
- Destination
- Planned duration
- Billing amount
- Payment due days

**Backend logic:**
- Save shipment in DB with:
  - `status = "BOOKED"`
  - `risk_level = 0`
  - `progress = 0`
- Return confirmation
- **No AI yet. No blockchain yet.**

#### Step 2: Shipment Monitoring Starts
**Monitoring runs periodically:**
- Calculate: `elapsed_time = now - start_time`
- Calculate: `expected_progress = elapsed_time / planned_duration`
- Calculate: `actual_progress = expected_progress - delay_factor`
- Calculate: `delay_hours = calculated_value`

**This is simulated — no GPS required.**

### B. CARRIER WORKFLOW
- View assigned shipments
- See risk alerts
- View trust score
- Cannot modify risk level

### C. DISTRIBUTOR WORKFLOW
- View incoming shipments
- See estimated arrival
- View agent recommendations
- Track blockchain verification

## RISK ENGINE (STRICT LOGIC)

### Every monitoring cycle:

#### A. Rule-Based Detection
```
IF:
  delay_hours > 48 → HIGH
  delay_hours 24–48 → MEDIUM
  payment overdue → HIGH
  route deviation threshold exceeded → MEDIUM
  breakdown event → HIGH

Assign:
  risk_level
  cause_code
```

#### B. ML Model
```
Isolation Forest returns:
  anomaly_score

If anomaly_score high → escalate risk by 1 level
```

#### C. Final Risk Decision
```
risk_level = max(rule_risk, ml_risk)
Store in DB
```

## AGENTIC AI LAYER (ADVISORY ONLY)

**Important: Agentic AI does NOT change risk level. It only generates recommendations.**

### Three Agents:

#### 1. Delay Agent
- Predicts final delay impact
- Suggests monitoring or escalation

#### 2. Escalation Agent
- If trust dropping repeatedly → suggest suspension

#### 3. Recovery Agent
- Suggest backup carrier
- Suggest rerouting
- Suggest financial penalty

**Agents return:**
- `recommendations[]`
- `confidence_score`
- `severity_label`

**Stored in DB.**

## TRUST ENGINE (CORRECT BUSINESS LOGIC)

### Whenever a new risk event is recorded:

**Trust update logic:**
```
LOW → +0.5
MEDIUM → -2
HIGH → -8
```

**Trust bounds enforced:**
```
trust = max(0, min(100, trust))
```

- Trust updated immediately in DB
- Trust is cumulative over time

## BLOCKCHAIN BUSINESS LOGIC (STRICT RULE)

### ONLY TRIGGER IF:
```
risk_level == HIGH AND event_not_already_logged
```

### Then:
1. Generate shipment hash
2. Call smart contract
3. Store:
   - risk_level
   - cause_code
   - event_count
4. Get tx_id
5. Save tx_id in DB
6. Set: `blockchain_logged = true`

### If blockchain fails:
- Log error
- Continue system
- **DO NOT break shipment processing**

**Blockchain is audit layer, not core logic.**

## DATABASE STRUCTURE (BUSINESS-CORRECT)

### Shipment Table:
```
shipment_id
supplier_id
distributor_id
carrier_id
origin
destination
planned_duration
status
progress
risk_level
cause_code
anomaly_score
blockchain_logged
blockchain_tx_id
created_at
```

### Actor Table:
```
actor_id
actor_type
trust_score
high_risk_count
total_shipments
```

### Risk Events Table:
```
event_id
shipment_id
risk_level
cause_code
timestamp
```

**Blockchain is NOT your history. Database stores history.**

## FRONTEND STRUCTURE (CLEAN)

### SUPPLIER DASHBOARD
**Show:**
- Total Shipments
- Active Shipments
- High Risk Alerts
- Average Carrier Trust

**Shipment table:**
```
| ID | Carrier | Risk | Delay | Trust | Blockchain |
```

**Blockchain column:**
- 🔗 Verified (if blockchain_logged true)
- — otherwise

### DISTRIBUTOR DASHBOARD
**Shows:**
- Incoming Shipments
- Risk Level
- Estimated Arrival
- Agent Recommendations
- Blockchain badge

### CARRIER DASHBOARD
**Shows:**
- Assigned Shipments
- My Trust Score
- Risk Alerts
- Performance Metrics

### SHIPMENT DETAIL PAGE (STRICT LAYOUT)
1. **Section 1:** Shipment Overview
2. **Section 2:** Risk Analysis
3. **Section 3:** Agent Recommendations
4. **Section 4:** Trust Scores
5. **Section 5:** Billing Info
6. **Section 6:** Blockchain Verification (only if HIGH)

**Do NOT mix logic between sections.**

### ADMIN DASHBOARD (REQUIRED)
**Why?** Enterprise systems require oversight.

**Admin shows:**
- Total shipments
- Total HIGH risk
- Total blockchain logs
- Trust leaderboard
- Suspended actors (trust < 40)

**Admin does NOT edit shipments. Admin only monitors.**

## COMPLETE SYSTEM EVENT FLOW (FINAL)

1. Supplier creates shipment
2. Monitoring starts
3. Risk engine runs
4. ML anomaly detection runs
5. Final risk assigned
6. Trust updated
7. Risk event saved in DB
8. **If HIGH → blockchain log**
9. tx_id stored
10. Response sent to frontend
11. Frontend updates UI

## WHAT YOU MUST NOT DO

❌ Do NOT log MEDIUM risks to blockchain
❌ Do NOT let agentic AI override risk level
❌ Do NOT store all shipment data on blockchain
❌ Do NOT let blockchain failure stop system
❌ Do NOT mix trust logic with AI recommendations

## FINAL BUSINESS POSITIONING

**Your system is:**
- **AI** = intelligence
- **Database** = operational truth
- **Trust engine** = behavioral scoring
- **Blockchain** = immutable audit layer
- **Frontend** = transparency dashboard

**That is clean architecture.**
