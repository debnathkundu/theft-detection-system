"""
POS Events Endpoint

Handles receiving and processing POS transaction events from external systems.

Endpoint: POST /api/v1/pos/events
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../../..')))

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.schemas.transaction import POSEventRequest, POSEventResponse
from app.models.transaction import Transaction, TransactionStatus
from shared.database.base import get_db
from shared.utils.logger import get_logger

# Initialize router
router = APIRouter()

# Initialize logger
logger = get_logger(__name__, service_name="pos-integration-service")


@router.post(
    "/events",
    response_model=POSEventResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Receive POS Transaction Event",
    description="Receives transaction events from POS systems and stores them for AI processing",
    responses={
        201: {
            "description": "Event accepted successfully",
            "content": {
                "application/json": {
                    "example": {
                        "status": "accepted",
                        "event_id": "550e8400-e29b-41d4-a716-446655440000",
                        "transaction_id": "txn_123"
                    }
                }
            }
        },
        400: {"description": "Invalid request data"},
        409: {"description": "Transaction already exists"},
        500: {"description": "Internal server error"}
    }
)
async def create_pos_event(
    event: POSEventRequest,
    db: AsyncSession = Depends(get_db)
) -> POSEventResponse:
    """
    Receive and store POS transaction event.
    
    This endpoint is called by external POS systems when a transaction occurs.
    The event is validated, stored in the database, and queued for AI processing.
    
    Args:
        event: POS event data (transaction details)
        db: Database session (injected)
    
    Returns:
        POSEventResponse: Confirmation with event ID
    
    Raises:
        HTTPException: If transaction already exists or validation fails
        
    Example Request:
        POST /api/v1/pos/events
        {
            "store_id": "store_01",
            "terminal_id": "pos_03",
            "event_type": "line_void",
            "transaction_id": "txn_123",
            "timestamp": "2026-04-27T10:32:15Z"
        }
    
    Example Response:
        {
            "status": "accepted",
            "event_id": "550e8400-e29b-41d4-a716-446655440000",
            "transaction_id": "txn_123"
        }
    """
    
    logger.info(
        f"Received POS event: {event.transaction_id}",
        extra={"extra_fields": {
            "transaction_id": event.transaction_id,
            "store_id": event.store_id,
            "event_type": event.event_type.value
        }}
    )
    
    try:
        # Check if transaction already exists
        existing_query = select(Transaction).where(
            Transaction.transaction_id == event.transaction_id
        )
        result = await db.execute(existing_query)
        existing_transaction = result.scalar_one_or_none()
        
        if existing_transaction:
            logger.warning(
                f"Transaction already exists: {event.transaction_id}",
                extra={"extra_fields": {"transaction_id": event.transaction_id}}
            )
            raise HTTPException(
                status_code=status.HTTP_409_CONFLICT,
                detail=f"Transaction with ID '{event.transaction_id}' already exists"
            )
        
        # Create new transaction record
        new_transaction = Transaction(
            transaction_id=event.transaction_id,
            store_id=event.store_id,
            register_id=event.register_id,
            terminal_id=event.terminal_id,
            timestamp=event.timestamp,
            event_type=event.event_type,
            status=TransactionStatus.PENDING,
            metadata=event.metadata or {}
        )
        
        # Add to database
        db.add(new_transaction)
        await db.commit()
        await db.refresh(new_transaction)
        
        logger.info(
            f"Transaction created successfully: {new_transaction.id}",
            extra={"extra_fields": {
                "transaction_id": event.transaction_id,
                "event_id": str(new_transaction.id),
                "store_id": event.store_id
            }}
        )
        
        # TODO: Publish event to message queue for AI processing
        # await publish_to_queue(new_transaction.id, event.event_type)
        
        return POSEventResponse(
            status="accepted",
            event_id=str(new_transaction.id),
            transaction_id=event.transaction_id
        )
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    
    except Exception as e:
        logger.error(
            f"Error creating transaction: {str(e)}",
            exc_info=True,
            extra={"extra_fields": {"transaction_id": event.transaction_id}}
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to process transaction event"
        )


@router.get(
    "/events/{transaction_id}",
    summary="Get Transaction by ID",
    description="Retrieve transaction details by transaction ID",
    response_model=dict
)
async def get_transaction(
    transaction_id: str,
    db: AsyncSession = Depends(get_db)
):
    """
    Retrieve transaction details by transaction ID.
    
    Args:
        transaction_id: POS transaction identifier
        db: Database session
        
    Returns:
        Transaction details
        
    Raises:
        HTTPException: If transaction not found
    """
    
    query = select(Transaction).where(
        Transaction.transaction_id == transaction_id
    )
    result = await db.execute(query)
    transaction = result.scalar_one_or_none()
    
    if not transaction:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Transaction '{transaction_id}' not found"
        )
    
    return {
        "id": str(transaction.id),
        "transaction_id": transaction.transaction_id,
        "store_id": transaction.store_id,
        "register_id": transaction.register_id,
        "terminal_id": transaction.terminal_id,
        "timestamp": transaction.timestamp.isoformat(),
        "event_type": transaction.event_type.value,
        "status": transaction.status.value,
        "metadata": transaction.metadata,
        "created_at": transaction.created_at.isoformat(),
        "updated_at": transaction.updated_at.isoformat()
    }
