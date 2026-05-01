# POS Integration Service

Receives and processes POS transaction events for AI theft detection.

## Endpoints

### POST /api/v1/pos/events

Receive POS transaction events from external systems.

**Request Body:**

```json
{
  "store_id": "store_01",
  "terminal_id": "pos_03",
  "event_type": "line_void",
  "transaction_id": "txn_123",
  "timestamp": "2026-04-27T10:32:15Z",
  "register_id": "reg_01",
  "metadata": {
    "amount": 25.5,
    "items_count": 3
  }
}
```

**Response:** (201 Created)

```json
{
  "status": "accepted",
  "event_id": "550e8400-e29b-41d4-a716-446655440000",
  "transaction_id": "txn_123"
}
```

### GET /api/v1/pos/events/{transaction_id}

Retrieve transaction details by transaction ID.

### GET /health

Health check endpoint.

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run migrations
alembic upgrade head

# Start service
uvicorn app.main:app --reload --port 8001
```

## Docker

```bash
# Build image
docker build -t pos-integration-service .

# Run container
docker run -p 8001:8001 --env-file .env pos-integration-service
```

## Environment Variables

See `.env.example` for required configuration.
