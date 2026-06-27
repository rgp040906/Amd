"""
SentinelAI — Chat Service Layer
"""

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional, Dict, Any
from loguru import logger

from backend.src.chat.models import Chat, ChatMessage
from backend.src.incidents.models import Incident
from backend.src.ai.client import ai_client
from agents.chat_agent.agent import ChatAgent


chat_agent = ChatAgent(ai_client)


async def create_chat(
    db: AsyncSession,
    user_id: int,
    title: str = "New Chat",
    incident_id: Optional[int] = None,
) -> Chat:
    """Create a new chat session."""
    chat = Chat(
        user_id=user_id,
        title=title,
        incident_id=incident_id,
    )
    db.add(chat)
    await db.flush()
    await db.refresh(chat)
    return chat


async def send_message(
    db: AsyncSession,
    chat_id: int,
    user_id: int,
    content: str,
) -> tuple[ChatMessage, ChatMessage]:
    """Send a user message and get an AI response.

    Returns:
        Tuple of (user_message, ai_response_message).
    """
    # Verify chat exists and belongs to user
    result = await db.execute(
        select(Chat).where(Chat.id == chat_id, Chat.user_id == user_id)
    )
    chat = result.scalar_one_or_none()
    if not chat:
        raise ValueError("Chat not found")

    # Save user message
    user_msg = ChatMessage(chat_id=chat_id, role="user", content=content)
    db.add(user_msg)
    await db.flush()

    # Get conversation history
    history_result = await db.execute(
        select(ChatMessage)
        .where(ChatMessage.chat_id == chat_id)
        .order_by(ChatMessage.created_at)
    )
    history = [
        {"role": msg.role, "content": msg.content}
        for msg in history_result.scalars().all()
    ]

    # Get incident context if linked
    incident_data = None
    if chat.incident_id:
        inc_result = await db.execute(
            select(Incident).where(Incident.id == chat.incident_id)
        )
        incident = inc_result.scalar_one_or_none()
        if incident:
            incident_data = {
                "summary": incident.summary,
                "overall_severity": incident.overall_severity,
                "risk_score": incident.risk_score,
                "threats": [
                    {
                        "attack_type": t.attack_type,
                        "description": t.description,
                        "severity": t.severity,
                        "mitre_technique_id": t.mitre_technique_id,
                        "mitre_technique_name": t.mitre_technique_name,
                    }
                    for t in incident.threats
                ],
            }

    # Get AI response
    ai_response = await chat_agent.chat(
        user_message=content,
        chat_history=history[:-1],  # Exclude the message we just added
        incident_data=incident_data,
    )

    # Save AI response
    ai_msg = ChatMessage(chat_id=chat_id, role="assistant", content=ai_response)
    db.add(ai_msg)
    await db.flush()
    await db.refresh(user_msg)
    await db.refresh(ai_msg)

    # Update chat title from first message if it's "New Chat"
    if chat.title == "New Chat" and len(history) <= 1:
        chat.title = content[:100] if len(content) > 100 else content
        await db.flush()

    return user_msg, ai_msg


async def get_chats(
    db: AsyncSession, user_id: int, skip: int = 0, limit: int = 50
) -> tuple[List[Chat], int]:
    """Get paginated chats for a user."""
    count = await db.execute(
        select(func.count(Chat.id)).where(Chat.user_id == user_id)
    )
    total = count.scalar() or 0

    result = await db.execute(
        select(Chat)
        .where(Chat.user_id == user_id)
        .order_by(Chat.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    chats = list(result.scalars().unique().all())
    return chats, total


async def get_chat_messages(
    db: AsyncSession, chat_id: int, user_id: int
) -> Optional[Chat]:
    """Get a chat with all its messages."""
    result = await db.execute(
        select(Chat).where(Chat.id == chat_id, Chat.user_id == user_id)
    )
    return result.scalar_one_or_none()
