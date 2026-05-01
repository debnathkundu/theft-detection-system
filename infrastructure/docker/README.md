# Docker Compose for AI Theft Detection System

This Docker Compose configuration sets up the entire local development environment.

## Services

- **postgres**: PostgreSQL 15 database
- **pos-integration-service**: Receives POS transaction events (Port 8001)
- **video-retrieval-service**: Provides transaction data and video access (Port 8002)
- **redis**: Redis for caching and message queue (Port 6379)
- **pgadmin**: Database management UI (Port 5050)

## Quick Start

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f

# Stop all services
docker-compose down

# Rebuild and restart
docker-compose up -d --build
```

## Access Points

- **POS Integration API**: http://localhost:8001/docs
- **Video Retrieval API**: http://localhost:8002/docs
- **pgAdmin**: http://localhost:5050 (admin@theftdetection.com / admin)
- **PostgreSQL**: localhost:5432 (theft_user / theft_pass)
- **Redis**: localhost:6379

## Database Setup

Migrations run automatically when pos-integration-service starts.

To run migrations manually:

```bash
docker-compose exec pos-integration-service alembic upgrade head
```

## Testing

```bash
# Test POS Integration Service
curl -X POST http://localhost:8001/api/v1/pos/events \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "store_01",
    "terminal_id": "pos_03",
    "event_type": "line_void",
    "transaction_id": "txn_test_001",
    "timestamp": "2026-05-01T10:30:00Z"
  }'

# Test Video Retrieval Service
curl "http://localhost:8002/api/v1/transactions?store_id=store_01&limit=10" \
  -H "X-API-Key: dev-api-key-12345"
```

## Troubleshooting

### Services won't start

```bash
# Check logs
docker-compose logs

# Rebuild containers
docker-compose down
docker-compose up -d --build
```

### Database connection errors

```bash
# Check if postgres is healthy
docker-compose ps

# Connect to database
docker-compose exec postgres psql -U theft_user -d theft_detection
```

### Reset everything

```bash
# Stop and remove all containers, volumes
docker-compose down -v

# Start fresh
docker-compose up -d
```
