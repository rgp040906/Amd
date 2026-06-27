"""
SentinelAI — Incident Service Layer
"""

import json
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional, Dict, Any
from loguru import logger

from backend.src.incidents.models import Incident, Threat
from backend.src.uploads.models import Upload
from backend.src.uploads.service import read_upload_content
from backend.src.ai.agent_manager import agent_manager


async def run_analysis(
    db: AsyncSession, upload_id: int, user_id: int
) -> Incident:
    """Run the full AI analysis pipeline on an uploaded file.

    Args:
        db: Database session.
        upload_id: ID of the upload to analyze.
        user_id: ID of the user initiating the analysis.

    Returns:
        The created Incident record with all associated threats.

    Raises:
        ValueError: If upload not found or already analyzed.
    """
    # Get the upload
    result = await db.execute(
        select(Upload).where(Upload.id == upload_id, Upload.user_id == user_id)
    )
    upload = result.scalar_one_or_none()
    if not upload:
        raise ValueError("Upload not found")

    if upload.status == "processing":
        raise ValueError("This file is already being analyzed")

    # Update status
    upload.status = "processing"
    await db.flush()

    try:
        # Read file content
        log_content = await read_upload_content(upload)

        # Run the AI analysis pipeline
        analysis = await agent_manager.run_full_analysis(
            log_content=log_content,
            log_type=upload.file_type,
            filename=upload.original_name,
        )

        # Create the incident
        ir = analysis.get("incident_response", {})
        report = analysis.get("report", {})

        incident = Incident(
            upload_id=upload.id,
            user_id=user_id,
            title=report.get("report_title", f"Analysis of {upload.original_name}"),
            summary=report.get("executive_summary", ""),
            status="open",
            overall_severity=analysis.get("overall_severity", "unknown"),
            risk_score=analysis.get("risk_score", 0.0),
            containment_steps=json.dumps(ir.get("containment", [])),
            eradication_steps=json.dumps(ir.get("eradication", [])),
            recovery_steps=json.dumps(ir.get("recovery", [])),
            recommendations=json.dumps(ir.get("recommendations", [])),
            best_practices=json.dumps(ir.get("best_practices", [])),
            raw_analysis=analysis,
        )
        db.add(incident)
        await db.flush()

        # Create threat records
        threats = analysis.get("threats", [])
        mitre_mappings = analysis.get("mitre_mappings", [])
        severities = analysis.get("severities", [])

        for i, threat_data in enumerate(threats):
            mitre = mitre_mappings[i] if i < len(mitre_mappings) else {}
            severity = severities[i] if i < len(severities) else {}

            threat = Threat(
                incident_id=incident.id,
                attack_type=threat_data.get("attack_type", "Unknown"),
                description=threat_data.get("description", ""),
                evidence=threat_data.get("evidence", ""),
                source_ip=threat_data.get("source_ip"),
                target=threat_data.get("target"),
                confidence=float(threat_data.get("confidence", 0.0)),
                timestamp_detected=threat_data.get("timestamp_detected"),
                mitre_technique_id=mitre.get("technique_id"),
                mitre_technique_name=mitre.get("technique_name"),
                mitre_tactic=mitre.get("tactic"),
                mitre_description=mitre.get("description"),
                severity=severity.get("severity", "unknown"),
                raw_log_lines=threat_data.get("raw_log_lines", ""),
            )
            db.add(threat)

        # Update upload status
        upload.status = "completed"
        await db.flush()
        await db.refresh(incident)

        logger.info(f"Analysis complete: Incident #{incident.id} created with {len(threats)} threats")
        return incident

    except Exception as e:
        upload.status = "failed"
        upload.error_message = str(e)
        await db.flush()
        logger.error(f"Analysis failed for upload #{upload_id}: {e}")
        raise


async def get_incidents(
    db: AsyncSession, user_id: int, skip: int = 0, limit: int = 50
) -> tuple[List[Incident], int]:
    """Get paginated incidents for a user."""
    count_result = await db.execute(
        select(func.count(Incident.id)).where(Incident.user_id == user_id)
    )
    total = count_result.scalar() or 0

    result = await db.execute(
        select(Incident)
        .where(Incident.user_id == user_id)
        .order_by(Incident.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    incidents = list(result.scalars().unique().all())
    return incidents, total


async def get_incident_by_id(
    db: AsyncSession, incident_id: int, user_id: int
) -> Optional[Incident]:
    """Get a single incident with all related threats."""
    result = await db.execute(
        select(Incident)
        .where(Incident.id == incident_id, Incident.user_id == user_id)
    )
    return result.scalar_one_or_none()


async def get_dashboard_stats(db: AsyncSession, user_id: int) -> Dict[str, Any]:
    """Get dashboard statistics for a user."""
    # Total incidents
    total = await db.execute(
        select(func.count(Incident.id)).where(Incident.user_id == user_id)
    )
    total_incidents = total.scalar() or 0

    # Severity distribution
    severity_counts = {}
    for sev in ["critical", "high", "medium", "low"]:
        count = await db.execute(
            select(func.count(Incident.id)).where(
                Incident.user_id == user_id,
                Incident.overall_severity == sev,
            )
        )
        severity_counts[sev] = count.scalar() or 0

    # Total threats
    threat_count = await db.execute(
        select(func.count(Threat.id)).join(Incident).where(Incident.user_id == user_id)
    )
    total_threats = threat_count.scalar() or 0

    # Recent uploads count (last 7 days)
    from datetime import datetime, timedelta
    week_ago = datetime.utcnow() - timedelta(days=7)
    recent = await db.execute(
        select(func.count(Upload.id)).where(
            Upload.user_id == user_id,
            Upload.created_at >= week_ago,
        )
    )
    recent_uploads = recent.scalar() or 0

    # MITRE techniques (unique)
    mitre_result = await db.execute(
        select(
            Threat.mitre_technique_id,
            Threat.mitre_technique_name,
            Threat.mitre_tactic,
            func.count(Threat.id).label("count"),
        )
        .join(Incident)
        .where(
            Incident.user_id == user_id,
            Threat.mitre_technique_id.isnot(None),
        )
        .group_by(Threat.mitre_technique_id, Threat.mitre_technique_name, Threat.mitre_tactic)
        .order_by(func.count(Threat.id).desc())
        .limit(10)
    )
    mitre_techniques = [
        {
            "technique_id": row.mitre_technique_id,
            "technique_name": row.mitre_technique_name,
            "tactic": row.mitre_tactic,
            "count": row.count,
        }
        for row in mitre_result.all()
    ]

    # Recent incidents
    recent_result = await db.execute(
        select(Incident)
        .where(Incident.user_id == user_id)
        .order_by(Incident.created_at.desc())
        .limit(5)
    )
    recent_incidents = list(recent_result.scalars().unique().all())

    return {
        "total_incidents": total_incidents,
        "critical_alerts": severity_counts.get("critical", 0),
        "high_alerts": severity_counts.get("high", 0),
        "medium_alerts": severity_counts.get("medium", 0),
        "low_alerts": severity_counts.get("low", 0),
        "total_threats": total_threats,
        "recent_uploads": recent_uploads,
        "mitre_techniques": mitre_techniques,
        "severity_distribution": severity_counts,
        "recent_incidents": recent_incidents,
    }
