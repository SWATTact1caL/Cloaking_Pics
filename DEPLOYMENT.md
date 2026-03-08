# Deployment Guide

Production deployment instructions for Privacy Cloak.

## Deployment Architecture

```
┌─────────────────────┐
│   Vercel Frontend   │ (Next.js)
│  (http only OK)     │
└──────────┬──────────┘
           │ HTTPS
           ▼
┌─────────────────────┐
│  FastAPI Backend    │ (Python)
│   (Heroku/Railway)  │
└─────────────────────┘
           │
           ▼
       No Storage
     (In-Memory)
```

## Production Checklist

- [ ] Environment variables configured
- [ ] HTTPS enabled
- [ ] CORS properly configured
- [ ] Rate limiting enabled
- [ ] Error logging setup
- [ ] Database optional (no persistence needed)
- [ ] Image size limits enforced
- [ ] Memory limits enforced
- [ ] Security headers set
- [ ] API authentication (if needed)

## Option 1: Vercel (Frontend) + Railway (Backend)

### Recommended for Quick Deployment

## Frontend Deployment (Vercel)

### Prerequisites
- Vercel account (https://vercel.com/signup)
- GitHub account with your repo

### Deploy Steps

1. **Push to GitHub**
   ```bash
   git add .
   git commit -m "Ready for production"
   git push origin main
   ```

2. **Connect to Vercel**
   - Go to https://vercel.com/dashboard
   - Click "Add New" → "Project"
   - Select your GitHub repo
   - Click "Import"

3. **Configure Environment**
   - In "Environment Variables" section, add:
     ```
     Name: NEXT_PUBLIC_API_URL
     Value: https://your-backend.railway.app  # Use actual Railway URL
     ```

4. **Deploy**
   - Click "Deploy"
   - Wait 2–3 minutes
   - Your site is live at `https://your-app-name.vercel.app`

### Post-Deployment

- Update `NEXT_PUBLIC_API_URL` after backend deployment
- Redeploy frontend

## Backend Deployment (Railway)

### Prerequisites
- Railway account (https://railway.app)
- GitHub connected

### Deploy Steps

1. **Push to GitHub** (if not already done)

2. **Create New Project on Railway**
   - Go to https://railway.app/dashboard
   - Click "New Project"
   - Click "Deploy from GitHub repo"
   - Select your repo
   - Select "Python" service

3. **Configure Environment Variables**
   - In Railway dashboard, go to Variables
   - Add:
     ```
     API_HOST=0.0.0.0
     API_PORT=8000
     DEVICE=cpu
     LOG_LEVEL=INFO
     MAX_IMAGE_SIZE=20971520
     ENVIRONMENT=production
     ```

4. **Enable Networking**
   - Click on your deployment
   - Go to "Settings" → "Public Networking"
   - Toggle "On"
   - Note the URL (e.g., `https://your-api.railway.app`)

5. **Tests**
   ```bash
   # Replace with your Railway URL
   curl -X GET https://your-api.railway.app/health
   # Should return: {"status": "ok"}
   ```

6. **Update Frontend**
   - Go back to Vercel
   - Update `NEXT_PUBLIC_API_URL` environment variable
   - Redeploy

## Option 2: Heroku (Deprecated)

Heroku discontinued free tier. Use Railway instead.

## Option 3: Docker Hub + Digital Ocean

### Prerequisites
- Docker Hub account
- Digital Ocean account
- $5+/month VPS

### Build & Push Image

```bash
# Build
docker build -f backend/Dockerfile -t your-username/privacy-cloak-backend:latest ./backend

# Push to Docker Hub
docker push your-username/privacy-cloak-backend:latest
```

## Option 4: AWS (Scalable)

### ECS (Elastic Container Service)

1. Build and push to ECR:
   ```bash
   aws ecr get-login-password --region us-east-1 | docker login --username AWS --password-stdin <AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com
   
   docker build -t privacy-cloak:latest ./backend
   docker tag privacy-cloak:latest <AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/privacy-cloak:latest
   docker push <AWS_ACCOUNT_ID>.dkr.ecr.us-east-1.amazonaws.com/privacy-cloak:latest
   ```

2. Create ECS task definition with:
   - CPU: 1024 (1 vCPU)
   - Memory: 2048 MB
   - Port: 8000

3. Create ECS service with:
   - Load balancer: ALB
   - Desired count: 2

### CloudFront (CDN)

- Distribute frontend assets globally
- Cache static content

### S3 (Optional)

- Store processed images temporarily (if you add persistence later)

## Production Configuration

### Backend (.env.production)

```env
API_HOST=0.0.0.0
API_PORT=8000
DEVICE=cpu
LOG_LEVEL=WARNING
MAX_IMAGE_SIZE=20971520
ENVIRONMENT=production
CORS_ORIGINS=["https://your-frontend.vercel.app"]
RATE_LIMIT=100/hour
CLEANUP_INTERVAL=300  # seconds
```

### Frontend (.env.production)

```env
NEXT_PUBLIC_API_URL=https://your-backend.railway.app
NEXT_PUBLIC_ENVIRONMENT=production
NEXT_PUBLIC_MAX_FILE_SIZE=20971520
```

## CORS Configuration

Backend `main.py` should include:

```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "https://your-frontend.vercel.app",
        "http://localhost:3000"  # Development only
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Security Hardening

### Enable HTTPS

Both Vercel and Railway provide HTTPS by default.

### Rate Limiting

Add to `backend/main.py`:
```python
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter

@app.post("/api/cloak")
@limiter.limit("10/minute")
async def cloak_image(request):
    ...
```

### Security Headers

Add to `backend/main.py`:
```python
from fastapi.middleware.trustedhost import TrustedHostMiddleware
from fastapi.middleware.gzip import GZIPMiddleware

app.add_middleware(GZIPMiddleware, minimum_size=1000)
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["your-backend.railway.app"]
)

@app.middleware("http")
async def add_security_headers(request, call_next):
    response = await call_next(request)
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["X-XSS-Protection"] = "1; mode=block"
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"
    return response
```

## Monitoring & Logging

### Backend Logging

```python
import logging

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)
```

### Error Tracking

Use Sentry:

```bash
pip install sentry-sdk
```

In `backend/main.py`:
```python
import sentry_sdk

