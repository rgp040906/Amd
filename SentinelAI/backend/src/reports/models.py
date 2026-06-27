"""
SentinelAI — Report Database Model
"""

from sqlalchemy import String, Integer, Float, ForeignKey, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional, TYPE_CHECKING

from backend.src.core.database import Base, TimestampMixin

if TYPE_CHECKING:
    from backend.src.incidents.models import Incident


class Report(Base, TimestampMixin):
    """Generated report for an incident."""

    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    incident_id: Mapped[int] = mapped_column(Integer, ForeignKey("incidents.id"), nullable=False, index=True)

    report_type: Mapped[str] = mapped_column(
        String(20), default="full", nullable=False
    )  # executive, technical, full
    format: Mapped[str] = mapped_column(
        String(10), default="pdf", nullable=False
    )  # pdf, markdown, json

    # Report content sections
    executive_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    technical_details: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    timeline_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    mitre_mapping_summary: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recommendations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    risk_score: Mapped[Optional[float]] = mapped_column(Float, nullable=True)

    # File path for the generated report
    file_path: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    incident: Mapped["Incident"] = relationship("Incident", back_populates="reports")

    def __repr__(self) -> str:
        return f"<Report(id={self.id}, type='{self.report_type}', format='{self.format}')>"
