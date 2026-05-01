"""
Transaction database model for Video Retrieval Service.

Reuses the same model structure as POS Integration Service.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')))

from sqlalchemy import Column, String, Enum as SQLEnum, Index
from sqlalchemy.dialects.postgresql import TIMESTAMP, JSONB
import enum

from shared.models.base import BaseModel


class EventType(str, enum.Enum):
    """Types of POS events."""
    NORMAL = "normal"
    VOID = "void"
    DISCOUNT = "discount"
    LINE_VOID = "line_void"
    MANUAL_DISCOUNT = "manual_discount"
    NO_SALE = "no_sale"


class TransactionStatus(str, enum.Enum):
    """Transaction processing status."""
    PENDING = "pending"
    PROCESSED = "processed"
    COMPLETED = "completed"
    FAILED = "failed"


class Transaction(BaseModel):
    """
    Transaction model - read-only for Video Retrieval Service.
    """
    
    __tablename__ = "transactions"
    
    transaction_id = Column(String(255), nullable=False, index=True)
    store_id = Column(String(100), nullable=False, index=True)
    register_id = Column(String(100), nullable=True, index=True)
    terminal_id = Column(String(100), nullable=False)
    timestamp = Column(TIMESTAMP(timezone=True), nullable=False, index=True)
    event_type = Column(SQLEnum(EventType), nullable=False)
    status = Column(SQLEnum(TransactionStatus), nullable=False, index=True)
    metadata = Column(JSONB, nullable=True)
    
    __table_args__ = (
        Index('idx_store_timestamp', 'store_id', 'timestamp'),
        Index('idx_register_timestamp', 'register_id', 'timestamp'),
        Index('idx_status_timestamp', 'status', 'timestamp'),
    )
