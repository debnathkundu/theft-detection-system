# AI Theft Detection System - Microservices Template

A production-ready microservices architecture for AI-powered cashier theft detection using computer vision and POS system integration.

## 🏗️ Architecture Overview

This system uses a microservices architecture with:

- **FastAPI** for high-performance async REST APIs
- **PostgreSQL** for transactional data storage
- **Docker** for containerization
- **Kubernetes (AKS)** for orchestration
- **Azure Blob Storage** for video clips

## 📁 Project Structure

```
theft-detection-system/
├── services/
│   ├── pos-integration-service/      ✅ FULLY IMPLEMENTED
│   ├── video-retrieval-service/      ✅ FULLY IMPLEMENTED
│   ├── event-service/                📝 TEMPLATE (extend me!)
│   ├── clip-extraction-service/      📝 TEMPLATE (extend me!)
│   └── admin-service/                📝 TEMPLATE (extend me!)
├── shared/                           ✅ Reusable libraries
│   ├── database/
│   ├── models/
│   ├── auth/
│   └── utils/
├── infrastructure/                   ✅ Deployment configs
│   ├── docker/
│   └── kubernetes/
└── tests/                            ✅ Integration tests
```

## 🚀 Quick Start

### Prerequisites

- Docker & Docker Compose
- Python 3.11+
- PostgreSQL 15+ (or use Docker)

### 1. Start Local Development Environment

```bash
# Clone and navigate to project
cd infrastructure/docker

# Start all services
docker-compose up -d

# Check service health
docker-compose ps

# View logs
docker-compose logs -f pos-integration-service
```

### 2. Run Database Migrations

```bash
# Run migrations for POS service
docker-compose exec pos-integration-service alembic upgrade head

# Verify database
docker-compose exec postgres psql -U theft_user -d theft_detection -c "\dt"
```

### 3. Test the APIs

#### POS Integration Service (Port 8001)

```bash
# Health check
curl http://localhost:8001/health

# Create a POS transaction event
curl -X POST http://localhost:8001/api/v1/pos/events \
  -H "Content-Type: application/json" \
  -d '{
    "store_id": "store_01",
    "terminal_id": "pos_03",
    "event_type": "line_void",
    "transaction_id": "txn_123",
    "timestamp": "2026-05-01T10:32:15Z"
  }'

# Expected Response:
# {
#   "status": "accepted",
#   "event_id": "evt_abc123"
# }
```

#### Video Retrieval Service (Port 8002)

```bash
# Query transactions with filters
curl "http://localhost:8002/api/v1/transactions?store_id=store_01&limit=10" \
  -H "X-API-Key: dev-api-key-12345"

# Get video by transaction ID
curl "http://localhost:8002/api/v1/videos/txn_123" \
  -H "X-API-Key: dev-api-key-12345"
```

### 4. Access API Documentation

- **POS Service Swagger UI**: http://localhost:8001/docs
- **Video Service Swagger UI**: http://localhost:8002/docs

## 🎓 For Junior Developers: Extending the System

### Implementing a New Endpoint (Example: Event Service)

1. **Copy a template service**

```bash
cd services/event-service
```

2. **Follow TODO comments in the code**

```python
# services/event-service/app/api/v1/endpoints/events.py
# TODO: Implement GET /api/v1/events endpoint
# 1. Define Pydantic response schema
# 2. Query database using SQLAlchemy
# 3. Apply pagination (limit, offset)
# 4. Return results
```

3. **Implement your endpoint**

```python
@router.get("/events", response_model=List[EventResponse])
async def list_events(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    # Your implementation here
    query = select(Event).offset(skip).limit(limit)
    result = await db.execute(query)
    events = result.scalars().all()
    return events
```

4. **Test locally**

```bash
docker-compose up -d event-service
curl http://localhost:8003/api/v1/events
```

5. **Run tests**

```bash
docker-compose exec event-service pytest tests/
```

## 📊 Database Schema

### Transactions Table

| Column         | Type      | Description                       |
| -------------- | --------- | --------------------------------- |
| id             | UUID      | Primary key                       |
| transaction_id | VARCHAR   | POS transaction identifier        |
| store_id       | VARCHAR   | Store identifier                  |
| register_id    | VARCHAR   | Cash register identifier          |
| terminal_id    | VARCHAR   | POS terminal identifier           |
| timestamp      | TIMESTAMP | Transaction timestamp             |
| event_type     | ENUM      | normal, void, discount, line_void |
| status         | ENUM      | pending, processed, completed     |
| metadata       | JSONB     | Additional transaction data       |

