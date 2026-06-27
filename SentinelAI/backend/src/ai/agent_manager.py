"""
SentinelAI — Agent Manager (Orchestrator)

Controls the full analysis pipeline by coordinating all AI agents
in sequence: Threat Detection → MITRE Mapping → Severity → Incident Response → Report.
"""

from typing import Dict, Any, List
from loguru import logger

from backend.src.ai.client import ai_client
from agents.threat_detection.agent import ThreatDetectionAgent
from agents.mitre_mapping.agent import MitreMappingAgent
from agents.severity.agent import SeverityAgent
from agents.incident_response.agent import IncidentResponseAgent
from agents.report_generator.agent import ReportGeneratorAgent


class AgentManager:
    """Orchestrates the full AI analysis pipeline."""

    def __init__(self):
        self.threat_agent = ThreatDetectionAgent(ai_client)
        self.mitre_agent = MitreMappingAgent(ai_client)
        self.severity_agent = SeverityAgent(ai_client)
        self.ir_agent = IncidentResponseAgent(ai_client)
        self.report_agent = ReportGeneratorAgent(ai_client)

    async def run_full_analysis(
        self,
        log_content: str,
        log_type: str,
        filename: str,
    ) -> Dict[str, Any]:
        """Execute the full analysis pipeline on uploaded log content.

        Pipeline:
            1. Threat Detection — identify attacks in the log
            2. MITRE Mapping — map each attack to ATT&CK framework
            3. Severity Assessment — classify each threat's severity
            4. Incident Response — generate containment/recovery plan
            5. Report Generation — compile executive + technical report

        Args:
            log_content: Raw text content of the uploaded log file.
            log_type: Type of log (auth.log, syslog, apache.log, firewall.log, etc.).
            filename: Original filename for context.

        Returns:
            Complete analysis dict with all agent outputs.
        """
        logger.info(f"Starting full analysis for {filename} (type: {log_type})")

        # Step 1: Threat Detection
        logger.info("Step 1/5: Running Threat Detection Agent...")
        threats = await self.threat_agent.analyze(log_content, log_type)
        logger.info(f"  → Detected {len(threats.get('threats', []))} threats")

        if not threats.get("threats"):
            logger.info("No threats detected. Returning clean result.")
            return {
                "threats": [],
                "mitre_mappings": [],
                "severities": [],
                "incident_response": {
                    "containment": "No threats detected — no action required.",
                    "eradication": "N/A",
                    "recovery": "N/A",
                    "recommendations": "Continue monitoring logs regularly.",
                    "best_practices": "Maintain up-to-date security configurations.",
                },
                "report": {
                    "executive_summary": f"Analysis of {filename} completed. No security threats were detected.",
                    "technical_details": "The log file was analyzed and no malicious activity was found.",
                    "risk_score": 0.0,
                },
                "overall_severity": "low",
                "risk_score": 0.0,
            }

        # Step 2: MITRE Mapping
        logger.info("Step 2/5: Running MITRE Mapping Agent...")
        mitre_results = []
        for threat in threats["threats"]:
            mapping = await self.mitre_agent.map_threat(threat)
            mitre_results.append(mapping)
        logger.info(f"  → Mapped {len(mitre_results)} threats to MITRE ATT&CK")

        # Step 3: Severity Assessment
        logger.info("Step 3/5: Running Severity Agent...")
        severity_results = []
        for threat, mitre in zip(threats["threats"], mitre_results):
            severity = await self.severity_agent.assess(threat, mitre)
            severity_results.append(severity)
        logger.info(f"  → Classified {len(severity_results)} threat severities")

        # Determine overall severity (highest found)
        severity_order = {"critical": 4, "high": 3, "medium": 2, "low": 1, "unknown": 0}
        overall_severity = max(
            [s.get("severity", "unknown") for s in severity_results],
            key=lambda x: severity_order.get(x, 0),
        )

        # Calculate risk score (0-100)
        risk_scores = {
            "critical": 95,
            "high": 75,
            "medium": 50,
            "low": 25,
            "unknown": 10,
        }
        threat_scores = [risk_scores.get(s.get("severity", "unknown"), 10) for s in severity_results]
        risk_score = min(100.0, sum(threat_scores) / len(threat_scores) * (1 + 0.1 * len(threat_scores)))

        # Step 4: Incident Response
        logger.info("Step 4/5: Running Incident Response Agent...")
        combined_analysis = {
            "threats": threats["threats"],
            "mitre_mappings": mitre_results,
            "severities": severity_results,
            "overall_severity": overall_severity,
        }
        ir_result = await self.ir_agent.generate_response(combined_analysis)
        logger.info("  → Incident response plan generated")

        # Step 5: Report Generation
        logger.info("Step 5/5: Running Report Generator Agent...")
        full_analysis = {
            **combined_analysis,
            "incident_response": ir_result,
            "filename": filename,
            "log_type": log_type,
            "risk_score": risk_score,
        }
        report = await self.report_agent.generate_report(full_analysis)
        logger.info("  → Report generated successfully")

        # Compile final result
        result = {
            "threats": threats["threats"],
            "mitre_mappings": mitre_results,
            "severities": severity_results,
            "incident_response": ir_result,
            "report": report,
            "overall_severity": overall_severity,
            "risk_score": round(risk_score, 1),
        }

        logger.info(
            f"Analysis complete: {len(threats['threats'])} threats, "
            f"severity={overall_severity}, risk_score={risk_score:.1f}"
        )
        return result


# Singleton
agent_manager = AgentManager()
