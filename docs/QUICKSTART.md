# Quick Start Guide

Get the Multi-Agent Loan Approval System up and running in minutes.

## 5-Minute Setup

### Step 1: Install Dependencies (2 min)

```bash
cd /home/ubuntu/Documents/Loan_Application

# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install packages
pip install -r requirements.txt
```

### Step 2: Configure Environment (1 min)

```bash
# Copy example configuration
cp .env.example .env

# Edit .env and add your Anthropic API key
# ANTHROPIC_API_KEY=sk_...your_key...
```

Get your API key from: https://console.anthropic.com/

### Step 3: Start Backend (1 min - Terminal 1)

```bash
python -m app.main
```

You should see:
```
Uvicorn running on http://0.0.0.0:8000
```

### Step 4: Start Frontend (1 min - Terminal 2)

```bash
streamlit run ui/streamlit_app.py --server.port=8501
```

Browser opens automatically to `http://localhost:8501`

## Test Submission

### Via Web UI (Easiest)

1. Open `http://localhost:8501`
2. Go to "Submit Application" tab
3. Fill in test data:
   - Name: `John Doe`
   - Age: `35`
   - Employment: `Employed Full-time`
   - Years Employed: `5`
   - Annual Income: `$75,000`
   - Credit Score: `720`
   - Existing Debts: `$15,000`
   - Savings: `$50,000`
   - Loan Amount: `$250,000`
4. Click "🚀 Submit Application"
5. View decision and reasoning

### Via API (cURL)

```bash
curl -X POST http://localhost:8000/applications \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Jane Smith",
    "age": 28,
    "employment_status": "Employed Full-time",
    "years_employed": 3.0,
    "income": 65000.0,
    "credit_score": 750,
    "debt_to_income": 0.30,
    "existing_debts": 8000.0,
    "savings": 35000.0,
    "loan_amount": 200000.0
  }' | python -m json.tool
```

Expected response:
```json
{
  "id": 1,
  "name": "Jane Smith",
  "decision": "APPROVED",
  "risk_score": 82.5,
  "confidence": 87.0,
  "decision_reasoning": "Strong profile with good credit history...",
  "audit_logs": [...]
}
```

## Test Scenarios

### Scenario 1: Likely Approval
```
Name: Alex Johnson
Age: 42
Employment: Employed Full-time
Years Employed: 12
Income: $120,000
Credit: 780
DTI: 25%
Debts: $20,000
Savings: $80,000
```
Expected: **APPROVED** ✅

### Scenario 2: Needs Review
```
Name: Taylor Brown
Age: 26
Employment: Employed Full-time
Years Employed: 1.5
Income: $55,000
Credit: 650
DTI: 45%
Debts: $15,000
Savings: $5,000
```
Expected: **REVIEW_NEEDED** ⚠️

### Scenario 3: Likely Rejection
```
Name: Jordan Davis
Age: 52
Employment: Unemployed
Years Employed: 0
Income: $0
Credit: 580
DTI: 100%
Debts: $50,000
Savings: $1,000
```
Expected: **REJECTED** ❌

## View Decisions

### List All Applications
- Go to "View Applications" tab
- See summary of all submissions
- View decision statistics

### View Application Details
- Go to "Application Details Lookup"
- Enter application ID (from submission)
- See full details and audit trail

### API Endpoints

```bash
# Get application by ID
curl http://localhost:8000/applications/1

# List all applications
curl http://localhost:8000/applications?limit=20

# Get audit trail
curl http://localhost:8000/applications/1/audit

# Health check
curl http://localhost:8000/health
```

## API Documentation

Interactive API docs available at:
- **Swagger UI**: `http://localhost:8000/docs`
- **ReDoc**: `http://localhost:8000/redoc`

Try API calls directly in the browser!

## Useful Commands

### Reset Database
```bash
rm loan_app.db
# Restart backend to recreate database
```

### Check Agent Logs
```bash
# Backend logs show agent reasoning (check terminal 1)
```

### Restart Services

```bash
# Terminal 1: Kill and restart backend
Ctrl+C
python -m app.main

# Terminal 2: Kill and restart frontend
Ctrl+C
streamlit run ui/streamlit_app.py --server.port=8501
```

## Performance

- First submission: ~5-7 seconds (model warmup)
- Subsequent submissions: ~3-5 seconds
- Agent analysis parallelization ready (future enhancement)

## Common Issues

**"Connection refused" error**
- Ensure backend running: Check Terminal 1
- Verify PORT settings in .env match

**"Invalid API key" error**
- Check ANTHROPIC_API_KEY in .env
- Verify key is valid at console.anthropic.com

**"Database locked" error**
- Restart backend: `Ctrl+C` then `python -m app.main`
- Check no other processes using database

**Slow responses**
- First request slower (model loading)
- Subsequent requests should be ~3-5 seconds
- Check your API rate limits

## Next Steps

1. ✅ Test multiple scenarios
2. 📊 View audit trails to understand decision logic
3. 🔍 Check API documentation at `/docs`
4. 📖 Read full documentation in `docs/README.md`
5. 🚀 Consider production deployment

## Get Help

- **API Issues**: Check `http://localhost:8000/docs`
- **UI Issues**: Check browser console (F12)
- **Agent Issues**: Check backend logs (Terminal 1)
- **Full Docs**: See `docs/README.md`

---

Ready to scale? See `docs/ARCHITECTURE.md` for production deployment guidance.
