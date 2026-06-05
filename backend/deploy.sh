#!/usr/bin/env bash
# Silver Guardian Production Deployment Script
# Usage: ./deploy.sh [--ssl]
set -euo pipefail

RED='\033[0;31m'
GREEN='\033[0;32m'
NC='\033[0m'

echo -e "${GREEN}=== Silver Guardian Deployment ===${NC}"

# Check .env
if [ ! -f .env ]; then
    echo -e "${RED}ERROR: .env not found. Copy .env.example and fill in secrets.${NC}"
    exit 1
fi

# Validate required secrets
for var in REDIS_PASSWORD SILVERGUARDIAN_SECRET_KEY; do
    val=$(grep "^${var}=" .env | cut -d= -f2-)
    if [ -z "$val" ] || [ "$val" = "REPLACE_ME" ] || [ "$val" = "REPLACE_ME_WITH_TOKEN_URLSAFE_32" ]; then
        echo -e "${RED}ERROR: ${var} is not set or has placeholder value in .env${NC}"
        exit 1
    fi
done

# PostgreSQL requires POSTGRES_PASSWORD (skip if using SQLite)
db_url=$(grep "^SILVERGUARDIAN_DATABASE_URL=" .env | cut -d= -f2-)
if echo "$db_url" | grep -q "postgresql"; then
    val=$(grep "^POSTGRES_PASSWORD=" .env | cut -d= -f2-)
    if [ -z "$val" ] || [ "$val" = "REPLACE_ME" ]; then
        echo -e "${RED}ERROR: POSTGRES_PASSWORD is required when using PostgreSQL. Set it in .env${NC}"
        exit 1
    fi
fi

# Build and start
echo "Building images..."
docker compose -f docker-compose.prod.yml build --pull

echo "Starting services..."
docker compose -f docker-compose.prod.yml up -d

echo "Waiting for API to be healthy..."
for i in $(seq 1 30); do
    if curl -sf http://localhost:8000/health > /dev/null 2>&1; then
        echo -e "${GREEN}API is healthy${NC}"
        break
    fi
    sleep 2
done

echo -e "${GREEN}=== Deployment complete ===${NC}"
echo "Database tables auto-created on startup (create_all in lifespan)"
