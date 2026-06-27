"""
SentinelAI — Chat API Routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_db
from backend.src.core.dependencies import get_current_user
from backend.src.auth.models import User
from backend.src.chat.schemas import (
    ChatResponse,
    ChatListResponse,
    ChatMessageResponse,
    CreateChatRequest,
    SendMessageRequest,
)
from backend.src.chat import service as chat_service


router = APIRouter(prefix="/chat", tags=["Chat"])


@router.post("/", response_model=ChatResponse, status_code=status.HTTP_201_CREATED)
async def create_chat(
    data: CreateChatRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new chat session."""
    chat = await chat_service.create_chat(
        db, current_user.id, data.title, data.incident_id
    )
    return ChatResponse.model_validate(chat)


@router.post("/{chat_id}/message", response_model=ChatMessageResponse)
async def send_message(
    chat_id: int,
    data: SendMessageRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Send a message and get an AI response."""
    try:
        user_msg, ai_msg = await chat_service.send_message(
            db, chat_id, current_user.id, data.content
        )
        return ChatMessageResponse.model_validate(ai_msg)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/", response_model=ChatListResponse)
async def list_chats(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the current user's chat sessions."""
    chats, total = await chat_service.get_chats(db, current_user.id, skip, limit)
    return ChatListResponse(
        chats=[ChatResponse.model_validate(c) for c in chats],
        total=total,
    )


@router.get("/{chat_id}/messages", response_model=ChatResponse)
async def get_messages(
    chat_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get all messages in a chat session."""
    chat = await chat_service.get_chat_messages(db, chat_id, current_user.id)
    if not chat:
        raise HTTPException(status_code=404, detail="Chat not found")
    return ChatResponse.model_validate(chat)
