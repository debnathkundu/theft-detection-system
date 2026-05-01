"""
Events Endpoint - TEMPLATE

TODO for Junior Developer:
This is the MAIN IMPLEMENTATION FILE. You need to implement 3 endpoints here.
Follow the TODOs step by step. Don't rush - take time to understand each part.

Before you start:
1. Make sure you've reviewed app/models/event.py (database model)
2. Complete app/schemas/event.py (request/response schemas)
3. Study the implemented services (POS Integration, Video Retrieval) for reference

What you're implementing:
- GET /api/v1/events - List all events with filters and pagination
- GET /api/v1/events/{event_id} - Get single event details
- POST /api/v1/events/{event_id}/review - Review an event (approve/reject)
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../../..')))

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import datetime
from typing import Optional

# TODO: Import your schemas from app.schemas.event
# from app.schemas.event import EventResponse, EventListResponse, EventReviewRequest, EventReviewResponse
from app.models.event import Event, EventType, ReviewStatus
from shared.database.base import get_db
from shared.utils.logger import get_logger
from shared.auth.api_key import verify_api_key

# Initialize router
router = APIRouter()

# Initialize logger
logger = get_logger(__name__, service_name="event-service")


# ====================================================================================
# TODO 1: Implement GET /api/v1/events endpoint
# ====================================================================================

@router.get(
    "/events",
    # TODO: Add response_model=EventListResponse (after implementing schema)
    summary="List All Events",
    description="Retrieve list of AI-detected events with filtering and pagination",
    # TODO: Add dependencies=[Depends(verify_api_key)] for authentication
)
async def list_events(
    # TODO: Add query parameters for filtering:
    # - event_type: Optional[EventType] = Query(None, description="Filter by event type")
    # - review_status: Optional[ReviewStatus] = Query(None, description="Filter by review status")
    # - start_date: Optional[datetime] = Query(None, description="Events after this date")
    # - end_date: Optional[datetime] = Query(None, description="Events before this date")
    # - page: int = Query(1, ge=1, description="Page number")
    # - page_size: int = Query(10, ge=1, le=100, description="Results per page")
    db: AsyncSession = Depends(get_db)
):
    """
    List all events with optional filtering and pagination.
    
    TODO: Implement this endpoint following these steps:
    
    Step 1: Build query with filters
    --------------------------------
    Hint: Look at transactions.py in video-retrieval-service for reference.
    
    ```python
    conditions = []
    
    if event_type:
        conditions.append(Event.event_type == event_type)
    
    if review_status:
        conditions.append(Event.review_status == review_status)
    
    # TODO: Add more filters (start_date, end_date)
    ```
    
    Step 2: Count total records
    ---------------------------
    ```python
    count_query = select(func.count()).select_from(Event)
    if conditions:
        count_query = count_query.where(and_(*conditions))
    
    total_result = await db.execute(count_query)
    total = total_result.scalar()
    ```
    
    Step 3: Query events with pagination
    -----------------------------------
    ```python
    offset = (page - 1) * page_size
    total_pages = (total + page_size - 1) // page_size if total > 0 else 0
    
    query = select(Event)
    if conditions:
        query = query.where(and_(*conditions))
    
    query = query.order_by(Event.start_time.desc()).offset(offset).limit(page_size)
    
    result = await db.execute(query)
    events = result.scalars().all()
    ```
    
    Step 4: Convert to response models
    ----------------------------------
    ```python
    event_responses = [
        EventResponse(
            id=str(e.id),
            event_id=e.event_id,
            # TODO: Add all other fields
        )
        for e in events
    ]
    ```
    
    Step 5: Return paginated response
    ---------------------------------
    ```python
    return EventListResponse(
        events=event_responses,
        total=total,
        page=page,
        page_size=page_size,
        total_pages=total_pages
    )
    ```
    """
    
    # TODO: Implement the endpoint logic here
    # Follow the 5 steps above
    
    # Temporary placeholder - remove this when you implement:
    return {
        "message": "TODO: Implement list_events endpoint",
        "hint": "Follow the steps in the docstring above"
    }


# ====================================================================================
# TODO 2: Implement GET /api/v1/events/{event_id} endpoint
# ====================================================================================

@router.get(
    "/events/{event_id}",
    # TODO: Add response_model=EventResponse (after implementing schema)
    summary="Get Event by ID",
    description="Retrieve detailed information for a specific event",
    # TODO: Add dependencies=[Depends(verify_api_key)]
)
async def get_event(
    event_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Get detailed event information by event ID.
    
    TODO: Implement this endpoint following these steps:
    
    Step 1: Query the database
    --------------------------
    ```python
    query = select(Event).where(Event.event_id == event_id)
    result = await db.execute(query)
    event = result.scalar_one_or_none()
    ```
    
    Step 2: Check if event exists
    ----------------------------
    ```python
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event '{event_id}' not found"
        )
    ```
    
    Step 3: Return event response
    -----------------------------
    ```python
    return EventResponse(
        id=str(event.id),
        event_id=event.event_id,
        transaction_id=event.transaction_id,
        # TODO: Add all fields from Event model
    )
    ```
    """
    
    # TODO: Implement the endpoint logic here
    # This one is simpler - just query by event_id and return
    
    # Temporary placeholder:
    return {
        "message": "TODO: Implement get_event endpoint",
        "event_id": event_id,
        "hint": "Query Event by event_id, check if exists, return EventResponse"
    }


