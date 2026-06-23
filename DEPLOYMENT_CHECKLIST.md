# Deployment Checklist

Complete checklist for deploying the Multi-Agent Loan Approval System to production.

## Pre-Deployment

### ✅ Development Testing
- [ ] Run `python test_system.py` - all tests pass
- [ ] Submit test applications via Streamlit UI
- [ ] Test all API endpoints
- [ ] Verify database persistence
- [ ] Check audit trail completeness
- [ ] Monitor application performance
- [ ] Test error handling scenarios

### ✅ Code Quality
- [ ] Review all Python files
- [ ] Check for hardcoded values
- [ ] Verify input validation
- [ ] Check SQL injection prevention (using ORM)
- [ ] Review error messages for security
- [ ] Check logging for sensitive data

### ✅ Configuration
- [ ] [ ] Set `DEBUG=False` in production
- [ ] [ ] Use strong `ANTHROPIC_API_KEY`
- [ ] [ ] Configure proper `DATABASE_URL`
- [ ] [ ] Set appropriate `MAX_TOKENS`
- [ ] [ ] Verify all environment variables
- [ ] [ ] No secrets in code or git

### ✅ Documentation
- [ ] [ ] README.md complete and accurate
- [ ] [ ] QUICKSTART.md tested and working
- [ ] [ ] ARCHITECTURE.md reviewed
- [ ] [ ] API documentation generated
- [ ] [ ] Deployment guide written
- [ ] [ ] Support procedures documented

## Database Preparation

### SQLite (Development)
- [x] Database initializes automatically
- [x] Schema created on first run
- [ ] Backup strategy documented

### PostgreSQL (Production)
- [ ] Create PostgreSQL database
- [ ] Update `DATABASE_URL` in .env
- [ ] Run schema migration
- [ ] Test connection
- [ ] Setup backup automation
- [ ] Configure replication if needed

### Migration Steps
```bash
# 1. Create PostgreSQL database
createdb loan_approval_db

# 2. Update .env
DATABASE_URL=postgresql://user:password@host:5432/loan_approval_db

# 3. Run initialization
python -c "from app.models import init_db; init_db()"

# 4. Verify
psql -d loan_approval_db -c "SELECT * FROM loan_applications;"
```

## Infrastructure Setup

### Server Requirements
- [ ] Python 3.10+ installed
- [ ] 2GB+ RAM minimum
- [ ] 50GB+ storage
- [ ] SSH access configured
- [ ] SSL/TLS certificates ready
- [ ] Firewall configured (ports 8000, 8501)

### Network
- [ ] HTTPS/TLS enabled
- [ ] Firewall rules (only 8000, 8501 exposed)
- [ ] Rate limiting configured
- [ ] DDoS protection in place
- [ ] CDN configured (if needed)

### Monitoring
- [ ] Application monitoring setup (Prometheus)
- [ ] Error tracking (Sentry/Rollbar)
- [ ] Log aggregation (ELK/CloudWatch)
- [ ] Performance monitoring (DataDog)
- [ ] Uptime monitoring (Pingdom)
- [ ] Alerts configured

## Application Deployment

### Backend Deployment

#### Option 1: Traditional Server
```bash
# 1. Setup user and directory
sudo useradd -m -s /bin/bash loanapp
sudo mkdir -p /app/loan-approval
sudo chown loanapp:loanapp /app/loan-approval

# 2. Copy application
sudo cp -r . /app/loan-approval/
sudo chown -R loanapp:loanapp /app/loan-approval/

# 3. Setup virtual environment
cd /app/loan-approval
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt

# 4. Setup systemd service
sudo vi /etc/systemd/system/loan-api.service
```

#### systemd Service File
```ini
[Unit]
Description=Loan Approval API
After=network.target

[Service]
Type=notify
User=loanapp
WorkingDirectory=/app/loan-approval
Environment="PATH=/app/loan-approval/venv/bin"
Environment="PYTHONUNBUFFERED=1"
EnvironmentFile=/app/loan-approval/.env
ExecStart=/app/loan-approval/venv/bin/python -m app.main
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

#### Option 2: Docker
```bash
# Build image
docker build -t loan-approval:latest .

# Run container
docker run -d \
  --name loan-api \
  -p 8000:8000 \
  -e ANTHROPIC_API_KEY=sk_... \
  -v loan_app_db:/app \
  loan-approval:latest

# Docker compose
docker-compose up -d
```

#### Option 3: Kubernetes
```bash
# Create namespace
kubectl create namespace loan-approval

# Deploy backend
kubectl apply -f k8s/backend-deployment.yaml -n loan-approval

# Expose service
kubectl expose deployment loan-api-backend --type=LoadBalancer
```

### Frontend Deployment

#### Streamlit Cloud (Easiest)
1. Push code to GitHub
2. Connect to Streamlit Cloud
3. Deploy with one click
4. Update API URL to production

#### Traditional Server
```bash
# Create systemd service for Streamlit
[Service]
ExecStart=/app/loan-approval/venv/bin/streamlit run ui/streamlit_app.py --server.port=8501
```

#### Docker
```bash
# Add to docker-compose.yaml
services:
  streamlit:
    build: .
    ports:
      - "8501:8501"
    environment:
      - API_BASE_URL=http://api:8000
