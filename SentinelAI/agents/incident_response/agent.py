"""
SentinelAI — Incident Response Agent

Generates comprehensive incident response plans following the NIST framework.
"""

from typing import Dict, Any, List
from loguru import logger

from agents.incident_response.prompts import IR_SYSTEM, IR_USER


class IncidentResponseAgent:
    """Generates incident response plans."""

    def __init__(self, ai_client):
        self.ai_client = ai_client

    def _format_threats_summary(self, analysis: Dict[str, Any]) -> str:
        """Format threats into a readable summary for the prompt."""
        threats = analysis.get("threats", [])
        severities = analysis.get("severities", [])
        lines = []
        for i, threat in enumerate(threats):
            severity = severities[i].get("severity", "unknown") if i < len(severities) else "unknown"
            lines.append(
                f"- [{severity.upper()}] {threat.get('attack_type', 'Unknown')}: "
                f"{threat.get('description', 'No description')} "
                f"(Source: {threat.get('source_ip', 'Unknown')})"
            )
        return "\n".join(lines) if lines else "No specific threats identified."

    def _format_mitre_summary(self, analysis: Dict[str, Any]) -> str:
        """Format MITRE mappings into a readable summary."""
        mappings = analysis.get("mitre_mappings", [])
        lines = []
        for m in mappings:
            lines.append(
                f"- {m.get('technique_id', 'Unknown')} ({m.get('technique_name', 'Unknown')}): "
                f"Tactic: {m.get('tactic', 'Unknown')}"
            )
        return "\n".join(lines) if lines else "No MITRE mappings available."

    async def generate_response(self, analysis: Dict[str, Any]) -> Dict[str, Any]:
        """Generate an incident response plan based on the full analysis.

        Args:
            analysis: Dict containing threats, mitre_mappings, severities, overall_severity.

        Returns:
            Dict with containment, eradication, recovery, recommendations, best_practices.
        """
        user_prompt = IR_USER.format(
            overall_severity=analysis.get("overall_severity", "unknown").upper(),
            threats_summary=self._format_threats_summary(analysis),
            mitre_summary=self._format_mitre_summary(analysis),
        )

        messages = [
            {"role": "system", "content": IR_SYSTEM},
            {"role": "user", "content": user_prompt},
        ]

        try:
            result = await self.ai_client.chat_json(
                messages=messages,
                temperature=0.3,
                max_tokens=4096,
            )
            logger.info(f"IR plan generated: {result.get('priority', 'standard')} priority")
            return result
        except Exception as e:
            logger.error(f"Incident Response Agent error: {e}")
            return {
                "containment": [f"Error generating plan: {str(e)}. Isolate affected systems immediately."],
                "eradication": ["Perform manual analysis and remove threats."],
                "recovery": ["Restore from known-good backups after verification."],
                "recommendations": ["Engage incident response team for manual review."],
                "best_practices": ["Maintain regular backups and patch management."],
                "priority": "urgent",
                "estimated_response_time": "Immediate manual review required",
            }
