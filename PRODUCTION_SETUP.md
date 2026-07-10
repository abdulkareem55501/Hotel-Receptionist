# Production Setup Guide

Production checklist and best practices for deploying the AI Hotel Receptionist.

---

## Pre-Deployment Checklist

### Code Quality
- [ ] All tests passing
- [ ] No TODO or FIXME comments left
- [ ] TypeScript/Python type hints complete
- [ ] No console.log/print statements in production code
- [ ] Error handling for all edge cases
- [ ] Logging configured for monitoring

### Security
- [ ] Secrets in environment variables only
- [ ] No hardcoded API keys
- [ ] `.env` file in `.gitignore`
- [ ] CORS configured for specific domains
- [ ] HTTPS enforced on production domain
- [ ] Rate limiting implemented
- [ ] Input validation on all endpoints
- [ ] SQL injection prevention (using ORM)
- [ ] XSS protection (React escaping)
- [ ] CSRF tokens for state-changing operations

### Configuration
- [ ] `.env.example` updated with all variables
- [ ] Database connection string verified
- [ ] API keys validated
- [ ] Logging configured for production
- [ ] Debug mode disabled (`DEBUG=false`)
- [ ] Environment set to `production`

### Database
- [ ] Database backed up before deployment
- [ ] Migrations tested on staging
- [ ] Connection pooling configured
- [ ] Query performance verified
- [ ] Indexes created for common queries
- [ ] Regular backup strategy in place

### Monitoring
- [ ] Uptime monitoring configured
- [ ] Error logging to centralized service
- [ ] Performance monitoring set up
- [ ] Alerts configured for critical errors
- [ ] Logging retention policy defined

### Deployment
- [ ] Dockerfile builds without errors
- [ ] Docker image scanned for vulnerabilities
- [ ] docker-compose.yml tested locally
- [ ] Health checks working
- [ ] Deployment rollback plan ready
- [ ] Documentation updated

---

## Production Environment Variables

```env
# Security
ENVIRONMENT=production
DEBUG=false
SECRET_KEY=use-strong-random-secret

# Server
HOST=0.0.0.0
PORT=8000
WORKERS=4

# LLM
GEMINI_API_KEY=<your-production-key>
LLM_MODEL=gemini-2.5-flash
LLM_TEMPERATURE=0.7
LLM_MAX_TOKENS=1000

# Database (PostgreSQL recommended)
DATABASE_URL=postgresql://user:password@prod-db.example.com:5432/hotel_receptionist

# CORS
ALLOWED_ORIGINS=https://example.com,https://www.example.com
CORS_ALLOW_CREDENTIALS=true

# Logging
LOG_LEVEL=WARNING

# Monitoring
SENTRY_DSN=<your-sentry-dsn>
```

---

## Database Migration: SQLite → PostgreSQL

For production deployments with expected traffic:

### 1. Set up PostgreSQL

```bash
# Local PostgreSQL
brew install postgresql
brew services start postgresql

# Or use managed service (AWS RDS, Railway, etc.)
```

### 2. Update requirements.txt

```bash
pip install psycopg2-binary  # PostgreSQL driver
```

### 3. Update DATABASE_URL

```env
# Before
DATABASE_URL=sqlite:///./hotel_receptionist.db

# After
DATABASE_URL=postgresql://user:password@localhost:5432/hotel_receptionist
```

### 4. Migrate data

```python
# backend/migrate_to_postgres.py
from sqlalchemy import create_engine
import sqlite3

# Backup SQLite database
import shutil
shutil.copy('hotel_receptionist.db', 'hotel_receptionist.db.backup')

# Create PostgreSQL connection
pg_engine = create_engine(os.environ['DATABASE_URL'])

# Use alembic for schema management
# python -m alembic upgrade head
```

### 5. Update docker-compose.yml

```yaml
services:
  postgres:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: hotel_receptionist
      POSTGRES_USER: hotel_user
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U hotel_user"]

  backend:
    # ... 
    environment:
      DATABASE_URL: postgresql://hotel_user:${DB_PASSWORD}@postgres:5432/hotel_receptionist
    depends_on:
      postgres:
        condition: service_healthy

volumes:
  postgres_data:
```

---

## Logging & Monitoring

### Centralized Logging (Recommended)

#### Datadog Integration

```python
# backend/logging_config.py
from pythonjsonlogger import jsonlogger
import logging
import os

# Send logs to Datadog
if os.environ.get('DATADOG_API_KEY'):
    # Configure Datadog agent
    pass
```

#### ELK Stack Integration

```yaml
# docker-compose.yml with Elasticsearch
elasticsearch:
  image: docker.elastic.co/elasticsearch/elasticsearch:8.0.0
  environment:
    - discovery.type=single-node
  volumes:
    - elastic_data:/usr/share/elasticsearch/data

logstash:
  image: docker.elastic.co/logstash/logstash:8.0.0
  volumes:
    - ./logstash.conf:/usr/share/logstash/pipeline/logstash.conf

kibana:
  image: docker.elastic.co/kibana/kibana:8.0.0
  ports:
    - "5601:5601"
```

### Health Checks

```python
# backend/app.py
@app.get("/health")
async def health_check():
    """Extended health check for production."""
    return {
        "status": "healthy",
        "version": "1.0.0",
        "database": check_database(),
        "gemini_api": check_gemini_api(),
        "timestamp": datetime.utcnow().isoformat(),
    }
```

### Error Tracking (Sentry)

```python
# backend/app.py
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

if os.environ.get('SENTRY_DSN'):
    sentry_sdk.init(
        dsn=os.environ['SENTRY_DSN'],
        integrations=[FastApiIntegration()],
        traces_sample_rate=0.1,
    )
```

