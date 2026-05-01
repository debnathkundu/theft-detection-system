"""
Videos Endpoint

Provides access to video clips associated with transactions.

Endpoint: GET /api/v1/videos/{transaction_id}
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../../..')))

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.schemas.transaction import VideoClipResponse
from app.models.transaction import Transaction
from app.services.storage_service import storage_service
from shared.database.base import get_db
from shared.utils.logger import get_logger
from shared.auth.api_key import verify_api_key

# Initialize router
router = APIRouter()

# Initialize logger
logger = get_logger(__name__, service_name="video-retrieval-service")


@router.get(
    "/videos/{transaction_id}",
    response_model=VideoClipResponse,
    summary="Get Video Clip by Transaction ID",
    description="Retrieve video clip URL for a specific transaction",
    responses={
        200: {
            "description": "Video clip URL with expiration",
            "content": {
                "application/json": {
                    "example": {
                        "transaction_id": "txn_123",
                        "video_url": "https://storageaccount.blob.core.windows.net/video-clips/txn_123.mp4?sig=...",
                        "expires_at": "2026-04-27T11:32:15Z",
                        "clip_duration": 30,
                        "timestamp": "2026-04-27T10:32:15Z"
                    }
                }
            }
        },
        401: {"description": "Missing API key"},
        403: {"description": "Invalid API key"},
        404: {"description": "Transaction or video not found"}
    },
    dependencies=[Depends(verify_api_key)]
)
async def get_video_by_transaction(
    transaction_id: str,
    db: AsyncSession = Depends(get_db)
) -> VideoClipResponse:
    """
    Get video clip URL for a transaction.
    
    This endpoint retrieves the transaction details and generates a secure,
    time-limited URL to access the associated video clip from Azure Blob Storage.
    
    **Security:**
    - Requires valid API key in X-API-Key header
    - Returns pre-signed URL that expires in 1 hour (configurable)
    - URL includes SAS token for secure access
    
    **Args:**
    - transaction_id: POS transaction identifier
    
    **Returns:**
    - Video clip URL with metadata
    - URL expires after configured time (default: 1 hour)
    
    **Example Request:**
    ```
    GET /api/v1/videos/txn_123
    Headers:
        X-API-Key: your-api-key
    ```
    
    **Example Response:**
    ```json
    {
        "transaction_id": "txn_123",
        "video_url": "https://storage.blob.core.windows.net/video-clips/txn_123.mp4?sig=...",
        "expires_at": "2026-04-27T11:32:15Z",
        "clip_duration": 30,
        "timestamp": "2026-04-27T10:32:15Z"
    }
    ```
    
    **Use Case:**
    1. Admin reviews suspicious transaction in dashboard
    2. Calls this endpoint to get video evidence
    3. Displays video player with returned URL
    4. URL automatically expires for security
    """
    
    logger.info(
        f"Fetching video for transaction: {transaction_id}",
        extra={"extra_fields": {"transaction_id": transaction_id}}
    )
    
    try:
        # Verify transaction exists
        query = select(Transaction).where(
            Transaction.transaction_id == transaction_id
        )
        result = await db.execute(query)
        transaction = result.scalar_one_or_none()
        
        if not transaction:
            logger.warning(
                f"Transaction not found: {transaction_id}",
                extra={"extra_fields": {"transaction_id": transaction_id}}
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Transaction '{transaction_id}' not found"
            )
        
        # Check if video exists
        video_exists = storage_service.check_video_exists(transaction_id)
        
        if not video_exists:
            logger.warning(
                f"Video not found for transaction: {transaction_id}",
                extra={"extra_fields": {"transaction_id": transaction_id}}
            )
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Video clip not found for transaction '{transaction_id}'"
            )
        
        # Generate pre-signed URL
        video_url, expires_at = storage_service.generate_video_url(transaction_id)
        
        logger.info(
            f"Generated video URL for transaction: {transaction_id}",
            extra={"extra_fields": {
                "transaction_id": transaction_id,
                "expires_at": expires_at.isoformat()
            }}
        )
        
        return VideoClipResponse(
            transaction_id=transaction_id,
            video_url=video_url,
            expires_at=expires_at,
            clip_duration=30,  # TODO: Get actual duration from video metadata
            timestamp=transaction.timestamp
        )
    
    except HTTPException:
        # Re-raise HTTP exceptions
        raise
    
    except Exception as e:
        logger.error(
            f"Error fetching video: {str(e)}",
            exc_info=True,
            extra={"extra_fields": {"transaction_id": transaction_id}}
        )
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve video clip"
        )
