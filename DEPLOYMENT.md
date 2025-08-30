# Deployment Guide

This guide covers deploying the Lead Management Platform to various environments.

## 🚀 Quick Start

### Prerequisites

- Docker and Docker Compose installed
- Git installed
- Domain name (for production)
- SSL certificate (for production)

### 1. Clone and Setup

```bash
git clone <repository-url>
cd lead-management-platform
chmod +x setup.sh
./setup.sh
```

### 2. Configure Environment

```bash
cp env.example .env
# Edit .env with your configuration
```

### 3. Start Services

```bash
# Development
docker-compose up -d

# Production
docker-compose -f docker-compose.prod.yml up -d
```

## 🌍 Deployment Options

### Local Development

Perfect for development and testing.

```bash
# Start development environment
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

**Access URLs:**
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Production Deployment

For production environments with high availability.

#### 1. Server Preparation

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/download/v2.20.0/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose

# Add user to docker group
sudo usermod -aG docker $USER
```

#### 2. Application Setup

```bash
# Clone repository
git clone <repository-url>
cd lead-management-platform

# Create production environment
cp env.example .env.prod

# Configure production settings
nano .env.prod
```

#### 3. SSL Certificate Setup

```bash
# Install Certbot
sudo apt install certbot

# Get SSL certificate
sudo certbot certonly --standalone -d yourdomain.com

# Copy certificates to nginx directory
sudo cp /etc/letsencrypt/live/yourdomain.com/fullchain.pem nginx/ssl/
sudo cp /etc/letsencrypt/live/yourdomain.com/privkey.pem nginx/ssl/
```

#### 4. Start Production Services

```bash
# Start production stack
docker-compose -f docker-compose.prod.yml --env-file .env.prod up -d

# Check service status
docker-compose -f docker-compose.prod.yml ps

# View logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Cloud Deployment

#### AWS Deployment

1. **EC2 Setup**
```bash
# Launch EC2 instance (t3.medium or larger)
# Configure security groups for ports 80, 443, 22

# Connect to instance
ssh -i your-key.pem ubuntu@your-ec2-ip

# Follow server preparation steps above
```

2. **RDS Database (Optional)**
```bash
# Create RDS PostgreSQL instance
# Update DATABASE_URL in .env.prod
DATABASE_URL=postgresql+asyncpg://user:password@your-rds-endpoint:5432/leadmanagement
```

3. **Load Balancer (Optional)**
```bash
# Create Application Load Balancer
# Configure target groups for backend services
# Update ALLOWED_ORIGINS in .env.prod
```

#### Google Cloud Platform

1. **Compute Engine Setup**
```bash
# Create VM instance
gcloud compute instances create lead-management \
  --zone=us-central1-a \
  --machine-type=e2-medium \
  --image-family=ubuntu-2004-lts \
  --image-project=ubuntu-os-cloud

# Connect to instance
gcloud compute ssh lead-management --zone=us-central1-a
```

2. **Cloud SQL (Optional)**
```bash
# Create Cloud SQL instance
gcloud sql instances create lead-management-db \
  --database-version=POSTGRES_15 \
  --tier=db-f1-micro \
  --region=us-central1
```

#### Azure Deployment

1. **Virtual Machine Setup**
```bash
# Create VM using Azure CLI
az vm create \
  --resource-group myResourceGroup \
  --name lead-management-vm \
  --image UbuntuLTS \
  --size Standard_B2s \
  --admin-username azureuser
```

2. **Azure Database (Optional)**
```bash
# Create Azure Database for PostgreSQL
az postgres flexible-server create \
  --resource-group myResourceGroup \
  --name lead-management-db \
  --admin-user adminuser \
  --admin-password YourPassword123!
```

### Container Orchestration

#### Docker Swarm

```bash
# Initialize swarm
docker swarm init

# Deploy stack
docker stack deploy -c docker-compose.prod.yml lead-management

# Check services
docker service ls

# Scale services
docker service scale lead-management_backend=3
```

#### Kubernetes

1. **Create Kubernetes manifests**
```yaml
# k8s/namespace.yaml
apiVersion: v1
kind: Namespace
metadata:
  name: lead-management

---
# k8s/postgres.yaml
apiVersion: apps/v1
kind: StatefulSet
metadata:
  name: postgres
  namespace: lead-management
spec:
  serviceName: postgres
  replicas: 1
  selector:
    matchLabels:
      app: postgres
  template:
    metadata:
      labels:
        app: postgres
    spec:
      containers:
      - name: postgres
        image: postgres:15-alpine
        env:
        - name: POSTGRES_DB
          value: "leadmanagement"
        - name: POSTGRES_USER
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: username
        - name: POSTGRES_PASSWORD
          valueFrom:
            secretKeyRef:
              name: db-secret
              key: password
        ports:
        - containerPort: 5432
        volumeMounts:
        - name: postgres-storage
          mountPath: /var/lib/postgresql/data
  volumeClaimTemplates:
  - metadata:
      name: postgres-storage
    spec:
      accessModes: [ "ReadWriteOnce" ]
      resources:
        requests:
          storage: 10Gi
```

2. **Deploy to Kubernetes**
```bash
# Apply manifests
kubectl apply -f k8s/

# Check deployment
kubectl get pods -n lead-management

