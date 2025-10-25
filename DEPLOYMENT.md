# Deployment Guide

## Production Deployment Options

### 1. Local Development Server

#### Backend
```bash
cd backend/api
python main.py
```
Access: `http://localhost:8000`

#### Frontend  
```bash
cd frontend/web
npm run dev
```
Access: `http://localhost:5174`

### 2. Production Build

#### Frontend Build
```bash
cd frontend/web
npm run build
```

The built files will be in `frontend/web/dist/`

#### Backend Production
```bash
cd backend
pip install gunicorn
gunicorn api.main:app --host 0.0.0.0 --port 8000 --workers 4
```

### 3. Docker Deployment

#### Backend Dockerfile
```dockerfile
FROM python:3.9-slim

WORKDIR /app
COPY backend/ .
COPY shared/ ./shared/

RUN pip install --no-cache-dir -r requirements.txt

EXPOSE 8000

CMD ["uvicorn", "api.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

#### Frontend Dockerfile
```dockerfile
FROM node:18-alpine AS builder

WORKDIR /app
COPY frontend/web/package*.json ./
RUN npm ci

COPY frontend/web/ .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 80
```

#### Docker Compose
```yaml
version: '3.8'

services:
  backend:
    build:
      context: .
      dockerfile: backend/Dockerfile
    ports:
      - "8000:8000"
    environment:
      - OPENAI_API_KEY=${OPENAI_API_KEY}
    volumes:
      - ./data:/app/data
    restart: unless-stopped

  frontend:
    build:
      context: .
      dockerfile: frontend/Dockerfile
    ports:
      - "80:80"
    depends_on:
      - backend
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/nginx/ssl
    depends_on:
      - frontend
      - backend
    restart: unless-stopped
```

### 4. Cloud Deployment

#### AWS Deployment

**Using AWS ECS:**
1. Create ECR repositories
2. Push Docker images
3. Create ECS task definitions
4. Deploy using ECS service

**Using AWS Lambda + API Gateway:**
```python
# Use Mangum for FastAPI on Lambda
from mangum import Mangum
from api.main import app

handler = Mangum(app)
```

#### Google Cloud Platform

**Using Cloud Run:**
```bash
# Build and deploy backend
gcloud builds submit --tag gcr.io/PROJECT_ID/neatify-backend
gcloud run deploy --image gcr.io/PROJECT_ID/neatify-backend --platform managed

# Deploy frontend to Cloud Storage + CDN
gsutil rsync -r -d frontend/web/dist gs://neatify-frontend
```

#### Azure Deployment

**Using Azure Container Instances:**
```bash
az container create \
    --resource-group neatify-rg \
    --name neatify-backend \
    --image neatify/backend:latest \
    --dns-name-label neatify-api \
    --ports 8000
```

### 5. Kubernetes Deployment

#### Backend Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: neatify-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: neatify-backend
  template:
    metadata:
      labels:
        app: neatify-backend
    spec:
      containers:
      - name: backend
        image: neatify/backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: OPENAI_API_KEY
          valueFrom:
            secretKeyRef:
              name: api-secrets
              key: openai-key
---
apiVersion: v1
kind: Service
metadata:
  name: neatify-backend-service
spec:
  selector:
    app: neatify-backend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 8000
  type: ClusterIP
```

#### Frontend Deployment
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: neatify-frontend
spec:
  replicas: 2
  selector:
    matchLabels:
      app: neatify-frontend
  template:
    metadata:
      labels:
        app: neatify-frontend
    spec:
      containers:
      - name: frontend
        image: neatify/frontend:latest
        ports:
        - containerPort: 80
---
apiVersion: v1
kind: Service
metadata:
  name: neatify-frontend-service
spec:
  selector:
    app: neatify-frontend
  ports:
  - protocol: TCP
    port: 80
    targetPort: 80
  type: LoadBalancer
```

## Environment Configuration

### Environment Variables

#### Backend
```bash
# AI Configuration
OPENAI_API_KEY=sk-your-openai-api-key
ENABLE_AI_FEATURES=true

# Database (if using persistence)
DATABASE_URL=postgresql://user:pass@localhost/neatify

# Security
CORS_ORIGINS=http://localhost:5174,https://yourdomain.com
SECRET_KEY=your-secret-key