sentry_sdk.init(
    dsn="https://YOUR_SENTRY_DSN@sentry.io/PROJECT_ID",
    environment="production",
    traces_sample_rate=0.1
)
```

### Performance Monitoring

Track with New Relic or DataDog (if needed for large scale).

## Scaling Considerations

### Current Setup (Free Tier)

- Vercel: 1,000 function invocations/day free
- Railway: $5/month or pay-as-you-go
- **Target: ~10,000 images/month**

### High-Scale Setup (>100k images/month)

Consider:
1. **Queue System**: Redis + Celery for batch processing
2. **Caching**: Redis for fast results on duplicate images
3. **Database**: PostgreSQL to store metrics (optional)
4. **CDN**: CloudFlare for asset distribution
5. **Load Balancing**: Multiple backend instances

Example high-scale architecture:

```
Vercel (Frontend) → CloudFlare CDN
                  ↓
            API Gateway (Kong)
           ↙ ↓ ↓ ↓ ↘
    FastAPI Instances (×4)
           ↓
        Redis Queue
           ↓
    Worker Processes
```

## Database (Optional)

If you want to store metrics:

```sql
CREATE TABLE cloak_history (
    id UUID PRIMARY KEY,
    user_ip VARCHAR(45),
    image_hash VARCHAR(64),
    intensity INT,
    psnr FLOAT,
    ssim FLOAT,
    created_at TIMESTAMP,
    removed_at TIMESTAMP DEFAULT (NOW() + '7 days')
);
```

Auto-delete after 7 days to maintain privacy.

## Disaster Recovery

1. **Backup Code**: GitHub is your backup
2. **Backup Configuration**: Store `.env.production` securely
3. **Backup Database** (if used): Automated snapshots
4. **Redundancy**: Use multi-region deployments for critical production

## Cost Estimation

| Service | Free Tier | Paid |
|---------|-----------|------|
| Vercel Frontend | 100GB/month bandwidth | $20+/month |
| Railway Backend | $5 base + usage | $5+/month |
| Sentry (Error tracking) | 5,000 errors/month | $29+/month |
| CloudFlare CDN | Limited | $20+/month |
| **Total** | **~$10/month** | **$50+/month** |

## Verification After Deployment

1. **Test Frontend**
   ```bash
   curl https://your-frontend.vercel.app
   ```

2. **Test Backend Health**
   ```bash
   curl https://your-backend.railway.app/health
   ```

3. **Test API**
   ```bash
   curl -X POST https://your-backend.railway.app/api/cloak \
     -H "Content-Type: application/json" \
     -d '{"intensity": 50}'
   ```

4. **Test Full Flow**
   - Visit https://your-frontend.vercel.app
   - Upload an image
   - Verify processing completes
   - Verify metrics display
   - Download cloaked image

## Common Issues

### CORS Error in Browser Console

**Problem:** `Access to XMLHttpRequest from origin has been blocked`

**Solution:**
1. Check `NEXT_PUBLIC_API_URL` in Vercel environment variables
2. Add frontend URL to `CORS_ORIGINS` in backend
3. Redeploy both services

### 504 Gateway Timeout

**Problem:** Image processing exceeds 30s timeout on Vercel

**Solution:**
- Reduce max image size: `MAX_IMAGE_SIZE=10485760` (10MB)
- Use GPU: Deploy on Railway with GPU add-on
- Set `DEVICE=cuda` if available

### Memory Issues on Railway

**Problem:** Deployment crashes with out-of-memory

**Solution:**
1. Upgrade Railway plan from $5 to $10/month
2. Or reduce `MAX_IMAGE_SIZE`
3. Use CPU only (not GPU) to save memory

### Environment Variables Not Applied

**Problem:** Changes to environment variables don't take effect

**Solution:**
- Redeploy after changing variables:
  ```bash
  vercel --prod  # Frontend
  ```
- Manual redeploy in Railway dashboard

## Maintenance

### Regular Tasks

- **Weekly**: Check error logs in Sentry
- **Monthly**: Review billing and usage
- **Quarterly**: Update dependencies (`npm update`, `pip install -U`)

### Update Deployment

```bash
# Frontend
git push origin main
# Vercel auto-deploys

# Backend
git push origin main
# Railway auto-deploys if connected to GitHub
```

## Support & Troubleshooting

- Railway Docs: https://docs.railway.app/
- Vercel Docs: https://vercel.com/docs
- FastAPI Docs: https://fastapi.tiangolo.com/
- Next.js Docs: https://nextjs.org/docs

---

**Deployment complete!** Your Privacy Cloak is now live. 🎉
