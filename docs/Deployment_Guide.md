# Deployment Guide for CandleVision

This guide covers deployment options for CandleVision in various environments.

## Docker Deployment

### Prerequisites
- Docker and Docker Compose installed
- 8GB RAM minimum
- 20GB storage space

### 1. Docker Compose Setup

Create `docker-compose.yml`:

```yaml
version: '3.8'

services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: candlevision
      POSTGRES_USER: candlevision
      POSTGRES_PASSWORD: ${POSTGRES_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    ports:
      - "5432:5432"
    restart: unless-stopped

  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"
    restart: unless-stopped

  backend:
    build:
      context: .
      dockerfile: backend/Dockerfile
    environment:
      - DATABASE_URL=postgresql://candlevision:${POSTGRES_PASSWORD}@postgres:5432/candlevision
      - REDIS_URL=redis://redis:6379
      - SECRET_KEY=${SECRET_KEY}
      - ALPHA_VANTAGE_API_KEY=${ALPHA_VANTAGE_API_KEY}
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    restart: unless-stopped
    volumes:
      - ./ai_models:/app/ai_models
      - ./logs:/app/logs

  frontend:
    build:
      context: ./frontend
      dockerfile: Dockerfile
    ports:
      - "3000:3000"
    environment:
      - VITE_API_URL=http://localhost:8000
    restart: unless-stopped

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - ./ssl:/etc/ssl/certs
    depends_on:
      - frontend
      - backend
    restart: unless-stopped

volumes:
  postgres_data:
```

### 2. Environment Configuration

Create `.env` file:

```env
POSTGRES_PASSWORD=your-secure-postgres-password
SECRET_KEY=your-secret-key-minimum-32-characters
ALPHA_VANTAGE_API_KEY=your-alpha-vantage-key
ENVIRONMENT=production
DEBUG=False
```

### 3. Backend Dockerfile

Create `backend/Dockerfile`:

```dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    g++ \
    make \
    && rm -rf /var/lib/apt/lists/*

# Install TA-Lib
RUN wget http://prdownloads.sourceforge.net/ta-lib/ta-lib-0.4.0-src.tar.gz && \
    tar -xzf ta-lib-0.4.0-src.tar.gz && \
    cd ta-lib/ && \
    ./configure --prefix=/usr && \
    make && \
    make install && \
    cd .. && \
    rm -rf ta-lib ta-lib-0.4.0-src.tar.gz

# Copy requirements and install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY backend/ .

# Create directories
RUN mkdir -p ai_models logs database

# Expose port
EXPOSE 8000

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### 4. Frontend Dockerfile

Create `frontend/Dockerfile`:

```dockerfile
# Build stage
FROM node:18-alpine as builder

WORKDIR /app

# Copy package files
COPY package*.json ./

# Install dependencies
RUN npm ci --only=production

# Copy source code
COPY . .

# Build application
RUN npm run build

# Production stage
FROM nginx:alpine

# Copy built files
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/nginx.conf

EXPOSE 3000

CMD ["nginx", "-g", "daemon off;"]
```

### 5. Deploy with Docker Compose

```bash
# Build and start services
docker-compose up -d --build

# Check status
docker-compose ps

# View logs
docker-compose logs -f backend
```

## AWS Deployment

### Prerequisites
- AWS CLI configured
- Terraform installed (optional)

### 1. ECS Deployment

#### Task Definition
```json
{
  "family": "candlevision",
  "networkMode": "awsvpc",
  "requiresCompatibilities": ["FARGATE"],
  "cpu": "1024",
  "memory": "2048",
  "executionRoleArn": "arn:aws:iam::account:role/ecsTaskExecutionRole",
  "containerDefinitions": [
    {
      "name": "backend",
      "image": "your-account.dkr.ecr.region.amazonaws.com/candlevision-backend:latest",
      "portMappings": [
        {
          "containerPort": 8000,
          "protocol": "tcp"
        }
      ],
      "environment": [
        {
          "name": "DATABASE_URL",
          "value": "postgresql://user:pass@rds-endpoint:5432/candlevision"
        }
      ],
      "logConfiguration": {
        "logDriver": "awslogs",
        "options": {
          "awslogs-group": "/ecs/candlevision",
          "awslogs-region": "us-east-1",
          "awslogs-stream-prefix": "ecs"
        }
      }
    }
  ]
}
```

#### Service Configuration
```bash
aws ecs create-service \
  --cluster candlevision-cluster \
  --service-name candlevision-service \
  --task-definition candlevision:1 \
  --desired-count 2 \
  --launch-type FARGATE \
  --network-configuration "awsvpcConfiguration={subnets=[subnet-12345],securityGroups=[sg-12345],assignPublicIp=ENABLED}"
