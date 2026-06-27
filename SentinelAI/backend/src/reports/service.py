"""
SentinelAI — Report Service Layer
"""

import json
import os
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional
from loguru import logger

from backend.src.reports.models import Report
from backend.src.incidents.models import Incident
from backend.src.core.config import settings
from agents.report_generator.pdf_builder import generate_pdf_report
from agents.report_generator.markdown_builder import generate_markdown_report


async def create_report(
    db: AsyncSession,
    incident_id: int,
    user_id: int,
    report_type: str = "full",
    report_format: str = "pdf",
) -> Report:
    """Generate a report for an incident.

    Args:
        db: Database session.
        incident_id: The incident to report on.
        user_id: The requesting user's ID.
        report_type: Type of report (executive, technical, full).
        report_format: Export format (pdf, markdown, json).

    Returns:
        The created Report record.
    """
    # Get the incident
    result = await db.execute(
        select(Incident).where(Incident.id == incident_id, Incident.user_id == user_id)
    )
    incident = result.scalar_one_or_none()
    if not incident:
        raise ValueError("Incident not found")

    # Prepare report data from incident
    report_data = {
        "title": incident.title,
        "summary": incident.summary,
        "severity": incident.overall_severity,
        "risk_score": incident.risk_score,
        "containment": json.loads(incident.containment_steps or "[]"),
        "eradication": json.loads(incident.eradication_steps or "[]"),
        "recovery": json.loads(incident.recovery_steps or "[]"),
        "recommendations": json.loads(incident.recommendations or "[]"),
        "threats": [],
    }

    # Add threat details
    for threat in incident.threats:
        report_data["threats"].append({
            "attack_type": threat.attack_type,
            "description": threat.description,
            "evidence": threat.evidence,
            "severity": threat.severity,
            "source_ip": threat.source_ip,
            "mitre_technique_id": threat.mitre_technique_id,
            "mitre_technique_name": threat.mitre_technique_name,
            "mitre_tactic": threat.mitre_tactic,
            "confidence": threat.confidence,
        })

    # Generate file
    os.makedirs(settings.EXPORT_DIR, exist_ok=True)
    file_path = None

    if report_format == "pdf":
        file_path = generate_pdf_report(report_data, settings.EXPORT_DIR, incident_id)
    elif report_format == "markdown":
        file_path = generate_markdown_report(report_data, settings.EXPORT_DIR, incident_id)
    elif report_format == "json":
        file_path = os.path.join(settings.EXPORT_DIR, f"report_{incident_id}.json")
        with open(file_path, "w") as f:
            json.dump(report_data, f, indent=2, default=str)

    # Create database record
    report = Report(
        incident_id=incident_id,
        report_type=report_type,
        format=report_format,
        executive_summary=incident.summary,
        technical_details=json.dumps(report_data.get("threats", [])),
        timeline_summary=report_data.get("title", ""),
        mitre_mapping_summary=json.dumps([
            {"id": t["mitre_technique_id"], "name": t["mitre_technique_name"]}
            for t in report_data.get("threats", [])
            if t.get("mitre_technique_id")
        ]),
        recommendations=json.dumps(report_data.get("recommendations", [])),
        risk_score=incident.risk_score,
        file_path=file_path,
    )
    db.add(report)
    await db.flush()
    await db.refresh(report)

    logger.info(f"Report #{report.id} generated ({report_format}) for incident #{incident_id}")
    return report


async def get_reports(
    db: AsyncSession, user_id: int, skip: int = 0, limit: int = 50
) -> tuple[List[Report], int]:
    """Get paginated reports for a user."""
    count_result = await db.execute(
        select(func.count(Report.id))
        .join(Incident)
        .where(Incident.user_id == user_id)
    )
    total = count_result.scalar() or 0

    result = await db.execute(
        select(Report)
        .join(Incident)
        .where(Incident.user_id == user_id)
        .order_by(Report.created_at.desc())
        .offset(skip)
        .limit(limit)
    )
    reports = list(result.scalars().all())
    return reports, total


async def get_report_by_id(
    db: AsyncSession, report_id: int, user_id: int
) -> Optional[Report]:
    """Get a single report by ID."""
    result = await db.execute(
        select(Report)
        .join(Incident)
        .where(Report.id == report_id, Incident.user_id == user_id)
    )
    return result.scalar_one_or_none()
