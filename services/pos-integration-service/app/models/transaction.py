"""
Transaction database model for POS Integration Service.

Stores all transaction events received from POS systems.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')))

from sqlalchemy import Column, String, Enum as SQLEnum, Index
from sqlalchemy.dialects.postgresql import TIMESTAMP, JSONB
from sqlalchemy.sql import func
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
    Transaction model representing POS events.
    
    Attributes:
        transaction_id (str): Unique identifier from POS system
        store_id (str): Store identifier
        register_id (str): Cash register identifier
        terminal_id (str): POS terminal identifier
        timestamp (datetime): Transaction timestamp from POS
        event_type (EventType): Type of transaction event
        status (TransactionStatus): Processing status
        metadata (dict): Additional transaction data (JSONB)
    """
    
    __tablename__ = "transactions"
    
    transaction_id = Column(
        String(255),
        nullable=False,
        index=True,
        unique=True,
        comment="POS transaction identifier"
    )
    
    store_id = Column(
        String(100),
        nullable=False,
        index=True,
        comment="Store identifier"
    )
    
    register_id = Column(
        String(100),
        nullable=True,
        index=True,
        comment="Cash register identifier"
    )
    
    terminal_id = Column(
        String(100),
        nullable=False,
        comment="POS terminal identifier"
    )
    
    timestamp = Column(
        TIMESTAMP(timezone=True),
        nullable=False,
        index=True,
        comment="Transaction timestamp from POS"
    )
    
    event_type = Column(
        SQLEnum(EventType),
        nullable=False,
        default=EventType.NORMAL,
        comment="Type of transaction event"
    )
    
    status = Column(
        SQLEnum(TransactionStatus),
        nullable=False,
        default=TransactionStatus.PENDING,
        index=True,
        comment="Processing status"
    )
    
    metadata = Column(
        JSONB,
        nullable=True,
        comment="Additional transaction data in JSON format"
    )
    
    # Composite indexes for common queries
    __table_args__ = (
        Index('idx_store_timestamp', 'store_id', 'timestamp'),
        Index('idx_register_timestamp', 'register_id', 'timestamp'),
        Index('idx_status_timestamp', 'status', 'timestamp'),
    )
    
    def __repr__(self):
        return f"<Transaction(transaction_id={self.transaction_id}, store_id={self.store_id})>"
