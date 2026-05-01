"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel, Field
from datetime import datetime
from typing import Optional, Dict, Any, List
from app.models.transaction import EventType, TransactionStatus


class TransactionResponse(BaseModel):
    """
    Response schema for transaction details.
    
    Example:
        {
            "id": "550e8400-e29b-41d4-a716-446655440000",
            "transaction_id": "txn_123",
            "store_id": "store_01",
            "register_id": "reg_01",
            "terminal_id": "pos_03",
            "timestamp": "2026-04-27T10:32:15Z",
            "event_type": "line_void",
            "status": "completed",
            "metadata": {"amount": 25.50}
        }
    """
    
    id: str
    transaction_id: str
    store_id: str
    register_id: Optional[str]
    terminal_id: str
    timestamp: datetime
    event_type: EventType
    status: TransactionStatus
    metadata: Optional[Dict[str, Any]]
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True
        json_schema_extra = {
            "example": {
                "id": "550e8400-e29b-41d4-a716-446655440000",
                "transaction_id": "txn_123",
                "store_id": "store_01",
                "register_id": "reg_01",
                "terminal_id": "pos_03",
                "timestamp": "2026-04-27T10:32:15Z",
                "event_type": "line_void",
                "status": "completed",
                "metadata": {"amount": 25.50, "items_count": 3},
                "created_at": "2026-04-27T10:32:15Z",
                "updated_at": "2026-04-27T10:35:00Z"
            }
        }


class VideoClipResponse(BaseModel):
    """
    Response schema for video clip access.
    
    Example:
        {
            "transaction_id": "txn_123",
            "video_url": "https://storage.azure.com/...",
            "expires_at": "2026-04-27T11:32:15Z",
            "clip_duration": 30,
            "timestamp": "2026-04-27T10:32:15Z"
        }
    """
    
    transaction_id: str = Field(..., description="POS transaction identifier")
    video_url: str = Field(..., description="Pre-signed URL to video clip")
    expires_at: datetime = Field(..., description="URL expiration timestamp")
    clip_duration: Optional[int] = Field(None, description="Video duration in seconds")
    timestamp: datetime = Field(..., description="Transaction timestamp")
    
    class Config:
        json_schema_extra = {
            "example": {
                "transaction_id": "txn_123",
                "video_url": "https://storageaccount.blob.core.windows.net/video-clips/txn_123.mp4?sig=...",
                "expires_at": "2026-04-27T11:32:15Z",
                "clip_duration": 30,
                "timestamp": "2026-04-27T10:32:15Z"
            }
        }


class TransactionListResponse(BaseModel):
    """
    Paginated response for transaction listing.
    """
    
    transactions: List[TransactionResponse]
    total: int
    page: int
    page_size: int
    total_pages: int