```

### 2. RDS Setup

```bash
aws rds create-db-instance \
  --db-instance-identifier candlevision-db \
  --db-instance-class db.t3.medium \
  --engine postgres \
  --engine-version 15.3 \
  --master-username candlevision \
  --master-user-password your-password \
  --allocated-storage 100 \
  --storage-type gp2 \
  --vpc-security-group-ids sg-12345 \
  --db-subnet-group-name candlevision-subnet-group
```

### 3. Load Balancer

```bash
aws elbv2 create-load-balancer \
  --name candlevision-alb \
  --subnets subnet-12345 subnet-67890 \
  --security-groups sg-12345 \
  --scheme internet-facing \
  --type application
```

## Kubernetes Deployment

### 1. Namespace and ConfigMap

```yaml
apiVersion: v1
kind: Namespace
metadata:
  name: candlevision
---
apiVersion: v1
kind: ConfigMap
metadata:
  name: candlevision-config
  namespace: candlevision
data:
  DATABASE_URL: "postgresql://user:pass@postgres:5432/candlevision"
  REDIS_URL: "redis://redis:6379"
```

### 2. Backend Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: candlevision-backend
  namespace: candlevision
spec:
  replicas: 3
  selector:
    matchLabels:
      app: candlevision-backend
  template:
    metadata:
      labels:
        app: candlevision-backend
    spec:
      containers:
      - name: backend
        image: candlevision/backend:latest
        ports:
        - containerPort: 8000
        envFrom:
        - configMapRef:
            name: candlevision-config
        - secretRef:
            name: candlevision-secrets
        resources:
          requests:
            memory: "1Gi"
            cpu: "500m"
          limits:
            memory: "2Gi"
            cpu: "1000m"
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 30
          periodSeconds: 10
        readinessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 5
          periodSeconds: 5
---
apiVersion: v1
kind: Service
metadata:
  name: candlevision-backend-service
  namespace: candlevision
spec:
  selector:
    app: candlevision-backend
  ports:
  - port: 8000
    targetPort: 8000
  type: ClusterIP
```

### 3. Frontend Deployment

```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: candlevision-frontend
  namespace: candlevision
spec:
  replicas: 2
  selector:
    matchLabels:
      app: candlevision-frontend
  template:
    metadata:
      labels:
        app: candlevision-frontend
    spec:
      containers:
      - name: frontend
        image: candlevision/frontend:latest
        ports:
        - containerPort: 3000
        resources:
          requests:
            memory: "256Mi"
            cpu: "100m"
          limits:
            memory: "512Mi"
            cpu: "200m"
---
apiVersion: v1
kind: Service
metadata:
  name: candlevision-frontend-service
  namespace: candlevision
spec:
  selector:
    app: candlevision-frontend
  ports:
  - port: 3000
    targetPort: 3000
  type: ClusterIP
```

### 4. Ingress

```yaml
apiVersion: networking.k8s.io/v1
kind: Ingress
metadata:
  name: candlevision-ingress
  namespace: candlevision
  annotations:
    kubernetes.io/ingress.class: nginx
    cert-manager.io/cluster-issuer: letsencrypt-prod
    nginx.ingress.kubernetes.io/rate-limit: "100"
spec:
  tls:
  - hosts:
    - candlevision.com
    - api.candlevision.com
    secretName: candlevision-tls
  rules:
  - host: candlevision.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: candlevision-frontend-service
            port:
              number: 3000
  - host: api.candlevision.com
    http:
      paths:
      - path: /
        pathType: Prefix
        backend:
          service:
            name: candlevision-backend-service
            port:
              number: 8000
```

## Production Considerations

### 1. Security

#### SSL/TLS Configuration
```nginx
server {
    listen 443 ssl http2;
    server_name candlevision.com;
    
    ssl_certificate /etc/ssl/certs/candlevision.crt;
    ssl_certificate_key /etc/ssl/private/candlevision.key;
    
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers ECDHE-RSA-AES256-GCM-SHA512:DHE-RSA-AES256-GCM-SHA512;
    ssl_prefer_server_ciphers off;
    
    location / {
        proxy_pass http://frontend:3000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
    
    location /api/ {
        proxy_pass http://backend:8000/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }
}
```

#### Environment Variables
```bash
# Generate secure secret key
openssl rand -hex 32

# Set production environment
export ENVIRONMENT=production
export DEBUG=False
export DATABASE_URL=postgresql://user:pass@host/db
export SECRET_KEY=your-generated-secret-key
```

### 2. Monitoring

#### Prometheus Configuration
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: prometheus-config
data:
  prometheus.yml: |
    global:
      scrape_interval: 15s
    scrape_configs:
    - job_name: 'candlevision-backend'
      static_configs:
      - targets: ['candlevision-backend-service:8000']
      metrics_path: /metrics
