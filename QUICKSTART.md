# 🚀 Quick Start Guide - AI Theft Detection System

Get the entire system running in **5 minutes**!

## Prerequisites

- Docker and Docker Compose installed
- 8GB RAM available
- Ports 5432, 8001, 8002 available

## Step 1: Clone and Navigate

```bash
cd /Users/debnathkundu/Downloads/QuyTech
```

## Step 2: Start All Services

```bash
cd infrastructure/docker
docker-compose up -d
```

This starts:

- PostgreSQL database (port 5432)
- POS Integration Service (port 8001)
- Video Retrieval Service (port 8002)
- Redis (port 6379)
- pgAdmin (port 5050)

## Step 3: Verify Services are Running

```bash
# Check all containers are up
docker-compose ps

# Check logs
docker-compose logs -f
```

Wait 30 seconds for database migrations to complete.

## Step 4: Test the APIs

### Test 1: Create a POS Transaction

```bash
curl -X POST http://localhost:8001/api/v1/pos/events \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "store_01",
    "terminal_id": "pos_03",
    "event_type": "line_void",
    "transaction_id": "txn_quickstart_001",
    "timestamp": "2026-05-01T10:30:00Z",
    "register_id": "reg_01"
  }'
```

**Expected Response:**

```json
{
  "status": "accepted",
  "event_id": "550e8400-...",
  "transaction_id": "txn_quickstart_001"
}
```

### Test 2: Query Transactions

```bash
curl "http://localhost:8002/api/v1/transactions?store_id=store_01&limit=10" \
  -H "X-API-Key: dev-api-key-12345"
```

**Expected Response:**

```json
{
  "transactions": [
    {
      "transaction_id": "txn_quickstart_001",
      "store_id": "store_01",
      ...
    }
  ],
  "total": 1,
  "page": 1,
  "page_size": 10,
  "total_pages": 1
}
```

### Test 3: Get Video for Transaction

```bash
curl "http://localhost:8002/api/v1/videos/txn_quickstart_001" \
  -H "X-API-Key: dev-api-key-12345"
```

**Expected Response:**

```json
{
  "transaction_id": "txn_quickstart_001",
  "video_url": "https://storageaccount.blob.core.windows.net/...",
  "expires_at": "2026-05-01T11:30:00Z"
}
```

## Step 5: Explore API Documentation

Open in your browser:

- **POS Service:** http://localhost:8001/docs
- **Video Service:** http://localhost:8002/docs

Interactive Swagger UI with all endpoints documented!

## Step 6: View Database (Optional)

Access pgAdmin at http://localhost:5050

**Credentials:**

- Email: admin@theftdetection.com
- Password: admin

**Connect to PostgreSQL:**

- Host: postgres
- Port: 5432
- Database: theft_detection
- Username: theft_user
- Password: theft_pass

## 🎉 Success!

You now have a running AI theft detection system with:

- ✅ POS transaction ingestion API
- ✅ Transaction query API with filters
- ✅ Video clip access API
- ✅ PostgreSQL database with migrations
- ✅ API documentation

## Next Steps

### For Junior Developers: Implement Event Service

```bash
# The Event Service template is ready for you!
cd services/event-service

# Read the implementation guide
cat README.md

# Follow TODOs in these files (in order):
# 1. app/schemas/event.py - Complete the schemas
# 2. app/api/v1/endpoints/events.py - Implement endpoints
# 3. app/main.py - Uncomment router import

# Test your implementation
cd ../../infrastructure/docker
docker-compose up -d event-service
curl http://localhost:8003/health
```

### For Production Deployment

```bash
# See Kubernetes deployment guide
cat infrastructure/kubernetes/README.md

# Build and push images to Azure Container Registry
# Deploy to AKS cluster
# Configure autoscaling
```

## Troubleshooting

### Services won't start

```bash
# View logs
docker-compose logs

# Rebuild
docker-compose down
docker-compose up -d --build
```

### Database errors

```bash
# Run migrations manually
docker-compose exec pos-integration-service alembic upgrade head

# Check database
docker-compose exec postgres psql -U theft_user -d theft_detection
```

### Reset everything

```bash
docker-compose down -v
docker-compose up -d
```

## Useful Commands

```bash
# Stop all services
docker-compose down

# View logs for specific service
docker-compose logs -f pos-integration-service

# Restart a service
docker-compose restart video-retrieval-service

# Access service shell
docker-compose exec pos-integration-service /bin/sh

# Check database
docker-compose exec postgres psql -U theft_user -d theft_detection -c "SELECT COUNT(*) FROM transactions;"
```

## 📚 Documentation

- [Main README](../../README.md) - Complete project overview
- [POS Service](../../services/pos-integration-service/README.md) - API details
- [Video Service](../../services/video-retrieval-service/README.md) - API details
- [Event Service Template](../../services/event-service/README.md) - Implementation guide
- [Docker Setup](../docker/README.md) - Docker Compose details
- [Kubernetes Guide](../kubernetes/README.md) - AKS deployment

## Need Help?

1. Check service health: `curl http://localhost:8001/health`
2. View logs: `docker-compose logs -f`
3. Review API docs: http://localhost:8001/docs
4. Check implemented services for reference patterns

Happy coding! 🚀
