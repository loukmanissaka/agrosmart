
# Deployment Guide

## Production Deployment

### Prerequisites

- Ubuntu 20.04+ server
- Docker & Docker Compose installed
- Domain name configured
- SSL certificate (Let's Encrypt recommended)

### Step 1: Server Setup

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Docker
curl -fsSL https://get.docker.com -o get-docker.sh
sudo sh get-docker.sh

# Install Docker Compose
sudo curl -L "https://github.com/docker/compose/releases/latest/download/docker-compose-$(uname -s)-$(uname -m)" -o /usr/local/bin/docker-compose
sudo chmod +x /usr/local/bin/docker-compose
```

### Step 2: Clone and Configure

```bash
# Clone repository
git clone https://github.com/your-org/agrismart-africa.git
cd agrismart-africa

# Generate secure secrets
openssl rand -base64 32  # For SECRET_KEY
openssl rand -base64 32  # For POSTGRES_PASSWORD

# Create production .env
cat > .env << EOF
POSTGRES_PASSWORD=<generated-password>
SECRET_KEY=<generated-secret>
DATABASE_URL=postgresql://agrismart_user:<password>@postgres:5432/agrismart_db
ENVIRONMENT=production
DEBUG=False
ALLOWED_ORIGINS=https://yourdomain.com
EOF
```

### Step 3: SSL Configuration

```bash
# Install Certbot
sudo apt install certbot python3-certbot-nginx

# Obtain SSL certificate
sudo certbot certonly --standalone -d yourdomain.com

# Update nginx/nginx.conf with SSL paths
```

### Step 4: Deploy

```bash
# Build and start
docker-compose -f docker-compose.prod.yml up -d

# Run migrations
docker-compose exec api alembic upgrade head

# Create admin
docker-compose exec api python scripts/create_admin.py
```

### Step 5: Monitoring

```bash
# View logs
docker-compose logs -f

# Check health
curl https://yourdomain.com/health
```

## Backup Strategy

### Database Backup

```bash
# Create backup script
cat > backup.sh << 'EOF'
#!/bin/bash
DATE=$(date +%Y%m%d_%H%M%S)
docker-compose exec -T postgres pg_dump -U agrismart_user agrismart_db > backup_$DATE.sql
gzip backup_$DATE.sql
EOF

chmod +x backup.sh

# Add to crontab (daily at 2 AM)
0 2 * * * /path/to/backup.sh
```

## Scaling

### Horizontal Scaling

```bash
# Scale API instances
docker-compose up -d --scale api=3

# Update nginx to load balance
```

### Database Optimization

```sql
-- Create additional indexes
CREATE INDEX idx_pois_created_at ON pois(created_at);
CREATE INDEX idx_weather_recorded_at ON weather_data(recorded_at);

-- Vacuum and analyze
VACUUM ANALYZE;
```