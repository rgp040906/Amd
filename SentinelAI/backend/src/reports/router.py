"""
SentinelAI — Report API Routes
"""

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlalchemy.ext.asyncio import AsyncSession
import os

from backend.src.core.database import get_db
from backend.src.core.dependencies import get_current_user
from backend.src.auth.models import User
from backend.src.reports.schemas import (
    ReportResponse,
    ReportListResponse,
    GenerateReportRequest,
)
from backend.src.reports import service as report_service


router = APIRouter(prefix="/reports", tags=["Reports"])


@router.post("/generate/{incident_id}", response_model=ReportResponse, status_code=status.HTTP_201_CREATED)
async def generate_report(
    incident_id: int,
    data: GenerateReportRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Generate a report for a specific incident."""
    try:
        report = await report_service.create_report(
            db, incident_id, current_user.id, data.report_type, data.format
        )
        return ReportResponse.model_validate(report)
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.get("/", response_model=ReportListResponse)
async def list_reports(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List all reports for the current user."""
    reports, total = await report_service.get_reports(db, current_user.id, skip, limit)
    return ReportListResponse(
        reports=[ReportResponse.model_validate(r) for r in reports],
        total=total,
    )


@router.get("/{report_id}", response_model=ReportResponse)
async def get_report(
    report_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get a specific report."""
    report = await report_service.get_report_by_id(db, report_id, current_user.id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return ReportResponse.model_validate(report)


@router.get("/{report_id}/download")
async def download_report(
    report_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Download a report file (PDF/MD/JSON)."""
    report = await report_service.get_report_by_id(db, report_id, current_user.id)
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")

    if not report.file_path or not os.path.exists(report.file_path):
        raise HTTPException(status_code=404, detail="Report file not found on disk")

    media_types = {
        "pdf": "application/pdf",
        "markdown": "text/markdown",
        "json": "application/json",
    }

    return FileResponse(
        path=report.file_path,
        media_type=media_types.get(report.format, "application/octet-stream"),
        filename=os.path.basename(report.file_path),
    )
