"""
SentinelAI — Incident API Routes
"""

# pyrefly: ignore [missing-import]
from fastapi import APIRouter, Depends, HTTPException, status, BackgroundTasks
# pyrefly: ignore [missing-import]
from sqlalchemy.ext.asyncio import AsyncSession


from backend.src.core.database import get_db
from backend.src.core.dependencies import get_current_user
from backend.src.auth.models import User
from backend.src.incidents.schemas import (
    IncidentResponse,
    IncidentListResponse,
    AnalyzeRequest,
    DashboardStats,
    ThreatResponse,
)
from backend.src.incidents import service as incident_service


router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.post("/analyze", response_model=IncidentResponse, status_code=status.HTTP_201_CREATED)
async def analyze_upload(
    data: AnalyzeRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Trigger the full AI analysis pipeline on an uploaded file."""
    try:
        incident = await incident_service.run_analysis(
            db, data.upload_id, current_user.id
        )
        return IncidentResponse.model_validate(incident)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Analysis failed: {str(e)}",
        )


@router.get("/stats", response_model=DashboardStats)
async def get_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get dashboard statistics for the current user."""
    stats = await incident_service.get_dashboard_stats(db, current_user.id)
    return DashboardStats(**stats)


@router.get("/", response_model=IncidentListResponse)
async def list_incidents(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the current user's incidents."""
    incidents, total = await incident_service.get_incidents(
        db, current_user.id, skip, limit
    )
    return IncidentListResponse(
        incidents=[IncidentResponse.model_validate(i) for i in incidents],
        total=total,
    )


@router.get("/{incident_id}", response_model=IncidentResponse)
async def get_incident(
    incident_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get full details of a specific incident."""
    incident = await incident_service.get_incident_by_id(
        db, incident_id, current_user.id
    )
    if not incident:
        raise HTTPException(status_code=404, detail="Incident not found")
    return IncidentResponse.model_validate(incident)
