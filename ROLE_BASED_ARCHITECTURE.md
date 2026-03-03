# 🎯 ROLE-BASED ARCHITECTURE (FINAL CORRECT VERSION)

## THE PROBLEM IDENTIFIED

**Current Issue:** All dashboards show the same data with just different labels. This is WRONG.

**What's Wrong:**
- Supplier sees ALL shipments (should only see OUTGOING)
- Distributor sees ALL shipments (should only see INCOMING)
- Carrier sees ALL shipments (should only see ASSIGNED)
- Same table structure for all roles
- No permission guards
- Blockchain shown for all risks (should be HIGH only)

**What's Correct:**
- Backend logic is correct
- Risk detection is correct
- Trust updates are correct
- Blockchain integration is correct

**What Needs Fixing:**
- Frontend role separation
- Backend filtering by role
- Permission guards
- Data access control

---

## ✅ CORRECT ROLE-BASED BUSINESS LOGIC

### 1️⃣ SUPPLIER ROLE (Shipment Initiator)

**Business Purpose:** Create and monitor outgoing shipments

**Permissions:**
- ✅ Create new shipments
- ✅ Select carrier
- ✅ View AI booking recommendations
- ✅ View OUTGOING shipments only (where supplier_id = current_user)
- ✅ View own trust score
- ✅ View carrier trust scores
- ✅ View blockchain verification (for own HIGH risk shipments)
- ❌ CANNOT see incoming shipments
- ❌ CANNOT see other suppliers' data
- ❌ CANNOT modify risk levels
- ❌ CANNOT accept/reject shipments

**Dashboard KPIs:**
```
┌─────────────────┬─────────────────┬─────────────────┬─────────────────┐
│ Active          │ High Risk       │ Avg Carrier     │ My Trust        │
│ Shipments       │ Alerts          │ Trust           │ Score           │
│ (Outgoing)      │ (My shipments)  │ (Partners)      │ (Supplier)      │
└─────────────────┴─────────────────┴─────────────────┴─────────────────┘
```

**Shipment Table:**
```
Filter: supplier_id = current_user_id

Columns:
- Shipment ID
- Destination
- Carrier (with trust badge)
- Risk Level (color coded)
- AI Recommendation
- Blockchain Status (only if HIGH)
- Action (View Details)
```

**Backend Endpoint:**
```
GET /supplier/{supplier_id}/shipments
- Returns ONLY shipments where supplier_id matches
- Includes carrier trust scores
- Includes blockchain status
```

---

### 2️⃣ DISTRIBUTOR ROLE (Shipment Receiver)

**Business Purpose:** Monitor and accept incoming shipments

**Permissions:**
- ✅ View INCOMING shipments only (where distributor_id = current_user)
- ✅ Accept/Reject shipment bookings
- ✅ View AI risk analysis
- ✅ View supplier trust scores
- ✅ View carrier trust scores
- ✅ View blockchain verification
- ✅ View own trust score
- ❌ CANNOT create shipments
- ❌ CANNOT choose carriers
- ❌ CANNOT see other distributors' data
- ❌ CANNOT modify trust scores

**Dashboard KPIs:**
```
┌─────────────────┬─────────────────┬─────────────────┬─────────────────┐
│ Incoming        │ High Risk       │ Avg Supplier    │ On-Time         │
│ Shipments       │ Incoming        │ Trust           │ Rate            │
│ (To me)         │ (Critical)      │ (Partners)      │ (Performance)   │
└─────────────────┴─────────────────┴─────────────────┴─────────────────┘
```

**Shipment Table:**
```
Filter: distributor_id = current_user_id

Columns:
- Shipment ID
- Origin
- Supplier (with trust badge)
- Carrier (with trust badge)
- Risk Level (color coded)
- ETA
- Blockchain Status (only if HIGH)
- Action (Accept/Reject/View)
```

**Backend Endpoint:**
```
GET /distributor/{distributor_id}/shipments
- Returns ONLY shipments where distributor_id matches
- Includes supplier and carrier trust scores
- Includes blockchain status
```

---

### 3️⃣ CARRIER ROLE (Transport Actor)

**Business Purpose:** Execute transport and report status

**Permissions:**
- ✅ View ASSIGNED shipments only (where carrier_id = current_user)
- ✅ Update shipment status (In Transit, Delivered)
- ✅ Report incidents (Breakdown, Delay, Deviation)
- ✅ View own trust score and trend
- ✅ View performance metrics
- ❌ CANNOT create shipments
- ❌ CANNOT see other carriers' data
- ❌ CANNOT see supplier/distributor details
- ❌ CANNOT modify risk levels

**Dashboard KPIs:**
```
┌─────────────────┬─────────────────┬─────────────────┬─────────────────┐
│ Assigned        │ On-Time         │ High Risk       │ My Trust        │
│ Shipments       │ Delivery %      │ Events          │ Score           │
│ (My jobs)       │ (Performance)   │ (Incidents)     │ (Carrier)       │
└─────────────────┴─────────────────┴─────────────────┴─────────────────┘
```

