"""
SentinelAI — Incident & Threat Database Models
"""

from sqlalchemy import String, Integer, Float, ForeignKey, Text, JSON
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import List, Optional, TYPE_CHECKING

from backend.src.core.database import Base, TimestampMixin

if TYPE_CHECKING:
    from backend.src.auth.models import User
    from backend.src.uploads.models import Upload
    from backend.src.reports.models import Report


class Incident(Base, TimestampMixin):
    """Security incident record — aggregates threats from a single analysis."""

    __tablename__ = "incidents"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    upload_id: Mapped[int] = mapped_column(Integer, ForeignKey("uploads.id"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(500), nullable=False, default="Untitled Incident")
    summary: Mapped[str] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(20), default="open", nullable=False
    )  # open, investigating, resolved, closed
    overall_severity: Mapped[str] = mapped_column(
        String(20), default="unknown", nullable=False
    )  # low, medium, high, critical, unknown
    risk_score: Mapped[float] = mapped_column(Float, nullable=True)

    # Incident Response fields
    containment_steps: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    eradication_steps: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recovery_steps: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    recommendations: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    best_practices: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Raw AI output for reference
    raw_analysis: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)

    # Relationships
    upload: Mapped["Upload"] = relationship("Upload", back_populates="incidents")
    user: Mapped["User"] = relationship("User", back_populates="incidents")
    threats: Mapped[List["Threat"]] = relationship("Threat", back_populates="incident", lazy="selectin", cascade="all, delete-orphan")
    reports: Mapped[List["Report"]] = relationship("Report", back_populates="incident", lazy="selectin", cascade="all, delete-orphan")

    def __repr__(self) -> str:
        return f"<Incident(id={self.id}, severity='{self.overall_severity}', status='{self.status}')>"


class Threat(Base, TimestampMixin):
    """Individual threat detected within an incident."""

    __tablename__ = "threats"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    incident_id: Mapped[int] = mapped_column(Integer, ForeignKey("incidents.id"), nullable=False, index=True)

    # Threat Detection fields
    attack_type: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=True)
    evidence: Mapped[str] = mapped_column(Text, nullable=True)
    source_ip: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    target: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    confidence: Mapped[float] = mapped_column(Float, default=0.0, nullable=False)
    timestamp_detected: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)

    # MITRE ATT&CK Mapping fields
    mitre_technique_id: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    mitre_technique_name: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)
    mitre_tactic: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    mitre_description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Severity classification
    severity: Mapped[str] = mapped_column(
        String(20), default="unknown", nullable=False
    )  # low, medium, high, critical, unknown

    # Raw data
    raw_log_lines: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    incident: Mapped["Incident"] = relationship("Incident", back_populates="threats")

    def __repr__(self) -> str:
        return f"<Threat(id={self.id}, type='{self.attack_type}', severity='{self.severity}')>"
