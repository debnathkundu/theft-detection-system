"""
Transactions Endpoint

Provides access to transaction data with filtering and pagination.

Endpoint: GET /api/v1/transactions
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../../..')))

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, and_
from datetime import datetime
from typing import Optional, List

from app.schemas.transaction import TransactionResponse, TransactionListResponse
from app.models.transaction import Transaction, EventType, TransactionStatus
from shared.database.base import get_db
from shared.utils.logger import get_logger
from shared.auth.api_key import verify_api_key

# Initialize router
router = APIRouter()

# Initialize logger
logger = get_logger(__name__, service_name="video-retrieval-service")


@router.get(
    "/transactions",
    response_model=TransactionListResponse,
    summary="Query Transactions",
    description="Retrieve transactions with filtering and pagination",
    responses={
        200: {
            "description": "List of transactions with pagination",
            "content": {
                "application/json": {
                    "example": {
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
                }
            }
        },
        401: {"description": "Missing API key"},
        403: {"description": "Invalid API key"}
    },
    dependencies=[Depends(verify_api_key)]
)
async def get_transactions(
    store_id: Optional[str] = Query(None, description="Filter by store ID"),
    register_id: Optional[str] = Query(None, description="Filter by register ID"),
    terminal_id: Optional[str] = Query(None, description="Filter by terminal ID"),
    event_type: Optional[EventType] = Query(None, description="Filter by event type"),
    status: Optional[TransactionStatus] = Query(None, description="Filter by status"),
    start_date: Optional[datetime] = Query(None, description="Start date for timestamp range (ISO 8601)"),
    end_date: Optional[datetime] = Query(None, description="End date for timestamp range (ISO 8601)"),
    page: int = Query(1, ge=1, description="Page number (1-indexed)"),
    page_size: int = Query(10, ge=1, le=100, description="Number of results per page"),
    db: AsyncSession = Depends(get_db)
) -> TransactionListResponse:
    """
    Query transactions with flexible filtering and pagination.
    
    **Filters:**
    - store_id: Filter by specific store
    - register_id: Filter by specific cash register
    - terminal_id: Filter by specific POS terminal
    - event_type: Filter by transaction event type
    - status: Filter by processing status
    - start_date: Transactions on or after this date
    - end_date: Transactions on or before this date
    
    **Pagination:**
    - page: Page number (default: 1)
    - page_size: Results per page (default: 10, max: 100)
    
    **Example Request:**
    ```
    GET /api/v1/transactions?store_id=store_01&start_date=2026-04-01T00:00:00Z&limit=10
    ```
    
    **Example Response:**
    ```json
    {
        "transactions": [...],
        "total": 100,
        "page": 1,
        "page_size": 10,
        "total_pages": 10
    }
    ```
    """
    
    logger.info(
        "Querying transactions",
        extra={"extra_fields": {
            "store_id": store_id,
            "register_id": register_id,
            "page": page,
            "page_size": page_size
        }}
    )
    
    try:
        # Build query with filters
        conditions = []
        
        if store_id:
            conditions.append(Transaction.store_id == store_id)
        
        if register_id:
            conditions.append(Transaction.register_id == register_id)
        
        if terminal_id:
            conditions.append(Transaction.terminal_id == terminal_id)
        
        if event_type:
            conditions.append(Transaction.event_type == event_type)
        
        if status:
            conditions.append(Transaction.status == status)
        
        if start_date:
            conditions.append(Transaction.timestamp >= start_date)
        
        if end_date:
            conditions.append(Transaction.timestamp <= end_date)
        
        # Count total records
        count_query = select(func.count()).select_from(Transaction)
        if conditions:
            count_query = count_query.where(and_(*conditions))
        
        total_result = await db.execute(count_query)
        total = total_result.scalar()
        
        # Calculate pagination
        offset = (page - 1) * page_size
        total_pages = (total + page_size - 1) // page_size if total > 0 else 0
        
        # Query transactions with pagination
        query = select(Transaction)
        if conditions:
            query = query.where(and_(*conditions))
        
        query = query.order_by(Transaction.timestamp.desc()).offset(offset).limit(page_size)
        
        result = await db.execute(query)
        transactions = result.scalars().all()
        
        # Convert to response models
        transaction_responses = [
            TransactionResponse(
                id=str(t.id),
                transaction_id=t.transaction_id,
                store_id=t.store_id,
                register_id=t.register_id,
                terminal_id=t.terminal_id,
                timestamp=t.timestamp,
                event_type=t.event_type,
                status=t.status,
                metadata=t.metadata,
                created_at=t.created_at,
                updated_at=t.updated_at
            )
            for t in transactions
        ]
        
        logger.info(
            f"Retrieved {len(transactions)} transactions (page {page}/{total_pages})",
            extra={"extra_fields": {
                "count": len(transactions),
                "total": total,
                "page": page
            }}
        )
        
        return TransactionListResponse(
            transactions=transaction_responses,
            total=total,
            page=page,
            page_size=page_size,
            total_pages=total_pages
        )
    
    except Exception as e:
        logger.error(
            f"Error querying transactions: {str(e)}",
            exc_info=True
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to query transactions"
        )


@router.get(
    "/transactions/{transaction_id}",
    response_model=TransactionResponse,
    summary="Get Transaction by ID",
    description="Retrieve detailed information for a specific transaction",
    dependencies=[Depends(verify_api_key)]
)
async def get_transaction_by_id(
    transaction_id: str,
    db: AsyncSession = Depends(get_db)
) -> TransactionResponse:
    """
    Get detailed transaction information by transaction ID.
    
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
    
    return TransactionResponse(
        id=str(transaction.id),
        transaction_id=transaction.transaction_id,
        store_id=transaction.store_id,
        register_id=transaction.register_id,
        terminal_id=transaction.terminal_id,
        timestamp=transaction.timestamp,
        event_type=transaction.event_type,
        status=transaction.status,
        metadata=transaction.metadata,
        created_at=transaction.created_at,
        updated_at=transaction.updated_at
    )
