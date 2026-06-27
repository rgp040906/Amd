"""
SentinelAI — Upload Pydantic Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class UploadResponse(BaseModel):
    """Schema for upload data in API responses."""
    id: int
    user_id: int
    filename: str
    original_name: str
    file_type: str
    file_size: int
    status: str
    error_message: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class UploadListResponse(BaseModel):
    """Schema for paginated upload list."""
    uploads: List[UploadResponse]
    total: int
