"""
SentinelAI — User Database Model
"""

from sqlalchemy import String, Boolean, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, TYPE_CHECKING

from backend.src.core.database import Base, TimestampMixin

if TYPE_CHECKING:
    from backend.src.uploads.models import Upload
    from backend.src.incidents.models import Incident
    from backend.src.chat.models import Chat


class User(Base, TimestampMixin):
    """User account table."""

    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, nullable=False, index=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, nullable=False, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255), nullable=False)
    full_name: Mapped[str] = mapped_column(String(200), nullable=True)
    role: Mapped[str] = mapped_column(String(20), default="analyst", nullable=False)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    # Relationships
    uploads: Mapped[List["Upload"]] = relationship("Upload", back_populates="user", lazy="selectin")
    incidents: Mapped[List["Incident"]] = relationship("Incident", back_populates="user", lazy="selectin")
    chats: Mapped[List["Chat"]] = relationship("Chat", back_populates="user", lazy="selectin")

    def __repr__(self) -> str:
        return f"<User(id={self.id}, username='{self.username}', role='{self.role}')>"
