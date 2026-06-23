# Architecture Documentation

Deep dive into the Multi-Agent Loan Approval System architecture.

## System Architecture

### High-Level Components

```
┌─────────────────────────────────────────────────────────────┐
│                    User Interface Layer                       │
│  ┌──────────────────────────────────────────────────────┐   │
│  │         Streamlit Web Application                    │   │
│  │  - Submit Applications                              │   │
│  │  - View Decisions & Audit Trails                   │   │
│  │  - Query Application History                       │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
                            │ HTTP
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                    API Layer (FastAPI)                       │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  POST /applications        - Submit application     │   │
│  │  GET /applications/{id}    - Get decision           │   │
│  │  GET /applications         - List all               │   │
│  │  GET /applications/{id}/audit - Get audit trail    │   │
│  │  GET /health               - Health check           │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│              Orchestration Layer (LangGraph)                 │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  Workflow Graph                                      │   │
│  │  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐  │   │
│  │  │   Profile   │→ │  Financial  │→ │  Decision   │→ │   │
│  │  │   Agent     │  │    Agent    │  │   Agent     │  │   │
│  │  └─────────────┘  └─────────────┘  └─────────────┘  │   │
│  │                                          │             │   │
│  │                                          ↓             │   │
│  │                                  ┌─────────────┐      │   │
│  │                                  │ Compliance  │      │   │
│  │                                  │   Agent     │      │   │
│  │                                  └─────────────┘      │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│             AI Agent Layer (Claude Haiku 4.5)                │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  4 Specialized Agents                               │   │
│  │  - Applicant Profile Analysis                       │   │
│  │  - Financial Risk Evaluation                        │   │
│  │  - Lending Decision Making                          │   │
│  │  - Compliance Assessment                            │   │
│  │  All using claude-haiku-4-5-20251001                │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
                            │
                            ↓
┌─────────────────────────────────────────────────────────────┐
│                   Persistence Layer                          │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  SQLite Database                                     │   │
│  │  ┌─────────────────┐      ┌──────────────────┐      │   │
│  │  │ LoanApplication │      │   AuditLog       │      │   │
│  │  │  - Applicant    │      │   - Agent Name   │      │   │
│  │  │  - Financial    │      │   - Analysis     │      │   │
│  │  │  - Decision     │      │   - Scores       │      │   │
│  │  │  - Metadata     │      │   - Timestamp    │      │   │
│  │  └─────────────────┘      └──────────────────┘      │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

## Data Flow

### Submission to Decision

1. **User Submission**
   - User fills form in Streamlit UI
   - Form validates locally
   - POST request to `/applications` endpoint

2. **API Processing**
   - FastAPI receives request
   - Creates `LoanApplication` record in database
   - Extracts applicant and financial data
   - Invokes orchestration layer

3. **Agent Orchestration**
   - LangGraph initializes workflow state
   - Sequential execution: Profile → Risk → Decision → Compliance

4. **Profile Analysis**
   - Agent 1 receives applicant data
   - Generates profile score and reasoning
   - Audit log created
   - Result passed to next agent

5. **Financial Risk Analysis**
   - Agent 2 receives financial data
   - Evaluates credit and risk factors
   - Generates risk score and analysis
   - Audit log created
   - Result passed to decision agent

6. **Lending Decision**
   - Agent 3 synthesizes both analyses
   - Applies decision logic
   - Generates: APPROVED/REJECTED/REVIEW_NEEDED
   - Creates decision reasoning
   - Audit log created

7. **Compliance Assessment**
   - Agent 4 validates compliance
   - Checks regulatory requirements
   - Creates compliance audit entry
   - Updates application with final decision

8. **Response to User**
   - Application record updated with decision
   - All audit logs retrieved
   - Response returned to API
   - Streamlit displays results

## Agent Design

### Agent Response Structure

Each agent returns standardized JSON:

```json
{
  "decision": "POSITIVE|NEUTRAL|NEGATIVE|LOW_RISK|MEDIUM_RISK|HIGH_RISK|APPROVED|REJECTED|REVIEW_NEEDED|COMPLIANT|CONDITIONAL|NON_COMPLIANT",
  "reasoning": "Detailed analysis explaining the decision",
  "score": 0.0,
  "confidence": 0.0
}
```

### 1. Applicant Profile Agent

**Input Data:**
```python
{
    "name": str,
    "age": int,
    "employment_status": str,
    "years_employed": float,
    "income": float
}
```

**Analysis Process:**
1. Evaluate age appropriateness (18-65 standard)
2. Assess employment stability (years employed)
3. Analyze income reasonableness for age/status
4. Generate stability score

**Output:**
- decision: "POSITIVE" (good profile) / "NEUTRAL" / "NEGATIVE" (poor profile)
- score: 0-100 (100 = excellent profile)
- confidence: How confident in assessment

**Scoring Logic:**
- 15+ years employed: 20-25 points
- 10-15 years employed: 15-20 points
- 5-10 years employed: 10-15 points
- 2-5 years employed: 5-10 points
- <2 years employed: 0-5 points
- Income 3-5x cost of living: +15 points
- Age 25-55: +10 points bonus

### 2. Financial Risk Agent

**Input Data:**
```python
{
    "credit_score": int,
    "debt_to_income": float,
    "existing_debts": float,
    "savings": float,
    "loan_amount": float
}
```

**Analysis Process:**
1. Evaluate credit score quality (300-850 scale)
2. Calculate debt-to-income ratio
3. Analyze savings-to-debt ratio
4. Detect financial anomalies
5. Generate risk score

**Output:**
- decision: "LOW_RISK" / "MEDIUM_RISK" / "HIGH_RISK"
- score: 0-100 (100 = excellent financial health)
- confidence: Assessment confidence

**Credit Score Interpretation:**
- 750-850: Excellent (80-100 points)
- 700-749: Good (60-80 points)
- 650-699: Fair (40-60 points)
- 550-649: Poor (20-40 points)
- <550: Very Poor (0-20 points)

**DTI Interpretation:**
- <30%: Excellent
- 30-43%: Acceptable
- 43-50%: High Risk
- >50%: Very High Risk

### 3. Loan Decision Agent

**Input Data:**
```python
{
    "applicant_analysis": AgentResponse,
    "financial_analysis": AgentResponse,
    "loan_amount": float,
    "applicant_income": float
}
```

**Decision Logic:**

```python
def make_decision(profile_score, financial_score, dti, loan_to_income):
    if profile_score > 70 and financial_score > 75 and dti < 50% and loan_to_income < 45%:
        return "APPROVED"
    elif profile_score < 50 or financial_score < 50 or dti > 60%:
        return "REJECTED"
    else:
        return "REVIEW_NEEDED"
