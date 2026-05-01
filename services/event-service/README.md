# Event Service Template

## 📝 TEMPLATE SERVICE - Follow TODOs to implement

This is a template service that shows you how to create new endpoints.
Follow the numbered TODOs in the code to implement the Event Service.

## What This Service Does

The Event Service manages AI-detected theft events:

- List all detected events (suspicious activities)
- Get detailed event information
- Review/approve events (mark as valid or false positive)
- Update event status

## Implementation Guide for Junior Developers

### Step 1: Understand the Endpoints

You need to implement these 3 endpoints:

1. **GET /api/v1/events** - List all events with pagination
2. **GET /api/v1/events/{event_id}** - Get detailed event info
3. **POST /api/v1/events/{event_id}/review** - Review event (approve/reject)

### Step 2: Follow the TODOs

Open each file and look for `# TODO:` comments. They guide you step-by-step.

Files to implement (in order):

1. `app/models/event.py` - Database model (mostly done, review it)
2. `app/schemas/event.py` - Request/response models (fill in TODOs)
3. `app/api/v1/endpoints/events.py` - Endpoint logic (main implementation)

### Step 3: Copy from Examples

Look at the fully implemented services for reference:

- **POS Integration Service** - Shows how to create POST endpoint
- **Video Retrieval Service** - Shows how to query database with filters

### Step 4: Test Your Code

```bash
# Start service
cd infrastructure/docker
docker-compose up -d event-service

# Test endpoint
curl http://localhost:8003/api/v1/events

# View logs
docker-compose logs -f event-service
```

### Step 5: Common Patterns

#### Query with filters:

```python
query = select(Event)
if event_type:
    query = query.where(Event.event_type == event_type)
if status:
    query = query.where(Event.review_status == status)
result = await db.execute(query)
events = result.scalars().all()
```

#### Return paginated response:

```python
from shared.utils.response import paginated_response
return paginated_response(items, total, page, page_size)
```

#### Handle errors:

```python
from fastapi import HTTPException, status
if not event:
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Event not found"
    )
```

## Environment Variables

Copy `.env.example` to `.env` and configure:

- DATABASE_URL
- SERVICE_NAME=event-service
- PORT=8003

## API Documentation

Once implemented, visit http://localhost:8003/docs for Swagger UI.

## Need Help?

1. Check the implemented services (POS Integration, Video Retrieval)
2. Review shared libraries in `/shared/`
3. Read FastAPI documentation: https://fastapi.tiangolo.com/
4. Test with curl or Postman