**Shipment Table:**
```
Filter: carrier_id = current_user_id

Columns:
- Shipment ID
- Route (Origin → Destination)
- Status (In Transit/Delayed/At Risk)
- Risk Level (color coded)
- Progress (%)
- Action (Update Status/Report Incident)
```

**Backend Endpoint:**
```
GET /carrier/{carrier_id}/shipments
- Returns ONLY shipments where carrier_id matches
- Includes progress and status
- NO blockchain column (carriers don't need to see this)
```

---

### 4️⃣ ADMIN ROLE (System Oversight)

**Business Purpose:** Monitor entire system health

**Permissions:**
- ✅ View ALL shipments
- ✅ View ALL actors
- ✅ View system statistics
- ✅ View trust leaderboard
- ✅ View blockchain logs
- ✅ Monitor suspended actors
- ❌ CANNOT create shipments
- ❌ CANNOT modify data
- ❌ CANNOT change trust scores

**Dashboard KPIs:**
```
┌─────────────────┬─────────────────┬─────────────────┬─────────────────┐
│ Total           │ High Risk       │ Blockchain      │ Avg Trust       │
│ Shipments       │ Count           │ Logs            │ Score           │
│ (System-wide)   │ (Critical)      │ (Audit trail)   │ (All actors)    │
└─────────────────┴─────────────────┴─────────────────┴─────────────────┘
```

---

## 🔄 CORRECT SHIPMENT LIFECYCLE

### STEP 1: BOOKING (Supplier Action)

```
Supplier Dashboard → Create Shipment Form

Form Fields:
- Distributor (select)
- Carrier (select with trust score shown)
- Origin
- Destination
- Planned Duration
- Billing Amount

On Submit:
1. Backend runs AI pre-check
2. Delay Agent evaluates carrier
3. If carrier trust < 70 → Show warning
4. If projected HIGH risk → Show alert
5. Supplier confirms or changes carrier
6. Shipment created with status = "BOOKED"
```

**Backend Flow:**
```python
POST /shipments/create
1. Validate supplier_id
2. Run AI booking analysis
3. Check carrier trust
4. Return recommendation
5. If confirmed:
   - Create shipment
   - Status = "BOOKED"
   - risk_level = 0 (initial)
   - NO blockchain yet
```

---

### STEP 2: MONITORING (Automatic)

```
When shipment starts (status → IN_TRANSIT):

Monitoring Engine runs:
1. Calculate elapsed_time
2. Calculate expected_progress
3. Simulate actual_progress
4. Calculate delay_hours

Risk Engine runs:
1. Check rules (breakdown, delays, etc.)
2. Run ML anomaly detection
3. Determine final risk_level

Trust Engine runs:
1. Update actor trust scores
2. LOW: +0.5
3. MEDIUM: -2.0
4. HIGH: -8.0

IF risk_level == 2 (HIGH):
   Blockchain Service runs:
   1. Generate shipment hash
   2. Log to Algorand
   3. Store tx_id
   4. Set blockchain_logged = true
```

---

### STEP 3: DELIVERY (Carrier Action)

```
Carrier Dashboard → Update Status → "DELIVERED"

Backend:
1. Mark shipment as DELIVERED
2. Stop monitoring
3. Final trust update
4. Lock risk level
5. Generate final report
```

---

## 🛡️ PERMISSION GUARDS (CRITICAL)

### Backend Guards:

```python
# Supplier endpoints
@app.get("/supplier/{supplier_id}/shipments")
async def get_supplier_shipments(supplier_id: str, current_user: User):
    # Guard: Only supplier can see own shipments
    if current_user.id != supplier_id:
        raise HTTPException(403, "Access denied")
    
    # Filter: Only outgoing shipments
    shipments = [s for s in all_shipments if s.supplier_id == supplier_id]
    return shipments

# Distributor endpoints
@app.get("/distributor/{distributor_id}/shipments")
async def get_distributor_shipments(distributor_id: str, current_user: User):
    # Guard: Only distributor can see own shipments
    if current_user.id != distributor_id:
        raise HTTPException(403, "Access denied")
    
    # Filter: Only incoming shipments
    shipments = [s for s in all_shipments if s.distributor_id == distributor_id]
    return shipments

# Carrier endpoints
@app.get("/carrier/{carrier_id}/shipments")
async def get_carrier_shipments(carrier_id: str, current_user: User):
    # Guard: Only carrier can see own shipments
    if current_user.id != carrier_id:
        raise HTTPException(403, "Access denied")
    
    # Filter: Only assigned shipments
    shipments = [s for s in all_shipments if s.carrier_id == carrier_id]
    return shipments
```

### Frontend Guards:

```javascript
// In each dashboard component
useEffect(() => {
  const userRole = localStorage.getItem('userRole');
  const userId = localStorage.getItem('userId');
  
  if (userRole !== 'SUPPLIER') {
    navigate('/login');
    return;
  }
  
  // Load only supplier's data
  loadSupplierData(userId);
}, []);
```

---

## 📊 CORRECT FRONTEND STRUCTURE