### Events Table

| Column               | Type    | Description                             |
| -------------------- | ------- | --------------------------------------- |
| id                   | UUID    | Primary key                             |
| event_id             | VARCHAR | Unique event identifier                 |
| transaction_id       | VARCHAR | Foreign key to transactions             |
| event_type           | ENUM    | pocketing_cash, till_theft, ai_detected |
| detection_confidence | FLOAT   | AI confidence score (0-1)               |
| video_clip_url       | TEXT    | URL to video evidence                   |
| review_status        | ENUM    | pending, valid, false_positive          |

See full schema in: `infrastructure/database/schema.sql`

## 🔐 Authentication

### Service-to-Service (API Key)

```bash
# Add API key to request header
curl -H "X-API-Key: your-api-key" http://localhost:8002/api/v1/transactions
```

### User Authentication (JWT)

```bash
# Login to get JWT token (when admin-service is implemented)
curl -X POST http://localhost:8005/api/v1/auth/login \
  -d '{"username":"admin","password":"secure"}'

# Use token in requests
curl -H "Authorization: Bearer <token>" http://localhost:8005/api/v1/admin/dashboard
```

## 🧪 Testing

### Run Unit Tests

```bash
# Test specific service
docker-compose exec pos-integration-service pytest tests/unit/

# Test all services
docker-compose exec pos-integration-service pytest tests/
```

### Run Integration Tests

```bash
cd tests/integration
pytest test_pos_to_video_flow.py -v
```

## 🚢 Deployment

### Deploy to Azure Kubernetes Service (AKS)

1. **Build and push Docker images**

```bash
# Build images
docker build -t acr.azurecr.io/pos-integration-service:v1.0 services/pos-integration-service/
docker build -t acr.azurecr.io/video-retrieval-service:v1.0 services/video-retrieval-service/

# Push to Azure Container Registry
docker push acr.azurecr.io/pos-integration-service:v1.0
docker push acr.azurecr.io/video-retrieval-service:v1.0
```

2. **Deploy to Kubernetes**

```bash
# Apply configurations
kubectl apply -f infrastructure/kubernetes/base/

# Check deployment status
kubectl get pods -n theft-detection

# View service logs
kubectl logs -f deployment/pos-integration-service -n theft-detection
```

3. **Configure API Gateway**

```bash
# Deploy Kong API Gateway
kubectl apply -f infrastructure/kubernetes/api-gateway/

# Configure routes
kubectl apply -f infrastructure/kubernetes/api-gateway/routes.yaml
```

## 📝 Environment Variables

Create `.env` file in each service directory:

```env
# Database
DATABASE_URL=postgresql+asyncpg://user:password@postgres:5432/theft_detection

# Authentication
JWT_SECRET_KEY=your-secret-key-change-in-production
API_KEY_SALT=your-api-key-salt

# Azure Storage
AZURE_STORAGE_CONNECTION_STRING=DefaultEndpointsProtocol=https;...
AZURE_STORAGE_CONTAINER_NAME=video-clips

# Service Configuration
SERVICE_NAME=pos-integration-service
LOG_LEVEL=INFO
```

## 🔧 Development Tools

### Database Migrations (Alembic)

```bash
# Create new migration
alembic revision --autogenerate -m "Add new table"

# Apply migrations
alembic upgrade head

# Rollback
alembic downgrade -1
```

### Code Formatting

```bash
# Format code with black
black services/pos-integration-service/app/

# Lint with flake8
flake8 services/pos-integration-service/app/

# Type checking with mypy
mypy services/pos-integration-service/app/
```

## 📚 Additional Resources

- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [SQLAlchemy Async](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html)
- [Alembic Migrations](https://alembic.sqlalchemy.org/en/latest/)
- [Azure Kubernetes Service](https://learn.microsoft.com/en-us/azure/aks/)

## 🤝 Contributing

1. Create a feature branch: `git checkout -b feature/new-endpoint`
2. Implement your changes following the template pattern
3. Write tests for new functionality
4. Run tests: `pytest tests/`
5. Submit pull request

## 📞 Support

For questions or issues:

- Check the `/docs` endpoint for each service (Swagger UI)
- Review TODO comments in template services
- See implementation examples in `pos-integration-service` and `video-retrieval-service`

## 📄 License

Proprietary - QuyTech 2026

---

**Status Legend:**

- ✅ Fully Implemented - Production ready
- 📝 Template - Follow TODOs to implement
- 🚧 In Progress - Under development
