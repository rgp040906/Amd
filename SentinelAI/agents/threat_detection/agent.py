"""
SentinelAI — Threat Detection Agent

Analyzes log files to detect security threats, attacks, and suspicious activity.
"""

from typing import Dict, Any
from loguru import logger

from agents.threat_detection.prompts import THREAT_DETECTION_SYSTEM, THREAT_DETECTION_USER
from agents.threat_detection.parsers import preprocess_log, LogParser


class ThreatDetectionAgent:
    """Detects threats in uploaded log files using AI analysis."""

    def __init__(self, ai_client):
        self.ai_client = ai_client

    async def analyze(
        self,
        log_content: str,
        log_type: str,
        filename: str = "unknown",
    ) -> Dict[str, Any]:
        """Analyze log content for security threats.

        Args:
            log_content: Raw log file content.
            log_type: Type of log (auth.log, syslog, apache.log, etc.).
            filename: Original filename for context.

        Returns:
            Dict with 'threats' list, 'summary', 'total_threats_found'.
        """
        # Auto-detect log type if generic
        if log_type in ("generic", "txt", "unknown"):
            log_type = LogParser.detect_log_type(log_content, filename)
            logger.info(f"Auto-detected log type: {log_type}")

        # Preprocess to extract suspicious lines and reduce token usage
        processed_content, total_lines = preprocess_log(log_content, log_type)
        logger.info(f"Preprocessed {total_lines} lines → {len(processed_content.split(chr(10)))} lines for analysis")

        # Build the prompt
        user_prompt = THREAT_DETECTION_USER.format(
            log_type=log_type,
            filename=filename,
            log_content=processed_content,
        )

        messages = [
            {"role": "system", "content": THREAT_DETECTION_SYSTEM},
            {"role": "user", "content": user_prompt},
        ]

        # Call AI
        try:
            result = await self.ai_client.chat_json(
                messages=messages,
                temperature=0.2,
                max_tokens=4096,
            )
            result["log_lines_analyzed"] = total_lines
            return result
        except Exception as e:
            logger.error(f"Threat Detection Agent error: {e}")
            raise RuntimeError(f"Threat Detection Agent failed: {str(e)}") from e
