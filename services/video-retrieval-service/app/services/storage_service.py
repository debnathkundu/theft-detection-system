"""
Azure Blob Storage service for generating pre-signed URLs.

This service generates secure, time-limited URLs for video clip access.
"""

import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../..')))

from datetime import datetime, timedelta
from typing import Optional
from app.core.config import settings
from shared.utils.logger import get_logger

logger = get_logger(__name__, service_name="video-retrieval-service")


class StorageService:
    """
    Service for managing video clip storage and access.
    
    In production, this would integrate with Azure Blob Storage.
    For now, it generates mock URLs for demonstration.
    """
    
    def __init__(self):
        self.connection_string = settings.AZURE_STORAGE_CONNECTION_STRING
        self.container_name = settings.AZURE_STORAGE_CONTAINER_NAME
        self.url_expiration = settings.VIDEO_URL_EXPIRATION
    
    def generate_video_url(
        self,
        transaction_id: str,
        expires_in_seconds: Optional[int] = None
    ) -> tuple[str, datetime]:
        """
        Generate a pre-signed URL for video clip access.
        
        Args:
            transaction_id: Transaction identifier
            expires_in_seconds: URL expiration time (default: from config)
            
        Returns:
            Tuple of (video_url, expiration_datetime)
            
        Example:
            url, expires = storage.generate_video_url("txn_123")
            # Returns: ("https://storage.azure.com/...", datetime)
        """
        
        if expires_in_seconds is None:
            expires_in_seconds = self.url_expiration
        
        expires_at = datetime.utcnow() + timedelta(seconds=expires_in_seconds)
        
        # TODO: Implement actual Azure Blob Storage integration
        # from azure.storage.blob import BlobServiceClient, generate_blob_sas
        #
        # blob_service_client = BlobServiceClient.from_connection_string(
        #     self.connection_string
        # )
        # blob_client = blob_service_client.get_blob_client(
        #     container=self.container_name,
        #     blob=f"{transaction_id}.mp4"
        # )
        #
        # sas_token = generate_blob_sas(
        #     account_name=blob_client.account_name,
        #     container_name=self.container_name,
        #     blob_name=f"{transaction_id}.mp4",
        #     permission="r",
        #     expiry=expires_at
        # )
        #
        # video_url = f"{blob_client.url}?{sas_token}"
        
        # Mock URL for demonstration
        video_url = (
            f"https://storageaccount.blob.core.windows.net/"
            f"{self.container_name}/{transaction_id}.mp4"
            f"?sig=mock_signature&se={expires_at.isoformat()}"
        )
        
        logger.info(
            f"Generated video URL for transaction {transaction_id}",
            extra={"extra_fields": {
                "transaction_id": transaction_id,
                "expires_at": expires_at.isoformat()
            }}
        )
        
        return video_url, expires_at
    
    def check_video_exists(self, transaction_id: str) -> bool:
        """
        Check if video clip exists for transaction.
        
        Args:
            transaction_id: Transaction identifier
            
        Returns:
            True if video exists, False otherwise
        """
        
        # TODO: Implement actual Azure Blob Storage check
        # blob_client = ...
        # return blob_client.exists()
        
        # Mock: assume all videos exist
        return True


# Create singleton instance
storage_service = StorageService()
