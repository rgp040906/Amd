"""
SentinelAI — Report Pydantic Schemas
"""

from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime


class ReportResponse(BaseModel):
    """Schema for report data in API responses."""
    id: int
    incident_id: int
    report_type: str
    format: str
    executive_summary: Optional[str] = None
    technical_details: Optional[str] = None
    timeline_summary: Optional[str] = None
    mitre_mapping_summary: Optional[str] = None
    recommendations: Optional[str] = None
    risk_score: Optional[float] = None
    file_path: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ReportListResponse(BaseModel):
    """Schema for paginated report list."""
    reports: List[ReportResponse]
    total: int


class GenerateReportRequest(BaseModel):
    """Schema for report generation request."""
    report_type: str = "full"  # executive, technical, full
    format: str = "pdf"  # pdf, markdown, json
