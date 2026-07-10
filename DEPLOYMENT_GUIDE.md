# Deployment Guide - AI Hotel Receptionist

This guide covers deploying the AI Hotel Receptionist system to various environments.

---

## Table of Contents

1. [Local Docker Development](#local-docker-development)
2. [Railway Deployment](#railway-deployment)
3. [Production Considerations](#production-considerations)
4. [Troubleshooting](#troubleshooting)

---

## Local Docker Development

### Prerequisites

- Docker Desktop installed and running
- Docker Compose installed (included with Docker Desktop)
- `.env` file configured with `GEMINI_API_KEY`

### Quick Start

```bash
# 1. Copy environment template
cp .env.example .env

# 2. Edit .env with your Gemini API key
# GEMINI_API_KEY=your_key_here

# 3. Build and start containers
docker-compose up --build

# 4. Access services
# - Frontend: http://localhost:3000
# - Backend API: http://localhost:8000
# - API Docs: http://localhost:8000/docs
```

### Docker Compose Commands

```bash
# Build images
docker-compose build

# Start services
docker-compose up

# Start in background
docker-compose up -d

# View logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend

# Stop services
docker-compose down

# Stop and remove volumes
docker-compose down -v

# Rebuild specific service
docker-compose build backend
```

### Verifying the Deployment

```bash
# Check backend health
curl http://localhost:8000/health

# Check backend API docs
open http://localhost:8000/docs

# Check frontend
open http://localhost:3000
```

---

## Railway Deployment

### Prerequisites

1. **Railway Account**: [Sign up at railway.app](https://railway.app)
2. **GitHub Repository**: Push your code to GitHub
3. **Railway CLI** (optional): `npm install -g @railway/cli`
4. **Environment Variables**: Have your `GEMINI_API_KEY` ready

### Deployment Steps

#### Option A: Using Railway Dashboard (Recommended)

1. **Connect GitHub**:
   - Go to [Railway Dashboard](https://railway.app/dashboard)
   - Click "New Project"
   - Select "Deploy from GitHub repo"
   - Authorize Railway and select your repository

2. **Configure Service**:
   - Railway will detect the Dockerfile
   - Add environment variables:
     - `GEMINI_API_KEY`: Your Google Gemini API key
     - `ENVIRONMENT`: `production`
     - `DEBUG`: `false`

3. **Deploy**:
   - Click "Deploy"
   - Monitor logs in the Railway dashboard
   - Service will be live at `https://your-service.railway.app`

#### Option B: Using Railway CLI

```bash
# Install Railway CLI
npm install -g @railway/cli

# Login to Railway
railway login

# Create new project
railway init

# Add environment variables
railway variables set GEMINI_API_KEY=your_key_here
railway variables set ENVIRONMENT=production
railway variables set DEBUG=false

# Deploy
railway up

# View logs
railway logs -f

# Get deployment URL
railway status
```

### Environment Variables for Railway

```
GEMINI_API_KEY=your_gemini_api_key_here
ENVIRONMENT=production
DEBUG=false
PYTHONUNBUFFERED=1
PYTHONDONTWRITEBYTECODE=1
LOG_LEVEL=INFO
HOST=0.0.0.0
PORT=8000
DATABASE_URL=sqlite:///./hotel_receptionist.db
```

### Custom Domain (Railway Plus)

1. Go to project settings
2. Add custom domain
3. Configure DNS with Railway's nameservers
4. SSL certificate auto-provisioned

---

## Production Considerations

### Database

#### SQLite (Current)
✅ **Pros**: Simple, single file, good for demos
❌ **Cons**: Not suitable for high-traffic production

#### PostgreSQL (Recommended for Production)
```bash
# In docker-compose, add PostgreSQL service:
postgres:
  image: postgres:15-alpine
  environment:
    POSTGRES_DB: hotel_receptionist
    POSTGRES_PASSWORD: ${DB_PASSWORD}
  volumes:
    - postgres_data:/var/lib/postgresql/data

# Set DATABASE_URL
DATABASE_URL=postgresql://user:password@postgres:5432/hotel_receptionist
```

### Logging

Current logging setup:
- Console output (stdout)
- File rotation (10MB max)
- Centralized configuration

For production:
- Consider centralized logging (CloudWatch, Datadog, ELK)
- Set `LOG_LEVEL=WARNING` to reduce noise
- Monitor error rates and alerts

### CORS Configuration

Update `ALLOWED_ORIGINS` for your deployed domain:
```
ALLOWED_ORIGINS=https://your-domain.com,https://www.your-domain.com
```

### API Rate Limiting

Consider adding rate limiting:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.get("/chat")
@limiter.limit("100/minute")
async def send_message(request: Request, ...):
    ...
```

### Security Headers

Add in FastAPI app:
```python
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response
```

### Monitoring & Alerts

Set up monitoring for:
- **Uptime**: Use Uptime Robot or Railway's built-in monitoring
- **Error Rates**: Track 4xx/5xx responses
- **Latency**: Monitor response times
- **API Key Usage**: Track Gemini API usage
- **Database**: Monitor connection pool and query times

### Backup Strategy

For SQLite:
```bash
# Daily backup
0 0 * * * cp hotel_receptionist.db hotel_receptionist.db.backup.$(date +%Y%m%d)
```

For PostgreSQL:
```bash
# Daily backup
0 0 * * * pg_dump -U user dbname > backup_$(date +%Y%m%d).sql
```

---

## Troubleshooting

### Backend Container Won't Start

```bash
# Check logs
docker-compose logs backend

# Common issues:
# 1. GEMINI_API_KEY not set
#    → Set it in .env file

# 2. Port already in use
#    → Change PORT in docker-compose.yml or kill process on 8000
#    → lsof -i :8000 (macOS/Linux)
#    → netstat -ano | findstr :8000 (Windows)

# 3. Out of memory
#    → Increase Docker memory limit in Docker settings
```

### Frontend Container Won't Start

```bash
# Check logs
docker-compose logs frontend

# Common issues:
# 1. npm install failed
#    → Delete node_modules and lock file, rebuild
#    rm -rf frontend/node_modules frontend/package-lock.json
#    docker-compose build frontend

# 2. Port 3000 already in use
#    → Change PORT in docker-compose.yml
```

### API Connection Failed

```bash
# Check backend is running
curl http://localhost:8000/health

# Check frontend .env points to correct backend URL
cat frontend/.env  # Should show: VITE_API_URL=http://localhost:8000

# In docker-compose, frontend must use service name:
# VITE_API_URL=http://backend:8000
```

### Database Connection Issues

```bash
# Check DATABASE_URL format
# SQLite: sqlite:///./hotel_receptionist.db
# PostgreSQL: postgresql://user:password@host:5432/dbname

# Reset database
rm hotel_receptionist.db
# Container will reinitialize on restart
docker-compose restart backend
```

### Gemini API Errors

```bash
# Verify API key is valid
# Check in Railway dashboard: Settings → Variables → GEMINI_API_KEY

# API rate limiting
# Wait and retry, or upgrade API plan

# Model not available
# Verify model name: LLM_MODEL=gemini-2.5-flash
```

### Memory Issues

```bash
# Monitor memory usage
docker stats

# If backend using excessive memory:
# 1. Reduce MAX_CONVERSATION_HISTORY
# 2. Enable conversation pruning
# 3. Increase Docker memory limits
# 4. Consider PostgreSQL over SQLite
```

### SSL/TLS Certificate Issues

Railway auto-provisions SSL for custom domains. If issues:
1. Go to Railway Project Settings
2. Clear custom domain and re-add
3. Wait 5-10 minutes for certificate provisioning

---

## Performance Tuning

### Gunicorn/Uvicorn Workers

In production, use multiple workers:
```bash
# In main.py or Dockerfile
uvicorn.run(..., workers=4)  # 2-4x CPU cores
```

### Connection Pooling

```python
# In database.py
engine = create_engine(
    DATABASE_URL,
    connect_args={
        "timeout": 15,
        "pool_size": 10,
        "max_overflow": 20,
    }
)
```

### Caching

```python
from functools import lru_cache

@lru_cache(maxsize=128)
async def get_faq_embeddings():
    # Cache expensive embedding operations
    pass
```

---

## Scaling Considerations

### Horizontal Scaling

1. **Load Balancer**: Use Nginx or Railway's built-in
2. **Database**: Move to PostgreSQL with read replicas
3. **Cache Layer**: Add Redis for session/FAQ cache
4. **Vector DB**: Use managed Pinecone instead of ChromaDB

### Vertical Scaling

- Increase container memory/CPU in Railway settings
- Use `workers` parameter for concurrent requests
- Optimize vector similarity searches with indexing

---

## Next Steps

- Set up monitoring and alerts
- Configure custom domain
- Enable analytics
- Plan for database migration to PostgreSQL
- Set up CI/CD pipeline for automatic deployments

For more information, visit:
- [Railway Documentation](https://docs.railway.app)
- [FastAPI Deployment](https://fastapi.tiangolo.com/deployment/)
- [Docker Documentation](https://docs.docker.com)
