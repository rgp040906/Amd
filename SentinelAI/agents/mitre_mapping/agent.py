"""
SentinelAI — MITRE ATT&CK Mapping Agent

Maps detected threats to the MITRE ATT&CK framework techniques and tactics.
"""

from typing import Dict, Any
# pyrefly: ignore [missing-import]
from loguru import logger

from agents.mitre_mapping.prompts import MITRE_MAPPING_SYSTEM, MITRE_MAPPING_USER


class MitreMappingAgent:
    """Maps threats to MITRE ATT&CK framework techniques."""

    def __init__(self, ai_client):
        self.ai_client = ai_client

    async def map_threat(self, threat: Dict[str, Any]) -> Dict[str, Any]:
        """Map a single detected threat to MITRE ATT&CK.

        Args:
            threat: Dict with attack_type, description, evidence, source_ip, target.

        Returns:
            Dict with technique_id, technique_name, tactic, description, etc.
        """
        user_prompt = MITRE_MAPPING_USER.format(
            attack_type=threat.get("attack_type", "Unknown"),
            description=threat.get("description", "No description"),
            evidence=threat.get("evidence", "No evidence"),
            source_ip=threat.get("source_ip", "Unknown"),
            target=threat.get("target", "Unknown"),
        )

        messages = [
            {"role": "system", "content": MITRE_MAPPING_SYSTEM},
            {"role": "user", "content": user_prompt},
        ]

        try:
            result = await self.ai_client.chat_json(
                messages=messages,
                temperature=0.1,
                max_tokens=1024,
            )
            logger.info(
                f"MITRE mapped: {threat.get('attack_type')} → "
                f"{result.get('technique_id', 'Unknown')} ({result.get('technique_name', 'Unknown')})"
            )
            return result
        except Exception as e:
            logger.error(f"MITRE Mapping Agent error: {e}")
            return {
                "technique_id": "Unknown",
                "technique_name": "Mapping Failed",
                "tactic": "Unknown",
                "description": f"Failed to map: {str(e)}",
                "sub_technique_id": None,
                "sub_technique_name": None,
                "mitre_url": "https://attack.mitre.org/",
                "confidence": 0.0,
            }
