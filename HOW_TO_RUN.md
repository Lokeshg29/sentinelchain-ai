# HOW TO RUN - Complete Guide

## ✅ BACKEND IS ALREADY RUNNING

Your backend is currently operational on **http://localhost:8000**

To verify:
```
Open browser: http://localhost:8000/health
```

You should see:
```json
{
  "status": "healthy",
  "blockchain_enabled": true,
  "blockchain_events": 2
}
```

---

## 🚀 TO START FRONTEND

### Option 1: Using Batch File (EASIEST)

1. Open File Explorer
2. Navigate to: `ai-supply-chain-risk-passport\frontend`
3. Double-click: `start-frontend.bat`
4. Wait for message: "Local: http://localhost:5173"
5. Open browser to: http://localhost:5173

### Option 2: Using Command Prompt

1. Open Command Prompt (cmd)
2. Run these commands:
```cmd
cd ai-supply-chain-risk-passport\frontend
npm run dev
```
3. Wait for: "Local: http://localhost:5173"
4. Open browser to: http://localhost:5173

### Option 3: Using PowerShell (if allowed)

1. Open PowerShell
2. Run these commands:
```powershell
cd ai-supply-chain-risk-passport\frontend
npm run dev
```
3. Wait for: "Local: http://localhost:5173"
4. Open browser to: http://localhost:5173

---

## 📊 WHAT TO SHOW EXAMINER

### 1. Backend Health (30 seconds)
```
URL: http://localhost:8000/health

Shows:
- System status
- Blockchain connection
- Number of events logged
```

### 2. AI Parameters (1 minute)
```
URL: http://localhost:8000/config/thresholds

Shows:
- All 11 configurable thresholds
- Parameter descriptions
- Dynamic nature of AI model
```

### 3. Shipments with AI Analysis (2 minutes)
```
URL: http://localhost:8000/shipments

Shows:
- 10 shipments processed
- Risk levels (0, 1, 2)
- ML anomaly scores
- Blockchain badges (for HIGH risk)
- Transaction IDs
```

### 4. Blockchain Verification (2 minutes)
```
URL: http://localhost:8000/blockchain

Shows:
- 2 HIGH risk events logged
- Transaction IDs
- Verification status

Then click transaction link to show:
- Immutable record on Algorand explorer
```

### 5. Frontend Dashboard (2 minutes)
```
URL: http://localhost:5173

Shows:
- Landing page
- Login (use any role)
- Dashboard with all components
- Blockchain badges on HIGH risk shipments
```

### 6. Code Walkthrough (3 minutes)
```
Show these files:
- backend/ml_model.py (ML implementation)
- backend/risk_engine.py (Dynamic thresholds)
- backend/blockchain_service.py (Algorand integration)
- contracts/risk_passport_app.py (Smart contract)
```

---

## 🔗 ALL IMPORTANT URLS

### Backend APIs
- Health: http://localhost:8000/health
- Shipments: http://localhost:8000/shipments
- AI Thresholds: http://localhost:8000/config/thresholds
- Blockchain Logs: http://localhost:8000/blockchain
- Verify Shipment: http://localhost:8000/blockchain/verify/S101
- API Documentation: http://localhost:8000/docs

### Frontend (After Starting)
- Home: http://localhost:5173
- Login: http://localhost:5173/login
- Admin Dashboard: http://localhost:5173/admin
- Shipments: http://localhost:5173/shipments
- Blockchain: http://localhost:5173/blockchain

### Blockchain Explorer
- Smart Contract: https://testnet.algoexplorer.io/application/756429726
- Transaction 1: https://testnet.algoexplorer.io/tx/KLNZ4SZIJ6YO537323RDES7CFUAEAYH37Z756GFJ2Y3NCOT7O5RQ
- Transaction 2: https://testnet.algoexplorer.io/tx/PXWYDKTM4OUBLGW3JXAQHXYGDRX4JNXK7E4Y77QD53YYRKAULMQQ

---

## 📁 KEY FILES TO SHOW