---

## Performance Optimization

### Uvicorn Workers

```python
# For production
workers = max(1, cpu_count() - 1)
uvicorn.run(..., workers=workers)
```

### Database Connection Pooling

```python
# backend/database.py
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,
    max_overflow=40,
    pool_pre_ping=True,  # Verify connections before use
)
```

### Caching Strategy

```python
# backend/cache.py
from functools import lru_cache
import redis

# In-memory cache for FAQs
redis_client = redis.Redis(host='localhost', port=6379)

@lru_cache(maxsize=1000)
async def get_faq_embeddings():
    """Cache expensive embedding operations."""
    pass
```

### Query Optimization

```python
# Lazy loading and eager loading
# backend/models.py
class Booking(Base):
    __tablename__ = "bookings"
    
    # Relationships with joinedload
    room = relationship("Room", lazy="joined")
    guest = relationship("Guest", lazy="joined")
```

---

## Security Hardening

### HTTPS & SSL

```yaml
# docker-compose with Nginx reverse proxy
nginx:
  image: nginx:alpine
  ports:
    - "443:443"
  volumes:
    - ./nginx.conf:/etc/nginx/nginx.conf
    - /etc/letsencrypt:/etc/letsencrypt
  depends_on:
    - backend
```

### Rate Limiting

```python
# backend/app.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/chat")
@limiter.limit("100/minute")
async def send_message(request: Request, ...):
    pass
```

### Input Validation

```python
# Use Pydantic models for all inputs
class BookingRequest(BaseModel):
    guest_name: str = Field(..., min_length=1, max_length=100)
    check_in: date = Field(..., gt=date.today())
    nights: int = Field(..., ge=1, le=30)
    
    @field_validator('guest_name')
    def validate_name(cls, v):
        # No SQL, HTML, or script injection
        return v.strip()
```

### API Key Management

```python
# Use API key middleware
from fastapi.security import APIKeyHeader

api_key_header = APIKeyHeader(name="X-API-Key")

@app.get("/protected")
async def protected_endpoint(api_key: str = Depends(api_key_header)):
    if api_key != os.environ['API_KEY']:
        raise HTTPException(status_code=401)
```

---

## Disaster Recovery

### Database Backups

```bash
#!/bin/bash
# backup.sh - Daily database backup

BACKUP_DIR="/backups/hotel_receptionist"
DATE=$(date +%Y%m%d_%H%M%S)

# PostgreSQL
pg_dump -h localhost -U hotel_user hotel_receptionist > \
    $BACKUP_DIR/backup_$DATE.sql

# Compress
gzip $BACKUP_DIR/backup_$DATE.sql

# Upload to S3
aws s3 cp $BACKUP_DIR/backup_$DATE.sql.gz \
    s3://backups/hotel_receptionist/

# Keep only last 30 days
find $BACKUP_DIR -name "backup_*.sql.gz" -mtime +30 -delete
```

### Restore Procedure

```bash
# Restore from backup
psql hotel_receptionist < backup_2026_07_09_120000.sql

# Or from S3
aws s3 cp s3://backups/hotel_receptionist/backup_latest.sql.gz .
gunzip backup_latest.sql.gz
psql hotel_receptionist < backup_latest.sql
```

---

## Deployment Strategies

### Blue-Green Deployment

1. Deploy new version to "green" environment
2. Run smoke tests
3. Switch traffic from "blue" to "green"
4. Keep "blue" for quick rollback

### Canary Deployment

1. Deploy to 5% of traffic
2. Monitor error rates and performance
3. Gradually increase to 100%
4. Rollback if issues detected

---

## Scaling Considerations

### Horizontal Scaling

```yaml
# docker-compose with multiple replicas
version: '3.9'
services:
  backend:
    deploy:
      replicas: 3  # Run 3 instances
    ports:
      - "8000-8002:8000"
```

### Load Balancing

```nginx
# nginx.conf
upstream backend {
    server backend_1:8000;
    server backend_2:8000;
    server backend_3:8000;
}

server {
    listen 80;
    location / {
        proxy_pass http://backend;
    }
}
```

### Auto-Scaling (Kubernetes)

```yaml
# k8s-deployment.yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: hotel-receptionist
spec:
  replicas: 3
  strategy:
    type: RollingUpdate
    rollingUpdate:
      maxSurge: 1
      maxUnavailable: 0
---
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: hotel-receptionist-hpa
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: hotel-receptionist
  minReplicas: 2
  maxReplicas: 10
  metrics:
    - type: Resource
      resource:
        name: cpu
        target:
          type: Utilization
          averageUtilization: 70
```

---

## Maintenance

### Regular Updates

- Monthly security patches
- Quarterly dependency updates
- Annual full security audit

### Monitoring Metrics

- **CPU**: Keep below 70%
- **Memory**: Keep below 80%
- **Response Time**: Keep under 2 seconds
- **Error Rate**: Keep below 0.1%
- **Uptime**: Target 99.9%

### Alerting

```yaml
# Alert thresholds
cpu_usage: alert if > 80% for 5 minutes
memory_usage: alert if > 85% for 5 minutes
error_rate: alert if > 1% for 2 minutes
response_time: alert if p95 > 5 seconds
database_connection: alert if > 90% of pool
```

---

## Checklist Before Going Live

- [ ] All security measures in place
- [ ] Monitoring and alerting configured
- [ ] Backup and recovery tested
- [ ] Load testing completed
- [ ] Documentation updated
- [ ] Team trained on deployment
- [ ] Rollback plan documented
- [ ] Communication plan for incidents
- [ ] User communication ready
- [ ] Launch approved by stakeholders

**You're ready for production!** 🚀