```

**Output:**
- decision: "APPROVED" / "REJECTED" / "REVIEW_NEEDED"
- score: 0-100 overall risk
- reasoning: Comprehensive explanation
- confidence: Decision confidence

### 4. Compliance Agent

**Input Data:**
```python
{
    "applicant_data": dict,
    "decision": str,
    "final_score": float
}
```

**Compliance Checks:**
1. Age appropriateness (18-65 standard)
2. Income verification readiness
3. Documentation requirements
4. Regulatory compliance
5. Fair lending practices

**Output:**
- decision: "COMPLIANT" / "CONDITIONAL" / "NON_COMPLIANT"
- reasoning: Compliance notes
- score: Compliance assessment score
- confidence: Assessment confidence

## Workflow Orchestration

### LangGraph State Machine

```
States:
├── ENTRY: application_id, applicant_data, financial_data
├── PROFILE: profile_analysis → AgentResponse
├── RISK: risk_analysis → AgentResponse
├── DECISION: final_decision → AgentResponse
├── COMPLIANCE: compliance_assessment → AgentResponse
└── EXIT: Complete results

Transitions:
ENTRY → PROFILE → RISK → DECISION → COMPLIANCE → EXIT
```

### Error Handling

Each agent has try-catch:
```python
try:
    result = agent_function(data)
    # Log to audit trail
    audit_log = AuditLog(...)
    db.add(audit_log)
    db.commit()
except Exception as e:
    state["error"] = f"Agent failed: {str(e)}"
    # Continue to next agent or default to REVIEW_NEEDED
