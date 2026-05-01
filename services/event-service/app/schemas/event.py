"""
Pydantic schemas for Event Service.

TODO for Junior Developer:
This is the MAIN FILE you need to complete. Follow the TODOs step by step.

What are Pydantic schemas?
- They define the structure of request/response data
- They automatically validate data (type checking, required fields, etc.)
- They generate API documentation

You need to implement 3 schemas:
1. EventResponse - for returning event data (GET endpoints)
2. EventListResponse - for paginated list of events
3. EventReviewRequest - for reviewing events (POST endpoint)
"""

from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, Dict, Any, List
from app.models.event import EventType, ReviewStatus


class EventResponse(BaseModel):
    """
    Response schema for event details.
    
    TODO: Complete this schema by filling in the missing fields.
    Look at app/models/event.py to see what fields Event model has.
    
    Hint: You need fields like:
    - id (str)
    - event_id (str)
    - transaction_id (Optional[str])
    - event_type (EventType)
    - detection_confidence (float)
    - etc.
    
    Example when complete:
        {
            "id": "uuid",
            "event_id": "evt_123",
            "transaction_id": "txn_456",
            "event_type": "pocketing_cash",
            "detection_confidence": 0.95,
            ...
        }
    """
    
    # TODO: Add all fields from Event model
    # Start with these:
    id: str
    event_id: str
    transaction_id: Optional[str]
    event_type: EventType
    
    # TODO: Add remaining fields:
    # - detection_confidence
    # - video_clip_url
    # - start_time
    # - end_time
    # - review_status
    # - reviewed_by
    # - reviewed_at
    # - metadata
    # - created_at
    # - updated_at
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "event_id": "evt_123",
                "transaction_id": "txn_456",
                "event_type": "pocketing_cash",
                "detection_confidence": 0.95,
                "review_status": "pending",
                # TODO: Add more fields to example
            }
        }


class EventListResponse(BaseModel):
    """
    Paginated response for event listing.
    
    TODO: Complete this schema - it should look similar to TransactionListResponse
    in video-retrieval-service. Check that file for reference!
    
    Hint: You need:
    - events: List[EventResponse]
    - total: int
    - page: int
    - page_size: int
    - total_pages: int
    """
    
    # TODO: Add fields here
    pass


class EventReviewRequest(BaseModel):
    """
    Request schema for reviewing an event.
    
    TODO: Complete this schema. What data do we need when someone reviews an event?
    
    Hint: When reviewing, we need to know:
    - Is it valid or false positive? (review_status)
    - Who is reviewing it? (reviewed_by)
    - Any comments? (notes)
    
    Example:
        {
            "review_status": "valid",
            "reviewed_by": "admin_user",
            "notes": "Confirmed theft - cash taken"
        }
    """
    
    # TODO: Add fields for review request
    # Start with these:
    review_status: ReviewStatus = Field(
        ...,
        description="Review decision: valid or false_positive"
    )
    
    # TODO: Add:
    # - reviewed_by: str
    # - notes: Optional[str] (optional comment)
    
    @validator('review_status')
    def validate_review_status(cls, v):
        """
        TODO: Add validation - review_status should only be 'valid' or 'false_positive'.
        We don't allow 'pending' or 'under_review' in review requests.
        
        Hint: Raise ValueError if status is not valid or false_positive
        """
        # TODO: Implement validation
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "review_status": "valid",
                "reviewed_by": "admin_user",
                "notes": "Confirmed - cashier pocketed cash from transaction txn_456"
            }
        }


class EventReviewResponse(BaseModel):
    """
    Response after reviewing an event.
    
    TODO: Simple response - just confirm the review was successful.
    
    Hint: Include:
    - status: str (e.g., "reviewed")
    - event_id: str
    - review_status: ReviewStatus (what it was marked as)
    """
    
    # TODO: Add fields
    pass