# Access application
kubectl port-forward -n lead-management svc/frontend 3000:80
```

## 🔧 Configuration

### Environment Variables

Key configuration options in `.env`:

```bash
# Security
SECRET_KEY=your-super-secret-key
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30

# Database
DATABASE_URL=postgresql+asyncpg://user:password@host:port/db

# Email
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password

# SMS (Twilio)
TWILIO_ACCOUNT_SID=your-account-sid
TWILIO_AUTH_TOKEN=your-auth-token
TWILIO_PHONE_NUMBER=+1234567890

# AI/ML
AI_MODEL_THRESHOLD=0.7

# Business Settings
BUSINESS_NAME=Your Business Name
BUSINESS_EMAIL=contact@yourbusiness.com
```

### Nginx Configuration

Production nginx configuration:

```nginx
# nginx/nginx.prod.conf
events {
    worker_connections 1024;
}

http {
    upstream backend {
        server backend:8000;
    }

    upstream frontend {
        server frontend:3000;
    }

    server {
        listen 80;
        server_name yourdomain.com;
        return 301 https://$server_name$request_uri;
    }

    server {
        listen 443 ssl http2;
        server_name yourdomain.com;

        ssl_certificate /etc/nginx/ssl/fullchain.pem;
        ssl_certificate_key /etc/nginx/ssl/privkey.pem;

        # Security headers
        add_header X-Frame-Options DENY;
        add_header X-Content-Type-Options nosniff;
        add_header X-XSS-Protection "1; mode=block";

        # Frontend
        location / {
            proxy_pass http://frontend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }

        # Backend API
        location /api/ {
            proxy_pass http://backend;
            proxy_set_header Host $host;
            proxy_set_header X-Real-IP $remote_addr;
            proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
            proxy_set_header X-Forwarded-Proto $scheme;
        }
    }
}
```

## 📊 Monitoring

### Health Checks

```bash
# Check service health
curl -f http://localhost:8000/health

# Check database
docker-compose exec postgres pg_isready -U user -d leadmanagement

# Check Redis
docker-compose exec redis redis-cli ping
```

### Logs

```bash
# View all logs
docker-compose logs -f

# View specific service logs
docker-compose logs -f backend
docker-compose logs -f frontend
docker-compose logs -f celery_worker

# Production logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Metrics

Access monitoring dashboards:

- **Prometheus**: http://localhost:9090
- **Grafana**: http://localhost:3001 (admin/admin)

## 🔒 Security

### SSL/TLS Setup

```bash
# Auto-renewal with Certbot
sudo crontab -e

# Add this line for auto-renewal
0 12 * * * /usr/bin/certbot renew --quiet
```

### Firewall Configuration

```bash
# UFW setup
sudo ufw allow 22/tcp
sudo ufw allow 80/tcp
sudo ufw allow 443/tcp
sudo ufw enable
```

### Database Security

```bash
# Change default passwords
# Use strong passwords
# Enable SSL connections
# Regular backups
```

## 🔄 Updates and Maintenance

### Application Updates

```bash
# Pull latest changes
git pull origin main

# Rebuild and restart
docker-compose -f docker-compose.prod.yml down
docker-compose -f docker-compose.prod.yml build
docker-compose -f docker-compose.prod.yml up -d

# Zero-downtime deployment
docker-compose -f docker-compose.prod.yml up -d --no-deps --build backend
```

### Database Backups

```bash
# Create backup script
#!/bin/bash
BACKUP_DIR="/backups"
DATE=$(date +%Y%m%d_%H%M%S)
docker-compose exec -T postgres pg_dump -U user leadmanagement > $BACKUP_DIR/backup_$DATE.sql

# Add to crontab for daily backups
0 2 * * * /path/to/backup-script.sh
```

### Monitoring Alerts

Set up monitoring alerts for:

- Service availability
- Database performance
- Disk space
- Memory usage
- Error rates

## 🆘 Troubleshooting

### Common Issues

1. **Services not starting**
```bash
# Check logs
docker-compose logs service-name

# Check resource usage
docker stats

# Restart services
docker-compose restart
```

2. **Database connection issues**
```bash
# Check database status
docker-compose exec postgres pg_isready

# Check connection string
echo $DATABASE_URL

# Test connection
docker-compose exec backend python -c "import asyncpg; print('DB OK')"
```

3. **Memory issues**
```bash
# Check memory usage
free -h
docker stats

# Increase swap if needed
sudo fallocate -l 2G /swapfile
sudo chmod 600 /swapfile
sudo mkswap /swapfile
sudo swapon /swapfile
```

### Performance Optimization

1. **Database optimization**
```sql
-- Add indexes
CREATE INDEX idx_leads_created_at ON leads(created_at);
CREATE INDEX idx_leads_status ON leads(status);
CREATE INDEX idx_appointments_start_time ON appointments(start_time);
```

2. **Redis optimization**
```bash
# Configure Redis for production
maxmemory 256mb
maxmemory-policy allkeys-lru
```

3. **Nginx optimization**
```nginx
# Enable gzip compression
gzip on;
gzip_types text/plain text/css application/json application/javascript;
```

## 📞 Support

For deployment issues:

1. Check the logs: `docker-compose logs -f`
2. Review configuration files
3. Check system resources
4. Consult the troubleshooting section
5. Create an issue in the repository

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [React Documentation](https://reactjs.org/docs/)
- [PostgreSQL Documentation](https://www.postgresql.org/docs/)