```

#### Grafana Dashboard
```json
{
  "dashboard": {
    "title": "CandleVision Metrics",
    "panels": [
      {
        "title": "API Response Time",
        "type": "graph",
        "targets": [
          {
            "expr": "histogram_quantile(0.95, http_request_duration_seconds_bucket)"
          }
        ]
      }
    ]
  }
}
```

### 3. Logging

#### ELK Stack Configuration
```yaml
apiVersion: v1
kind: ConfigMap
metadata:
  name: filebeat-config
data:
  filebeat.yml: |
    filebeat.inputs:
    - type: container
      paths:
        - /var/log/containers/*candlevision*.log
    output.elasticsearch:
      hosts: ["elasticsearch:9200"]
    setup.kibana:
      host: "kibana:5601"
```

### 4. Backup Strategy

#### Database Backup
```bash
#!/bin/bash
# Automated database backup script

DATE=$(date +%Y%m%d_%H%M%S)
BACKUP_FILE="candlevision_backup_$DATE.sql"

pg_dump $DATABASE_URL > $BACKUP_FILE
gzip $BACKUP_FILE

# Upload to S3
aws s3 cp $BACKUP_FILE.gz s3://candlevision-backups/

# Cleanup local files older than 7 days
find . -name "candlevision_backup_*.sql.gz" -mtime +7 -delete
```

#### AI Models Backup
```bash
#!/bin/bash
# Backup AI models

tar -czf ai_models_$(date +%Y%m%d).tar.gz ai_models/
aws s3 cp ai_models_$(date +%Y%m%d).tar.gz s3://candlevision-models/
```

### 5. Auto-scaling

#### Horizontal Pod Autoscaler
```yaml
apiVersion: autoscaling/v2
kind: HorizontalPodAutoscaler
metadata:
  name: candlevision-backend-hpa
  namespace: candlevision
spec:
  scaleTargetRef:
    apiVersion: apps/v1
    kind: Deployment
    name: candlevision-backend
  minReplicas: 2
  maxReplicas: 10
  metrics:
  - type: Resource
    resource:
      name: cpu
      target:
        type: Utilization
        averageUtilization: 70
  - type: Resource
    resource:
      name: memory
      target:
        type: Utilization
        averageUtilization: 80
```

## Troubleshooting

### Common Issues

#### Database Connection
```bash
# Test database connection
psql $DATABASE_URL -c "SELECT version();"

# Check connection pool
kubectl logs -n candlevision deployment/candlevision-backend | grep "database"
```

#### Memory Issues
```bash
# Check memory usage
kubectl top pods -n candlevision

# Scale down replicas if needed
kubectl scale deployment candlevision-backend --replicas=1 -n candlevision
```

#### SSL Certificate Issues
```bash
# Check certificate expiry
openssl x509 -in /path/to/cert.pem -text -noout | grep "Not After"

# Renew Let's Encrypt certificates
certbot renew --dry-run
```

### Performance Optimization

#### Database Optimization
```sql
-- Create indexes for frequent queries
CREATE INDEX idx_analysis_results_user_id ON analysis_results(user_id);
CREATE INDEX idx_market_data_logs_symbol ON market_data_logs(symbol);

-- Analyze query performance
EXPLAIN ANALYZE SELECT * FROM analysis_results WHERE user_id = 1;
```

#### Caching Strategy
```python
# Redis caching for market data
import redis

cache = redis.Redis(host='redis', port=6379, db=0)

def get_cached_data(symbol, timeframe):
    key = f"market_data:{symbol}:{timeframe}"
    cached = cache.get(key)
    if cached:
        return json.loads(cached)
    return None

def cache_data(symbol, timeframe, data, ttl=300):
    key = f"market_data:{symbol}:{timeframe}"
    cache.setex(key, ttl, json.dumps(data))
```

## Maintenance

### Regular Tasks

#### Weekly Maintenance
```bash
#!/bin/bash
# Weekly maintenance script

# Database maintenance
psql $DATABASE_URL -c "VACUUM ANALYZE;"

# Log rotation
find /var/log/candlevision -name "*.log" -mtime +30 -delete

# Update dependencies
docker-compose pull
docker-compose up -d --force-recreate
```

#### Monthly Tasks
- Review and update SSL certificates
- Analyze performance metrics
- Review and rotate API keys
- Update AI models if available
- Review backup integrity

### Monitoring Checklist
- [ ] API response times < 200ms
- [ ] Database connection pool healthy
- [ ] Disk usage < 80%
- [ ] Memory usage < 80%
- [ ] SSL certificates valid > 30 days
- [ ] Backup success rate > 95%
- [ ] Error rate < 1%

## Support

For deployment support:
- Email: devops@candlevision.com
- Slack: #candlevision-deployments
- Documentation: https://docs.candlevision.com/deployment