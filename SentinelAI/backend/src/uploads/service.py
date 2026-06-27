"""
SentinelAI — Upload Service Layer
"""

import os
import uuid
import aiofiles
from fastapi import UploadFile
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from loguru import logger

from backend.src.uploads.models import Upload
from backend.src.core.config import settings


ALLOWED_EXTENSIONS = {".log", ".txt", ".csv", ".json", ".syslog"}
MAX_FILE_SIZE = 50 * 1024 * 1024  # 50MB


def get_file_type(filename: str) -> str:
    """Determine log type from filename."""
    fname = filename.lower()
    if "auth" in fname:
        return "auth.log"
    elif "syslog" in fname or "system" in fname:
        return "syslog"
    elif "apache" in fname or "access" in fname or "nginx" in fname:
        return "apache.log"
    elif "firewall" in fname or "iptables" in fname or "ufw" in fname:
        return "firewall.log"
    elif fname.endswith(".json"):
        return "json"
    elif fname.endswith(".csv"):
        return "csv"
    return "generic"


async def save_upload(
    db: AsyncSession,
    file: UploadFile,
    user_id: int,
) -> Upload:
    """Save an uploaded file and create a database record.

    Args:
        db: Database session.
        file: The uploaded file.
        user_id: The uploading user's ID.

    Returns:
        The created Upload record.

    Raises:
        ValueError: If file type is not allowed or file is too large.
    """
    # Validate extension
    _, ext = os.path.splitext(file.filename or "unknown.txt")
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise ValueError(f"File type '{ext}' is not allowed. Allowed: {', '.join(ALLOWED_EXTENSIONS)}")

    # Generate unique filename
    unique_name = f"{uuid.uuid4().hex}{ext}"
    upload_dir = settings.UPLOAD_DIR
    os.makedirs(upload_dir, exist_ok=True)
    file_path = os.path.join(upload_dir, unique_name)

    # Read and save file
    content = await file.read()
    file_size = len(content)

    if file_size > MAX_FILE_SIZE:
        raise ValueError(f"File too large ({file_size} bytes). Maximum: {MAX_FILE_SIZE} bytes")

    if file_size == 0:
        raise ValueError("Empty file")

    async with aiofiles.open(file_path, "wb") as f:
        await f.write(content)

    logger.info(f"File saved: {file_path} ({file_size} bytes)")

    # Create database record
    upload = Upload(
        user_id=user_id,
        filename=unique_name,
        original_name=file.filename or "unknown",
        file_type=get_file_type(file.filename or ""),
        file_size=file_size,
        file_path=file_path,
        status="pending",
    )
    db.add(upload)
    await db.flush()
    await db.refresh(upload)
    return upload


async def get_uploads(
    db: AsyncSession, user_id: int, skip: int = 0, limit: int = 50
) -> tuple[List[Upload], int]:
    """Get paginated uploads for a user."""
    count_result = await db.execute(
        select(func.count(Upload.id)).where(Upload.user_id == user_id)
    )
    total = count_result.scalar() or 0

    result = await db.execute(
        select(Upload)
        .where(Upload.user_id == user_id)
        .order_by(Upload.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    uploads = list(result.scalars().all())
    return uploads, total


async def get_upload_by_id(
    db: AsyncSession, upload_id: int, user_id: int
) -> Optional[Upload]:
    """Get a single upload by ID (scoped to user)."""
    result = await db.execute(
        select(Upload).where(Upload.id == upload_id, Upload.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def read_upload_content(upload: Upload) -> str:
    """Read the content of an uploaded file."""
    async with aiofiles.open(upload.file_path, "r", errors="replace") as f:
        return await f.read()
