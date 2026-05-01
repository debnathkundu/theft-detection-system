"""
Pydantic schemas for request/response validation.

These schemas define the structure of data coming in and going out
of the API endpoints, with automatic validation and documentation.
"""

from pydantic import BaseModel, Field, validator
from datetime import datetime
from typing import Optional, Dict, Any
from app.models.transaction import EventType, TransactionStatus


class POSEventRequest(BaseModel):
    """
    Request schema for receiving POS transaction events.
    
    Example:
        {
            "store_id": "store_01",
            "terminal_id": "pos_03",
            "event_type": "line_void",
            "transaction_id": "txn_123",
            "timestamp": "2026-04-27T10:32:15Z",
            "register_id": "reg_01",
            "metadata": {
                "amount": 25.50,
                "items_count": 3
            }
        }
    """
    
    store_id: str = Field(
        ...,
        description="Store identifier",
        example="store_01",
        min_length=1,
        max_length=100
    )
    
    terminal_id: str = Field(
        ...,
        description="POS terminal identifier",
        example="pos_03",
        min_length=1,
        max_length=100
    )
    
    event_type: EventType = Field(
        ...,
        description="Type of POS event",
        example="line_void"
    )
    
    transaction_id: str = Field(
        ...,
        description="Unique transaction identifier from POS",
        example="txn_123",
        min_length=1,
        max_length=255
    )
    
    timestamp: datetime = Field(
        ...,
        description="Transaction timestamp (ISO 8601 format)",
        example="2026-04-27T10:32:15Z"
    )
    
    register_id: Optional[str] = Field(
        None,
        description="Cash register identifier",
        example="reg_01",
        max_length=100
    )
    
    metadata: Optional[Dict[str, Any]] = Field(
        None,
        description="Additional transaction metadata",
        example={"amount": 25.50, "items_count": 3}
    )
    
    @validator('transaction_id')
    def validate_transaction_id(cls, v):
        """Ensure transaction_id is not empty after stripping."""
        if not v.strip():
            raise ValueError("transaction_id cannot be empty")
        return v.strip()
    
    @validator('timestamp')
    def validate_timestamp(cls, v):
        """Ensure timestamp is not in the future."""
        if v > datetime.utcnow():
            raise ValueError("timestamp cannot be in the future")
        return v
    
    class Config:
        json_schema_extra = {
            "example": {
                "store_id": "store_01",
                "terminal_id": "pos_03",
                "event_type": "line_void",
                "transaction_id": "txn_123",
                "timestamp": "2026-04-27T10:32:15Z",
                "register_id": "reg_01",
                "metadata": {
                    "amount": 25.50,
                    "items_count": 3,
                    "cashier_id": "emp_456"
                }
            }
        }


class POSEventResponse(BaseModel):
    """
    Response schema for POS event creation.
    
    Example:
        {
            "status": "accepted",
            "event_id": "evt_789",
            "transaction_id": "txn_123"
        }
    """
    
    status: str = Field(
        ...,
        description="Status of the request",
        example="accepted"
    )
    
    event_id: str = Field(
        ...,
        description="Internal event identifier (UUID)",
        example="evt_789"
    )
    
    transaction_id: str = Field(
        ...,
        description="Transaction identifier from request",
        example="txn_123"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "accepted",
                "event_id": "550e8400-e29b-41d4-a716-446655440000",
                "transaction_id": "txn_123"
            }
        }


class TransactionResponse(BaseModel):
    """
    Response schema for transaction details.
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
