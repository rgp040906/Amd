"""
SentinelAI — Incident Pydantic Schemas
"""

from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ThreatResponse(BaseModel):
    """Schema for individual threat data."""
    id: int
    attack_type: str
    description: Optional[str] = None
    evidence: Optional[str] = None
    source_ip: Optional[str] = None
    target: Optional[str] = None
    confidence: float = 0.0
    timestamp_detected: Optional[str] = None
    mitre_technique_id: Optional[str] = None
    mitre_technique_name: Optional[str] = None
    mitre_tactic: Optional[str] = None
    mitre_description: Optional[str] = None
    severity: str = "unknown"
    created_at: datetime

    class Config:
        from_attributes = True


class IncidentResponse(BaseModel):
    """Schema for incident data in API responses."""
    id: int
    upload_id: int
    user_id: int
    title: str
    summary: Optional[str] = None
    status: str
    overall_severity: str
    risk_score: Optional[float] = None
    containment_steps: Optional[str] = None
    eradication_steps: Optional[str] = None
    recovery_steps: Optional[str] = None
    recommendations: Optional[str] = None
    best_practices: Optional[str] = None
    threats: List[ThreatResponse] = []
    created_at: datetime

    class Config:
        from_attributes = True


class IncidentListResponse(BaseModel):
    """Schema for paginated incident list."""
    incidents: List[IncidentResponse]
    total: int


class AnalyzeRequest(BaseModel):
    """Schema for analysis request."""
    upload_id: int = Field(..., description="ID of the uploaded file to analyze")


class DashboardStats(BaseModel):
    """Schema for dashboard statistics."""
    total_incidents: int = 0
    critical_alerts: int = 0
    high_alerts: int = 0
    medium_alerts: int = 0
    low_alerts: int = 0
    total_threats: int = 0
    recent_uploads: int = 0
    mitre_techniques: List[Dict[str, Any]] = []
    severity_distribution: Dict[str, int] = {}
    recent_incidents: List[IncidentResponse] = []
