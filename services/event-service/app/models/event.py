"""
Event database model - AI-detected theft events.

TODO for Junior Developer:
1. READ this file carefully - understand the Event model structure
2. Note the fields: event_id, transaction_id, event_type, detection_confidence, etc.
3. This model is MOSTLY COMPLETE - you may need to adjust fields based on requirements
4. Pay attention to the enums (EventType, ReviewStatus) - you'll use these in schemas

Key Concepts:
- Each Event represents a suspicious activity detected by AI
- Events are linked to Transactions via transaction_id
- Events have review_status (pending, valid, false_positive)
- detection_confidence stores AI confidence score (0.0 to 1.0)
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')))

from sqlalchemy import Column, String, Enum as SQLEnum, Float, ForeignKey, Index
from sqlalchemy.dialects.postgresql import TIMESTAMP, JSONB
import enum

from shared.models.base import BaseModel


class EventType(str, enum.Enum):
    """Types of theft events detected by AI."""
    POCKETING_CASH = "pocketing_cash"
    TILL_THEFT = "till_theft"
    AI_DETECTED = "ai_detected"
    MANUAL_REPORT = "manual_report"


class ReviewStatus(str, enum.Enum):
    """Review status for events."""
    PENDING = "pending"
    VALID = "valid"
    FALSE_POSITIVE = "false_positive"
    UNDER_REVIEW = "under_review"


class Event(BaseModel):
    """
    Event model representing AI-detected theft incidents.
    
    TODO: Review this model structure and understand each field.
    You'll use these fields in your endpoint responses.
    
    Attributes:
        event_id (str): Unique identifier for the event
        transaction_id (str): Link to the transaction (if applicable)
        event_type (EventType): Type of theft detected
        detection_confidence (float): AI confidence score (0.0 - 1.0)
        video_clip_url (str): URL to video evidence
        start_time (datetime): When the event started
        end_time (datetime): When the event ended
        review_status (ReviewStatus): Review status
        reviewed_by (str): Username who reviewed (nullable)
        reviewed_at (datetime): When it was reviewed (nullable)
        metadata (dict): Additional event data (JSONB)
    """
    
    __tablename__ = "events"
    
    event_id = Column(
        String(255),
        nullable=False,
        index=True,
        unique=True,
        comment="Unique event identifier"
    )
    
    # TODO: In real implementation, add ForeignKey constraint
    transaction_id = Column(
        String(255),
        nullable=True,
        index=True,
        comment="Related transaction ID"
    )
    
    event_type = Column(
        SQLEnum(EventType),
        nullable=False,
        index=True,
        comment="Type of theft event"
    )
    
    detection_confidence = Column(
        Float,
        nullable=False,
        comment="AI confidence score (0.0 to 1.0)"
    )
    
    video_clip_url = Column(
        String(1000),
        nullable=True,
        comment="URL to video evidence"
    )
    
    start_time = Column(
        TIMESTAMP(timezone=True),
        nullable=False,
        index=True,
        comment="Event start timestamp"
    )
    
    end_time = Column(
        TIMESTAMP(timezone=True),
        nullable=True,
        comment="Event end timestamp"
    )
    
    review_status = Column(
        SQLEnum(ReviewStatus),
        nullable=False,
        default=ReviewStatus.PENDING,
        index=True,
        comment="Review status"
    )
    
    reviewed_by = Column(
        String(255),
        nullable=True,
        comment="Username who reviewed the event"
    )
    
    reviewed_at = Column(
        TIMESTAMP(timezone=True),
        nullable=True,
        comment="When the event was reviewed"
    )
    
    metadata = Column(
        JSONB,
        nullable=True,
        comment="Additional event data in JSON format"
    )
    
    # Composite indexes for common queries
    __table_args__ = (
        Index('idx_event_status_time', 'review_status', 'start_time'),
        Index('idx_event_type_time', 'event_type', 'start_time'),
    )
    
    def __repr__(self):
        return f"<Event(event_id={self.event_id}, type={self.event_type})>"
