"""
SentinelAI — Severity Assessment Agent

Classifies threat severity as Low/Medium/High/Critical based on attack details and MITRE mapping.
"""

from typing import Dict, Any
from loguru import logger

from agents.severity.prompts import SEVERITY_SYSTEM, SEVERITY_USER


class SeverityAgent:
    """Classifies threat severity levels."""

    def __init__(self, ai_client):
        self.ai_client = ai_client

    async def assess(
        self, threat: Dict[str, Any], mitre: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Assess the severity of a detected threat.

        Args:
            threat: Threat detection output dict.
            mitre: MITRE ATT&CK mapping output dict.

        Returns:
            Dict with severity, justification, impact_assessment, urgency, cia_impact.
        """
        user_prompt = SEVERITY_USER.format(
            attack_type=threat.get("attack_type", "Unknown"),
            description=threat.get("description", "No description"),
            evidence=threat.get("evidence", "No evidence"),
            confidence=threat.get("confidence", 0.0),
            technique_id=mitre.get("technique_id", "Unknown"),
            technique_name=mitre.get("technique_name", "Unknown"),
            tactic=mitre.get("tactic", "Unknown"),
        )

        messages = [
            {"role": "system", "content": SEVERITY_SYSTEM},
            {"role": "user", "content": user_prompt},
        ]

        try:
            result = await self.ai_client.chat_json(
                messages=messages,
                temperature=0.1,
                max_tokens=1024,
            )
            severity = result.get("severity", "unknown").lower()
            logger.info(f"Severity assessed: {threat.get('attack_type')} → {severity.upper()}")
            result["severity"] = severity
            return result
        except Exception as e:
            logger.error(f"Severity Agent error: {e}")
            return {
                "severity": "medium",
                "justification": f"Default severity assigned due to analysis error: {str(e)}",
                "impact_assessment": "Unable to assess",
                "urgency": "Review manually",
                "cia_impact": {
                    "confidentiality": "medium",
                    "integrity": "medium",
                    "availability": "low",
                },
            }
