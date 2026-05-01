# Video Retrieval Service

Provides access to transaction data and video clips for review and analysis.

## Endpoints

### GET /api/v1/transactions

Query transactions with flexible filtering and pagination.

**Query Parameters:**

- `store_id` (optional): Filter by store ID
- `register_id` (optional): Filter by register ID
- `terminal_id` (optional): Filter by terminal ID
- `event_type` (optional): Filter by event type
- `status` (optional): Filter by status
- `start_date` (optional): Start date for timestamp range
- `end_date` (optional): End date for timestamp range
- `page` (default: 1): Page number
- `page_size` (default: 10, max: 100): Results per page

**Example Request:**

```bash
curl "http://localhost:8002/api/v1/transactions?store_id=store_01&page=1&page_size=10" \
  -H "X-API-Key: dev-api-key-12345"
```

**Response:** (200 OK)

```json
{
  "transactions": [
    {
      "id": "550e8400-e29b-41d4-a716-446655440000",
      "transaction_id": "txn_123",
      "store_id": "store_01",
      "register_id": "reg_01",
      "terminal_id": "pos_03",
      "timestamp": "2026-04-27T10:32:15Z",
      "event_type": "line_void",
      "status": "completed",
      "metadata": {},
      "created_at": "2026-04-27T10:32:15Z",
      "updated_at": "2026-04-27T10:35:00Z"
    }
  ],
  "total": 100,
  "page": 1,
  "page_size": 10,
  "total_pages": 10
}
```

### GET /api/v1/videos/{transaction_id}

Retrieve video clip URL for a specific transaction.

**Example Request:**

```bash
curl "http://localhost:8002/api/v1/videos/txn_123" \
  -H "X-API-Key: dev-api-key-12345"
```

**Response:** (200 OK)

```json
{
  "transaction_id": "txn_123",
  "video_url": "https://storageaccount.blob.core.windows.net/video-clips/txn_123.mp4?sig=...",
  "expires_at": "2026-04-27T11:32:15Z",
  "clip_duration": 30,
  "timestamp": "2026-04-27T10:32:15Z"
}
```

### GET /health

Health check endpoint.

## Authentication

All endpoints require API key authentication via the `X-API-Key` header.

## Local Development

```bash
# Install dependencies
pip install -r requirements.txt

# Start service
uvicorn app.main:app --reload --port 8002
```

## Docker

```bash
# Build image
docker build -t video-retrieval-service .

# Run container
docker run -p 8002:8002 --env-file .env video-retrieval-service
```

## Environment Variables

See `.env.example` for required configuration.
