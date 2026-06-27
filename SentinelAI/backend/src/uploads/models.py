"""
SentinelAI — Upload Database Model
"""

from sqlalchemy import String, Integer, BigInteger, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, TYPE_CHECKING

from backend.src.core.database import Base, TimestampMixin

if TYPE_CHECKING:
    from backend.src.auth.models import User
    from backend.src.incidents.models import Incident


class Upload(Base, TimestampMixin):
    """Uploaded log file record."""

    __tablename__ = "uploads"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    filename: Mapped[str] = mapped_column(String(500), nullable=False)
    original_name: Mapped[str] = mapped_column(String(500), nullable=False)
    file_type: Mapped[str] = mapped_column(String(50), nullable=False)  # auth.log, syslog, csv, json, txt
    file_size: Mapped[int] = mapped_column(BigInteger, nullable=False)
    file_path: Mapped[str] = mapped_column(Text, nullable=False)
    status: Mapped[str] = mapped_column(
        String(20), default="pending", nullable=False
    )  # pending, processing, completed, failed
    error_message: Mapped[str] = mapped_column(Text, nullable=True)

    # Relationships
    user: Mapped["User"] = relationship("User", back_populates="uploads")
    incidents: Mapped[List["Incident"]] = relationship("Incident", back_populates="upload", lazy="selectin")

    def __repr__(self) -> str:
        return f"<Upload(id={self.id}, original_name='{self.original_name}', status='{self.status}')>"
