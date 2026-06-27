"""
SentinelAI — Chat Pydantic Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime


class ChatMessageResponse(BaseModel):
    """Schema for chat message data."""
    id: int
    role: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


class ChatResponse(BaseModel):
    """Schema for chat session data."""
    id: int
    user_id: int
    incident_id: Optional[int] = None
    title: str
    messages: List[ChatMessageResponse] = []
    created_at: datetime

    class Config:
        from_attributes = True


class ChatListResponse(BaseModel):
    """Schema for paginated chat list."""
    chats: List[ChatResponse]
    total: int


class CreateChatRequest(BaseModel):
    """Schema for creating a new chat."""
    title: str = Field(default="New Chat", max_length=300)
    incident_id: Optional[int] = None


class SendMessageRequest(BaseModel):
    """Schema for sending a message."""
    content: str = Field(..., min_length=1, max_length=5000)