```

## Security Hardening

### Application Security
- [ ] Enable HTTPS/TLS
- [ ] Add CORS configuration
- [ ] Implement API authentication
- [ ] Add rate limiting
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention (using ORM)
- [ ] XSS protection
- [ ] CSRF protection
- [ ] Security headers set

### API Security
```python
# Add to FastAPI app
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter
from slowapi.util import get_remote_address

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["https://yourdomain.com"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Rate limiting
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
```

### Data Security
- [ ] Database encryption at rest
- [ ] Database encryption in transit
- [ ] Backup encryption
- [ ] Access controls implemented
- [ ] Audit logging enabled
- [ ] PII data protection
- [ ] GDPR compliance
- [ ] CCPA compliance

### Infrastructure Security
- [ ] SSH key-based auth only
- [ ] Firewall configured
- [ ] Intrusion detection active
- [ ] SSL/TLS updated
- [ ] Dependencies updated
- [ ] Security patches applied
- [ ] Secrets management (Vault)

## Backup & Recovery

### Backup Strategy
- [ ] Database backups daily
- [ ] Backups encrypted
- [ ] Off-site backup storage
- [ ] Backup restoration tested
- [ ] Backup retention: 30 days
- [ ] RTO: 1 hour
- [ ] RPO: 1 day

### Backup Commands
```bash
# PostgreSQL backup
pg_dump -h localhost -U user -d loan_approval_db | gzip > backup.sql.gz

# Restore
gunzip backup.sql.gz | psql -h localhost -U user -d loan_approval_db
```

## Performance Optimization

### Database
- [ ] Indexes on frequently queried columns
- [ ] Connection pooling configured
- [ ] Query optimization done
- [ ] Caching implemented (Redis)

### Application
- [ ] Response caching enabled
- [ ] Pagination implemented
- [ ] Load balancing configured
- [ ] CDN for static assets

### Monitoring Queries
```sql
-- Check slow queries
SELECT query, mean_exec_time FROM pg_stat_statements 
ORDER BY mean_exec_time DESC LIMIT 10;

-- Check table sizes
SELECT schemaname, tablename, pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) 
FROM pg_tables ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;
```

## Post-Deployment

### ✅ Verification
- [ ] API health check passes
- [ ] Streamlit UI loads
- [ ] Test application submission
- [ ] Verify decision received
- [ ] Check audit trail logged
- [ ] Monitor error logs
- [ ] Performance metrics acceptable

### ✅ Monitoring
- [ ] Setup log aggregation
- [ ] Setup metrics collection
- [ ] Configure alerts
- [ ] Document alert procedures
- [ ] Setup uptime monitoring
- [ ] Schedule regular reviews

### ✅ Documentation
- [ ] Update deployment docs
- [ ] Document URLs and access
- [ ] Document backup procedures
- [ ] Document recovery procedures
- [ ] Document support escalation
- [ ] Update runbooks

## Ongoing Maintenance

### Daily
- [ ] Monitor error logs
- [ ] Check application availability
- [ ] Monitor performance metrics

### Weekly
- [ ] Review security logs
- [ ] Check backup completion
- [ ] Review user feedback
- [ ] Check for updates

### Monthly
- [ ] Security patch updates
- [ ] Dependency updates
- [ ] Performance review
- [ ] Capacity planning
- [ ] Disaster recovery drill

### Quarterly
- [ ] Full security audit
- [ ] Load testing
- [ ] Documentation review
- [ ] Architecture review

## Rollback Procedure

If deployment fails:

```bash
# 1. Stop current application
sudo systemctl stop loan-api

# 2. Restore previous database
pg_restore -h localhost -U user -d loan_approval_db backup_previous.sql

# 3. Deploy previous version
git checkout v1.0.0
pip install -r requirements.txt
python -m app.main

# 4. Verify
curl http://localhost:8000/health
```

## Success Criteria

After deployment, verify:

✅ API endpoint responds (< 200ms)
✅ Streamlit UI loads (< 2s)
✅ Application submission works (< 5s)
✅ Decision received with audit trail
✅ Database persists data
✅ Error logs empty or minimal
✅ Monitoring alerts working
✅ Backups completing successfully
✅ No security warnings
✅ Documentation updated

## Support Contacts

| Role | Contact | Escalation |
|------|---------|-----------|
| Platform | ops@company.com | VP Operations |
| Security | security@company.com | CISO |
| Finance | finance@company.com | CFO |
| Emergency | on-call@company.com | 24/7 Hotline |

## Sign-Off

- [ ] Project Lead: _______________ Date: ______
- [ ] Security Lead: _______________ Date: ______
- [ ] Operations Lead: _______________ Date: ______
- [ ] Finance Lead: _______________ Date: ______

---

**Deployment Status**: Ready for Production Deployment
