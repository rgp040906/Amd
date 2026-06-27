"""
SentinelAI — Report Generator Agent

Compiles all analysis outputs into structured reports (executive + technical).
"""

from typing import Dict, Any
from loguru import logger

from agents.report_generator.prompts import REPORT_SYSTEM, REPORT_USER


class ReportGeneratorAgent:
    """Generates comprehensive security reports from analysis results."""

    def __init__(self, ai_client):
        self.ai_client = ai_client

    def _format_threats_detail(self, analysis: Dict[str, Any]) -> str:
        """Format all threats into detailed report input."""
        threats = analysis.get("threats", [])
        lines = []
        for i, t in enumerate(threats, 1):
            lines.append(
                f"{i}. {t.get('attack_type', 'Unknown')}\n"
                f"   Description: {t.get('description', 'N/A')}\n"
                f"   Evidence: {t.get('evidence', 'N/A')}\n"
                f"   Source IP: {t.get('source_ip', 'N/A')}\n"
                f"   Confidence: {t.get('confidence', 0.0)}"
            )
        return "\n".join(lines) if lines else "No threats detected."

    def _format_mitre_detail(self, analysis: Dict[str, Any]) -> str:
        """Format MITRE mappings for report input."""
        mappings = analysis.get("mitre_mappings", [])
        lines = []
        for m in mappings:
            lines.append(
                f"- {m.get('technique_id', 'N/A')} | {m.get('technique_name', 'N/A')} | "
                f"Tactic: {m.get('tactic', 'N/A')}"
            )
        return "\n".join(lines) if lines else "No MITRE mappings."

    def _format_severity_detail(self, analysis: Dict[str, Any]) -> str:
        """Format severity assessments for report input."""
        severities = analysis.get("severities", [])
        threats = analysis.get("threats", [])
        lines = []
        for i, s in enumerate(severities):
            attack = threats[i].get("attack_type", "Unknown") if i < len(threats) else "Unknown"
            lines.append(
                f"- {attack}: {s.get('severity', 'unknown').upper()} — {s.get('justification', 'N/A')}"
            )
        return "\n".join(lines) if lines else "No severity assessments."

    def _format_ir_summary(self, analysis: Dict[str, Any]) -> str:
        """Format incident response plan summary."""
        ir = analysis.get("incident_response", {})
        sections = []
        for key in ["containment", "eradication", "recovery", "recommendations"]:
            items = ir.get(key, [])
            if isinstance(items, list):
                sections.append(f"{key.title()}: {'; '.join(items[:3])}")
            elif isinstance(items, str):
                sections.append(f"{key.title()}: {items[:200]}")
        return "\n".join(sections) if sections else "No IR plan available."

    async def generate_report(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate a complete report from all analysis data.

        Args:
            analysis: Full analysis dict from the orchestrator.

        Returns:
            Dict with executive_summary, technical_details, timeline, etc.
        """
        user_prompt = REPORT_USER.format(
            filename=analysis.get("filename", "Unknown"),
            log_type=analysis.get("log_type", "Unknown"),
            overall_severity=analysis.get("overall_severity", "unknown").upper(),
            risk_score=analysis.get("risk_score", 0.0),
            threat_count=len(analysis.get("threats", [])),
            threats_detail=self._format_threats_detail(analysis),
            mitre_detail=self._format_mitre_detail(analysis),
            severity_detail=self._format_severity_detail(analysis),
            ir_summary=self._format_ir_summary(analysis),
        )

        messages = [
            {"role": "system", "content": REPORT_SYSTEM},
            {"role": "user", "content": user_prompt},
        ]

        try:
            result = await self.ai_client.chat_json(
                messages=messages,
                temperature=0.3,
                max_tokens=4096,
            )
            logger.info(f"Report generated: {result.get('report_title', 'Untitled')}")
            return result
        except Exception as e:
            logger.error(f"Report Generator Agent error: {e}")
            return {
                "executive_summary": f"Report generation failed: {str(e)}",
                "technical_details": "Please review the raw analysis data.",
                "timeline_summary": "Timeline unavailable.",
                "mitre_mapping_summary": "See individual threat mappings.",
                "recommendations": "Manual review recommended.",
                "risk_score": analysis.get("risk_score", 0.0),
                "risk_rating": analysis.get("overall_severity", "unknown"),
                "report_title": "Analysis Report (Generation Error)",
            }
