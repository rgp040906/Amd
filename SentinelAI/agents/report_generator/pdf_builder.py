"""
SentinelAI — PDF Report Builder

Generates professional PDF security reports using ReportLab.
"""

import os
from datetime import datetime
from typing import Dict, Any, List

from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
    PageBreak,
    HRFlowable,
)


# Custom colors
NAVY = colors.HexColor("#0a0f1e")
CYAN = colors.HexColor("#00d4ff")
RED = colors.HexColor("#ff3b5c")
AMBER = colors.HexColor("#ffb547")
GREEN = colors.HexColor("#00e676")
DARK_BG = colors.HexColor("#1a1f36")
GRAY = colors.HexColor("#6b7280")

SEVERITY_COLORS = {
    "critical": RED,
    "high": colors.HexColor("#ff6b35"),
    "medium": AMBER,
    "low": GREEN,
    "unknown": GRAY,
}


def _get_styles():
    """Get custom paragraph styles for the report."""
    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        "ReportTitle",
        parent=styles["Title"],
        fontSize=24,
        textColor=NAVY,
        spaceAfter=20,
    ))

    styles.add(ParagraphStyle(
        "SectionHeader",
        parent=styles["Heading1"],
        fontSize=16,
        textColor=NAVY,
        spaceAfter=12,
        spaceBefore=20,
    ))

    styles.add(ParagraphStyle(
        "SubHeader",
        parent=styles["Heading2"],
        fontSize=13,
        textColor=colors.HexColor("#374151"),
        spaceAfter=8,
        spaceBefore=12,
    ))

    # BodyText is already defined in getSampleStyleSheet(), so we modify it in-place
    body_style = styles["BodyText"]
    body_style.parent = styles["Normal"]
    body_style.fontSize = 10
    body_style.textColor = colors.HexColor("#374151")
    body_style.spaceAfter = 6
    body_style.leading = 14

    styles.add(ParagraphStyle(
        "SeverityLabel",
        parent=styles["Normal"],
        fontSize=11,
        textColor=colors.white,
        alignment=1,
    ))

    return styles


def generate_pdf_report(
    report_data: Dict[str, Any],
    export_dir: str,
    incident_id: int,
) -> str:
    """Generate a PDF security report.

    Args:
        report_data: Dict containing all report sections.
        export_dir: Directory to save the PDF.
        incident_id: Incident ID for filename.

    Returns:
        Path to the generated PDF file.
    """
    filename = f"SentinelAI_Report_{incident_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    filepath = os.path.join(export_dir, filename)

    doc = SimpleDocTemplate(
        filepath,
        pagesize=A4,
        rightMargin=50,
        leftMargin=50,
        topMargin=50,
        bottomMargin=50,
    )

    styles = _get_styles()
    story = []

    # Title
    story.append(Paragraph("🛡️ SentinelAI Security Report", styles["ReportTitle"]))
    story.append(Spacer(1, 6))

    # Metadata
    severity = report_data.get("severity", "unknown").upper()
    risk_score = report_data.get("risk_score", 0)
    meta_data = [
        ["Report Title", report_data.get("title", "Security Analysis Report")],
        ["Date", datetime.now().strftime("%Y-%m-%d %H:%M:%S")],
        ["Overall Severity", severity],
        ["Risk Score", f"{risk_score}/100"],
        ["Threats Found", str(len(report_data.get("threats", [])))],
    ]
    meta_table = Table(meta_data, colWidths=[150, 350])
    meta_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f3f4f6")),
        ("TEXTCOLOR", (0, 0), (-1, -1), NAVY),
        ("FONTSIZE", (0, 0), (-1, -1), 10),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
    ]))
    story.append(meta_table)
    story.append(Spacer(1, 20))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e5e7eb")))

    # Executive Summary
    story.append(Paragraph("Executive Summary", styles["SectionHeader"]))
    summary = report_data.get("summary", "No summary available.")
    if summary:
        # Split long text into paragraphs
        for para in str(summary).split("\n"):
            if para.strip():
                story.append(Paragraph(para.strip(), styles["BodyText"]))
    story.append(Spacer(1, 10))

    # Threats Table
    if report_data.get("threats"):
        story.append(Paragraph("Detected Threats", styles["SectionHeader"]))

        threat_header = ["#", "Attack Type", "Severity", "Source IP", "Confidence"]
        threat_rows = [threat_header]

        for i, threat in enumerate(report_data["threats"], 1):
            threat_rows.append([
                str(i),
                threat.get("attack_type", "Unknown")[:40],
                threat.get("severity", "unknown").upper(),
                threat.get("source_ip", "N/A") or "N/A",
                f"{threat.get('confidence', 0) * 100:.0f}%",
            ])

        threat_table = Table(threat_rows, colWidths=[30, 180, 80, 100, 80])
        threat_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#e5e7eb")),
            ("PADDING", (0, 0), (-1, -1), 6),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f9fafb")]),
        ]))
        story.append(threat_table)
        story.append(Spacer(1, 10))

        # Threat details
        for i, threat in enumerate(report_data["threats"], 1):
            story.append(Paragraph(
                f"Threat #{i}: {threat.get('attack_type', 'Unknown')}",
                styles["SubHeader"],
            ))
            if threat.get("description"):
                story.append(Paragraph(f"<b>Description:</b> {threat['description']}", styles["BodyText"]))
            if threat.get("evidence"):
                story.append(Paragraph(f"<b>Evidence:</b> {threat['evidence'][:500]}", styles["BodyText"]))
            if threat.get("mitre_technique_id"):
                story.append(Paragraph(
                    f"<b>MITRE ATT&amp;CK:</b> {threat['mitre_technique_id']} — {threat.get('mitre_technique_name', 'N/A')} "
                    f"(Tactic: {threat.get('mitre_tactic', 'N/A')})",
                    styles["BodyText"],
                ))
            story.append(Spacer(1, 6))

    # Incident Response
    story.append(PageBreak())
    story.append(Paragraph("Incident Response Plan", styles["SectionHeader"]))

    for section in ["containment", "eradication", "recovery", "recommendations"]:
        items = report_data.get(section, [])
        if items:
            story.append(Paragraph(section.title(), styles["SubHeader"]))
            if isinstance(items, list):
                for item in items:
                    story.append(Paragraph(f"• {item}", styles["BodyText"]))
            elif isinstance(items, str):
                story.append(Paragraph(items, styles["BodyText"]))
            story.append(Spacer(1, 6))

    # Footer info
    story.append(Spacer(1, 30))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#e5e7eb")))
    story.append(Spacer(1, 6))
    story.append(Paragraph(
        f"Generated by SentinelAI — {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
        ParagraphStyle("Footer", fontSize=8, textColor=GRAY, alignment=1),
    ))

    doc.build(story)
    return filepath