```

## Database Schema

### LoanApplication Table

```sql
CREATE TABLE loan_applications (
    id INTEGER PRIMARY KEY,
    
    -- Applicant Information
    name VARCHAR NOT NULL,
    age INTEGER,
    employment_status VARCHAR,
    years_employed FLOAT,
    income FLOAT,
    
    -- Financial Information
    credit_score INTEGER,
    debt_to_income FLOAT,
    existing_debts FLOAT,
    savings FLOAT,
    
    -- Decision Information
    decision VARCHAR DEFAULT 'REVIEW_NEEDED',
    risk_score FLOAT,
    confidence FLOAT,
    decision_reasoning TEXT,
    
    -- Metadata
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
```

### AuditLog Table

```sql
CREATE TABLE audit_logs (
    id INTEGER PRIMARY KEY,
    application_id INTEGER FOREIGN KEY,
    
    -- Agent Information
    agent_name VARCHAR,
    analysis TEXT,
    score FLOAT,
    confidence FLOAT,
    
    -- Metadata
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
```

## API Design

### REST Endpoints

| Method | Endpoint | Purpose |
|--------|----------|---------|
| POST | `/applications` | Submit new application |
| GET | `/applications/{id}` | Get application with decision |
| GET | `/applications` | List all applications |
| GET | `/applications/{id}/audit` | Get audit trail |
| GET | `/health` | Health check |

### Response Format

```json
{
  "id": 1,
  "name": "John Doe",
  "decision": "APPROVED",
  "risk_score": 82.5,
  "confidence": 87.0,
  "decision_reasoning": "...",
  "audit_logs": [
    {
      "id": 1,
      "agent_name": "Applicant Profile Agent",
      "analysis": "...",
      "score": 85.0,
      "confidence": 90.0,
      "created_at": "2024-06-23T10:30:45"
    }
  ]
}
```

## Performance Optimization

### Agent Configuration

```python
MODEL_NAME = "claude-haiku-4-5-20251001"  # Fast, cost-effective
MAX_TOKENS = 1000                         # Sufficient for analysis
TEMPERATURE = 0.7                         # Balanced consistency/variety
```

### Typical Performance

- Profile Agent: ~0.8-1.0s
- Financial Agent: ~0.8-1.0s
- Decision Agent: ~1.0-1.2s
- Compliance Agent: ~0.8-1.0s
- **Total end-to-end**: ~3.5-5.0s

### Optimization Strategies

1. **Model Choice**: Haiku 4.5 for speed
2. **Sequential Execution**: Agents run in order
3. **Database**: SQLite adequate for medium volume
4. **Caching**: Prompt templates cached in memory
5. **Concurrency**: FastAPI handles concurrent requests

### Future Enhancements

1. **Parallel Execution**: Profile & Financial agents run simultaneously
2. **Connection Pooling**: SQLAlchemy connection pools
3. **Response Caching**: Similar applications cached
4. **Batch Processing**: Process multiple applications
5. **Load Balancing**: Multiple backend instances

## Security Considerations

### API Security

- [ ] Add API key authentication
- [ ] Implement rate limiting
- [ ] Add CORS configuration
- [ ] Validate all inputs
- [ ] Sanitize database queries (SQLAlchemy ORM used)

### Data Security

- [ ] Encrypt sensitive data at rest
- [ ] Use HTTPS in production
- [ ] Implement access controls
- [ ] Audit sensitive operations
- [ ] Comply with data regulations (GDPR, CCPA)

### Model Security

- [ ] Validate model responses before processing
- [ ] Monitor for prompt injection
- [ ] Rate limit API key usage
- [ ] Implement request signing

## Scalability

### Horizontal Scaling

```
Load Balancer
    ├── Backend Instance 1 (FastAPI)
    ├── Backend Instance 2 (FastAPI)
    └── Backend Instance 3 (FastAPI)
         ↓
    Shared Database (PostgreSQL)
```

### Vertical Scaling

- Increase MAX_TOKENS for complex decisions
- Use stronger model if needed (e.g., Claude Sonnet)
- Optimize database indexes

### Production Recommendations

1. **Database**: PostgreSQL with replication
2. **Caching**: Redis for response caching
3. **Monitoring**: Prometheus + Grafana
4. **Logging**: ELK Stack or Cloud Logging
5. **Infrastructure**: Kubernetes for orchestration

## Testing Strategy

### Unit Tests

- Test individual agent prompt generation
- Test database model operations
- Test FastAPI endpoints

### Integration Tests

- End-to-end workflow from submission to decision
- Database persistence verification
- API response validation

### Performance Tests

- Load testing with concurrent requests
- Agent response time measurement
- Database query performance

## Deployment

### Docker Deployment

```dockerfile
FROM python:3.10
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["python", "-m", "app.main"]
```

### Cloud Deployment

- **AWS**: EC2 + RDS, or Elastic Beanstalk
- **GCP**: Cloud Run + Firestore
- **Azure**: App Service + SQL Database

### Monitoring & Alerting

- Application health checks
- Agent response time tracking
- Database performance monitoring
- Error rate tracking
- API usage metrics

---

For deployment guidance, see README.md's "Production Deployment" section.