# ====================================================================================
# TODO 3: Implement POST /api/v1/events/{event_id}/review endpoint
# ====================================================================================

@router.post(
    "/events/{event_id}/review",
    # TODO: Add response_model=EventReviewResponse (after implementing schema)
    status_code=status.HTTP_200_OK,
    summary="Review Event",
    description="Mark event as valid or false positive",
    # TODO: Add dependencies=[Depends(verify_api_key)]
)
async def review_event(
    event_id: str,
    # TODO: Uncomment this after implementing EventReviewRequest schema:
    # review: EventReviewRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    Review an event - mark it as valid theft or false positive.
    
    TODO: Implement this endpoint following these steps:
    
    Step 1: Find the event
    ----------------------
    ```python
    query = select(Event).where(Event.event_id == event_id)
    result = await db.execute(query)
    event = result.scalar_one_or_none()
    
    if not event:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Event '{event_id}' not found"
        )
    ```
    
    Step 2: Update event with review data
    -------------------------------------
    ```python
    event.review_status = review.review_status
    event.reviewed_by = review.reviewed_by
    event.reviewed_at = datetime.utcnow()
    
    # If notes provided, add to metadata
    if review.notes:
        if event.metadata is None:
            event.metadata = {}
        event.metadata['review_notes'] = review.notes
    ```
    
    Step 3: Save to database
    -----------------------
    ```python
    await db.commit()
    await db.refresh(event)
    ```
    
    Step 4: Log the action
    ---------------------
    ```python
    logger.info(
        f"Event {event_id} reviewed as {review.review_status}",
        extra={"extra_fields": {
            "event_id": event_id,
            "review_status": review.review_status.value,
            "reviewed_by": review.reviewed_by
        }}
    )
    ```
    
    Step 5: Return success response
    ------------------------------
    ```python
    return EventReviewResponse(
        status="reviewed",
        event_id=event_id,
        review_status=event.review_status
    )
    ```
    """
    
    # TODO: Implement the endpoint logic here
    # This is a POST endpoint that updates the database
    
    # Temporary placeholder:
    return {
        "message": "TODO: Implement review_event endpoint",
        "event_id": event_id,
        "hint": "Find event, update review_status and reviewed_by, commit to DB"
    }


# ====================================================================================
# BONUS TODO (Optional): Add more endpoints
# ====================================================================================

# TODO (Optional): Implement GET /api/v1/events/stats endpoint
# This could return statistics like:
# - Total events by type
# - Total pending reviews
# - False positive rate
# etc.

"""
When you're done implementing:
1. Uncomment the router import in app/main.py
2. Test each endpoint with curl or Postman
3. Check the logs to see if your logging works
4. Try the Swagger UI at http://localhost:8003/docs

Good luck! Remember to look at the fully implemented services for reference.
"""
