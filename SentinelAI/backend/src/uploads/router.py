"""
SentinelAI — Upload API Routes
"""

from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from sqlalchemy.ext.asyncio import AsyncSession

from backend.src.core.database import get_db
from backend.src.core.dependencies import get_current_user
from backend.src.auth.models import User
from backend.src.uploads.schemas import UploadResponse, UploadListResponse
from backend.src.uploads import service as upload_service


router = APIRouter(prefix="/uploads", tags=["Uploads"])


@router.post("/", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Upload a log file for analysis."""
    try:
        upload = await upload_service.save_upload(db, file, current_user.id)
        return UploadResponse.model_validate(upload)
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e),
        )


@router.get("/", response_model=UploadListResponse)
async def list_uploads(
    skip: int = 0,
    limit: int = 50,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """List the current user's uploads."""
    uploads, total = await upload_service.get_uploads(db, current_user.id, skip, limit)
    return UploadListResponse(
        uploads=[UploadResponse.model_validate(u) for u in uploads],
        total=total,
    )


@router.get("/{upload_id}", response_model=UploadResponse)
async def get_upload(
    upload_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get details of a specific upload."""
    upload = await upload_service.get_upload_by_id(db, upload_id, current_user.id)
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    return UploadResponse.model_validate(upload)


@router.delete("/{upload_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_upload(
    upload_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete an upload."""
    upload = await upload_service.get_upload_by_id(db, upload_id, current_user.id)
    if not upload:
        raise HTTPException(status_code=404, detail="Upload not found")
    await db.delete(upload)