```
src/
├── pages/
│   ├── public/
│   │   ├── LandingPage.jsx
│   │   └── LoginPage.jsx (with role selection)
│   │
│   ├── supplier/
│   │   ├── SupplierDashboard.jsx (OUTGOING shipments only)
│   │   ├── CreateShipment.jsx
│   │   ├── ShipmentsList.jsx (filtered)
│   │   └── TrustOverview.jsx (carriers)
│   │
│   ├── distributor/
│   │   ├── DistributorDashboard.jsx (INCOMING shipments only)
│   │   ├── IncomingShipments.jsx (filtered)
│   │   ├── AcceptReject.jsx
│   │   └── TrustOverview.jsx (suppliers + carriers)
│   │
│   ├── carrier/
│   │   ├── CarrierDashboard.jsx (ASSIGNED shipments only)
│   │   ├── AssignedShipments.jsx (filtered)
│   │   ├── UpdateStatus.jsx
│   │   ├── ReportIncident.jsx
│   │   └── TrustTrend.jsx (own performance)
│   │
│   ├── admin/
│   │   ├── AdminDashboard.jsx (ALL data)
│   │   ├── SystemStats.jsx
│   │   ├── TrustLeaderboard.jsx
│   │   └── BlockchainLogs.jsx
│   │
│   └── shared/
│       ├── ShipmentDetailPage.jsx (role-aware)
│       └── BlockchainPage.jsx (role-filtered)
│
├── components/
│   ├── common/
│   │   ├── KPICard.jsx
│   │   ├── RiskBadge.jsx
│   │   ├── TrustScoreBar.jsx
│   │   └── BlockchainBadge.jsx (only shows if HIGH)
│   │
│   └── role-specific/
│       ├── SupplierShipmentTable.jsx
│       ├── DistributorShipmentTable.jsx
│       └── CarrierShipmentTable.jsx
│
└── services/
    ├── api.js (role-aware endpoints)
    └── auth.js (role management)
```

---

## 🔧 IMPLEMENTATION FIXES NEEDED

### Fix 1: Backend Filtering ✅

**Current:** All endpoints return all shipments  
**Fix:** Add role-based filtering

```python
# Already implemented in main.py:
GET /supplier/{id}/shipments  ✅
GET /carrier/{id}/shipments   ✅
GET /distributor/{id}/shipments ✅
```

### Fix 2: Frontend Role Separation ❌

**Current:** Same dashboard for all roles  
**Fix:** Create separate dashboard components

```javascript
// SupplierDashboard.jsx
const SupplierDashboard = () => {
  const supplierId = useAuth().userId;
  const [shipments, setShipments] = useState([]);
  
  useEffect(() => {
    // Load ONLY supplier's outgoing shipments
    api.getSupplierShipments(supplierId).then(setShipments);
  }, [supplierId]);
  
  return (
    <div>
      <h1>Supplier Dashboard</h1>
      <KPIs>
        <KPICard title="Active Shipments" value={shipments.length} />
        <KPICard title="High Risk" value={highRiskCount} />
        <KPICard title="Avg Carrier Trust" value={avgCarrierTrust} />
      </KPIs>
      <SupplierShipmentTable shipments={shipments} />
    </div>
  );
};
```

### Fix 3: Blockchain Column Visibility ❌

**Current:** Blockchain column shown for all risks  
**Fix:** Only show for HIGH risk

```javascript
// In ShipmentTable component
{shipment.risk_level === 2 && (
  <td>
    {shipment.blockchain_logged ? (
      <BlockchainBadge txId={shipment.tx_id} />
    ) : (
      <span>Logging...</span>
    )}
  </td>
)}
```

### Fix 4: Permission Guards ❌

**Current:** No permission checks  
**Fix:** Add guards everywhere

```javascript
// In App.jsx
<Route 
  path="/dashboard/supplier" 
  element={
    <ProtectedRoute role="SUPPLIER">
      <SupplierDashboard />
    </ProtectedRoute>
  } 
/>
```

---

## ✅ FINAL CHECKLIST

### Backend:
- [x] Role-based endpoints exist
- [x] Filtering by actor_id works
- [x] Blockchain only for HIGH risk
- [ ] Add permission guards (optional for demo)

### Frontend:
- [ ] Separate dashboard components per role
- [ ] Role-based data loading
- [ ] Blockchain column only for HIGH risk
- [ ] Permission guards on routes
- [ ] Different table structures per role

### Business Logic:
- [x] Risk detection correct
- [x] Trust updates correct
- [x] Blockchain integration correct
- [ ] Role separation implemented

---

## 🎯 PRIORITY FIXES

**HIGH PRIORITY:**
1. Create separate SupplierShipmentTable component
2. Create separate DistributorShipmentTable component
3. Create separate CarrierShipmentTable component
4. Update each dashboard to use role-specific API endpoints
5. Hide blockchain column for non-HIGH risk

**MEDIUM PRIORITY:**
6. Add permission guards
7. Improve role-based routing
8. Add role selection in login

**LOW PRIORITY:**
9. Add incident reporting for carriers
10. Add accept/reject for distributors

---

**This is the correct architecture. Now let's implement it!**