# Performance
MAX_WORKERS=4
CACHE_DURATION=3600
MEMORY_LIMIT_MB=2048
```

#### Frontend
```bash
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_URL=ws://localhost:8000/ws
VITE_ENVIRONMENT=production
```

### Production Configuration

#### Backend Settings
```python
# config.py
import os

class Config:
    # API Settings
    SECRET_KEY = os.getenv("SECRET_KEY", "dev-secret-key")
    CORS_ORIGINS = os.getenv("CORS_ORIGINS", "").split(",")
    
    # AI Settings
    OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")
    ENABLE_AI_FEATURES = os.getenv("ENABLE_AI_FEATURES", "true").lower() == "true"
    
    # Performance
    MAX_WORKERS = int(os.getenv("MAX_WORKERS", "4"))
    MEMORY_LIMIT_MB = int(os.getenv("MEMORY_LIMIT_MB", "2048"))
    
    # Database
    DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./neatify.db")
```

## Security Considerations

### 1. Authentication & Authorization
```python
# Add JWT authentication
from fastapi_users import FastAPIUsers
from fastapi_users.authentication import JWTAuthentication

# Implement user management
# Add role-based access control
```

### 2. API Security
- Enable CORS properly
- Add rate limiting
- Use HTTPS in production
- Validate all inputs
- Sanitize file paths

### 3. File System Security
- Restrict access to safe directories
- Validate file paths
- Use proper file permissions
- Scan for malicious files

### 4. Nginx Configuration
```nginx
server {
    listen 443 ssl;
    server_name yourdomain.com;
    
    ssl_certificate /etc/nginx/ssl/cert.pem;
    ssl_certificate_key /etc/nginx/ssl/key.pem;
    
    # Frontend
    location / {
        proxy_pass http://frontend:80;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    # Backend API
    location /api/ {
        proxy_pass http://backend:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    # WebSocket
    location /ws {
        proxy_pass http://backend:8000;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection "upgrade";
        proxy_set_header Host $host;
    }
}
```

## Monitoring & Logging

### 1. Application Logging
```python
import logging
import sys

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('app.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
```

### 2. Health Checks
```python
@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0",
        "ai_status": get_ai_status(),
        "memory_usage": get_memory_usage()
    }
```

### 3. Metrics Collection
```python
# Add Prometheus metrics
from prometheus_client import Counter, Histogram, generate_latest

REQUEST_COUNT = Counter('requests_total', 'Total requests')
REQUEST_DURATION = Histogram('request_duration_seconds', 'Request duration')

@app.middleware("http")
async def add_metrics(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    REQUEST_COUNT.inc()
    REQUEST_DURATION.observe(time.time() - start_time)
    return response
```

## Performance Optimization

### 1. Backend Optimization
- Use async/await for I/O operations
- Implement connection pooling
- Add caching (Redis)
- Optimize database queries
- Use background tasks for heavy operations

### 2. Frontend Optimization
- Code splitting and lazy loading
- Image optimization
- Caching strategies
- Bundle size optimization
- Service worker for offline support

### 3. Infrastructure Optimization
- Use CDN for static assets
- Enable gzip compression
- Optimize database indices
- Use load balancing
- Implement auto-scaling

## Backup & Recovery

### 1. Data Backup
```bash
# Database backup
pg_dump neatify > neatify_backup.sql

# Configuration backup
tar -czf config_backup.tar.gz config/ .env
```

### 2. Disaster Recovery
- Regular automated backups
- Multi-region deployment
- Database replication
- Infrastructure as Code (Terraform)

## Scaling Considerations

### 1. Horizontal Scaling
- Load balancer configuration
- Stateless backend design
- Shared cache (Redis)
- Message queue (RabbitMQ/Celery)

### 2. Vertical Scaling
- Memory optimization
- CPU utilization
- Storage optimization
- Network bandwidth

## Troubleshooting

### Common Issues

1. **WebSocket Connection Failed**
   - Check firewall settings
   - Verify proxy configuration
   - Ensure WebSocket support

2. **AI Features Not Working**
   - Verify API key configuration
   - Check model downloads
   - Review dependency installation

3. **File Access Permissions**
   - Check user permissions
   - Verify file system access
   - Review security policies

4. **Performance Issues**
   - Monitor memory usage
   - Check CPU utilization
   - Review scan configurations
   - Optimize file system access

### Logs Location
- Backend: `/var/log/neatify/backend.log`
- Frontend: Browser developer console
- Nginx: `/var/log/nginx/access.log`
- System: `/var/log/syslog`