### Documentation
```
EXAMINER_GUIDE_COMPLETE.md       - Quick reference for all questions
PROJECT_FINAL_STATUS.md          - Examination preparation
REQUIREMENTS_COMPLIANCE.md       - 100% compliance proof
COMPLETE_PROJECT_SUMMARY.md      - Complete overview
```

### Code
```
backend/ml_model.py              - ML Isolation Forest
backend/risk_engine.py           - Dynamic AI thresholds
backend/blockchain_service.py    - Algorand integration
backend/main.py                  - API endpoints
contracts/risk_passport_app.py   - Smart contract
```

---

## ❓ QUICK ANSWERS

### "Is your project complete?"
**Answer**: "Yes, 100% complete. Backend is running on port 8000, we have 2 live transactions on Algorand TestNet (App ID: 756429726), frontend is ready, and all requirements are met."

**Show**: Terminal + http://localhost:8000/health

---

### "How does your AI work?"
**Answer**: "Hybrid approach: ML Isolation Forest for anomaly detection on 5 features, plus rule-based decision tree with 11 configurable thresholds. The key innovation is dynamic parameters adjustable via API."

**Show**: http://localhost:8000/config/thresholds + Code

---

### "What are the parameters?"
**Answer**: "5 ML input features (delay, stops, rest, payment splits, payment delays) and 11 configurable thresholds for risk classification. All viewable at /config/thresholds endpoint."

**Show**: API response with all parameters

---

### "Why blockchain?"
**Answer**: "Immutable audit trail for HIGH risk events. Only critical events (risk_level==2) logged to reduce cost. Provides transparency and trust. We have 2 live transactions verifiable on Algorand explorer."

**Show**: http://localhost:8000/blockchain + Explorer

---

## ✅ PRE-EXAMINATION CHECKLIST

Before exam, verify:
- [ ] Backend running (check terminal)
- [ ] http://localhost:8000/health works
- [ ] Frontend can start (test start-frontend.bat)
- [ ] All URLs accessible
- [ ] Blockchain explorer links work
- [ ] Documentation read
- [ ] Code locations known
- [ ] Demo script practiced

---

## 🎯 10-MINUTE DEMO SEQUENCE

1. **Introduction** (1 min)
   - Explain project purpose
   - Show architecture diagram

2. **Backend & AI** (2 min)
   - Health check
   - AI parameters
   - Explain dynamic nature

3. **Shipments** (2 min)
   - Show all shipments
   - Point out risk levels
   - Show blockchain badges

4. **Blockchain** (2 min)
   - Show logged events
   - Click explorer link
   - Verify immutability

5. **Code** (2 min)
   - ML model
   - Risk engine
   - Blockchain service

6. **Frontend** (1 min)
   - Dashboard
   - Blockchain badges
   - Complete integration

---

## 🚨 TROUBLESHOOTING

### Backend Not Responding
```
1. Check terminal for errors
2. Restart: python main.py (in backend folder)
3. Verify: http://localhost:8000/health
```

### Frontend Won't Start
```
1. Check Node.js installed: node --version
2. Check npm installed: npm --version
3. Try: npm install (in frontend folder)
4. Then: npm run dev
```

### Port Already in Use
```
Backend (8000):
- Find process: netstat -ano | findstr :8000
- Kill process: taskkill /PID <pid> /F

Frontend (5173):
- Find process: netstat -ano | findstr :5173
- Kill process: taskkill /PID <pid> /F
```

---

## 📞 SUPPORT

If you need help during examination:
1. Check: `EXAMINER_GUIDE_COMPLETE.md`
2. Check: `PROJECT_FINAL_STATUS.md`
3. Check: Terminal output for errors
4. Check: Browser console for frontend errors

---

## 🎉 YOU'RE READY!

Your project is:
- ✅ Complete
- ✅ Operational
- ✅ Documented
- ✅ Ready to demonstrate

**Good luck with your examination!** 🚀

---

**Quick Start**: Double-click `start-frontend.bat` in the frontend folder!
