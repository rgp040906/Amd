import asyncio
import os
import sys
from dotenv import load_dotenv

# Load parent env variables first to get the valid API key
load_dotenv(r"c:\Users\Guru Prasanna\Documents\AMD project\.env")

# Add project root to path
sys.path.insert(0, r"c:\Users\Guru Prasanna\Documents\AMD project\SentinelAI")

from backend.src.ai.client import ai_client
from agents.threat_detection.agent import ThreatDetectionAgent
from agents.mitre_mapping.agent import MitreMappingAgent
from agents.severity.agent import SeverityAgent
from agents.incident_response.agent import IncidentResponseAgent
from agents.report_generator.agent import ReportGeneratorAgent
from agents.chat_agent.agent import ChatAgent

async def run_diagnostics():
    print("=================== SentinelAI Diagnostics ===================")
    print("Fireworks API Key:", os.environ.get("FIREWORKS_API_KEY"))
    print("Fireworks Model:", os.environ.get("FIREWORKS_MODEL"))
    
    # 1. Threat Detection Agent
    print("\n--- 1. Testing Threat Detection Agent ---")
    log_content = (
        "Jun 27 10:10:01 server sshd[1234]: Failed password for root from 192.168.1.10 port 52341 ssh2\n"
        "Jun 27 10:10:05 server sshd[1235]: Failed password for root from 192.168.1.10 port 52342 ssh2\n"
        "Jun 27 10:10:09 server sshd[1236]: Failed password for root from 192.168.1.10 port 52343 ssh2\n"
        "Jun 27 10:10:15 server sshd[1237]: Accepted password for root from 192.168.1.10 port 52344 ssh2\n"
    )
    threat_agent = ThreatDetectionAgent(ai_client)
    threats_out = await threat_agent.analyze(log_content, "auth.log", "auth.log")
    print("[SUCCESS] Threat Detection output:")
    print(threats_out)
    
    threats = threats_out.get("threats", [])
    if not threats:
        print("[WARNING] No threats detected. Diagnostics cannot proceed with downstream components.")
        return
        
    threat = threats[0]
    
    # 2. MITRE Mapping Agent
    print("\n--- 2. Testing MITRE Mapping Agent ---")
    mitre_agent = MitreMappingAgent(ai_client)
    mitre_out = await mitre_agent.map_threat(threat)
    print("[SUCCESS] MITRE Mapping output:")
    print(mitre_out)
    
    # 3. Severity Agent
    print("\n--- 3. Testing Severity Agent ---")
    severity_agent = SeverityAgent(ai_client)
    severity_out = await severity_agent.assess(threat, mitre_out)
    print("[SUCCESS] Severity Assessment output:")
    print(severity_out)
    
    # 4. Incident Response Agent
    print("\n--- 4. Testing Incident Response Agent ---")
    combined_analysis = {
        "threats": [threat],
        "mitre_mappings": [mitre_out],
        "severities": [severity_out],
        "overall_severity": severity_out.get("severity", "medium"),
    }
    ir_agent = IncidentResponseAgent(ai_client)
    ir_out = await ir_agent.generate_response(combined_analysis)
    print("[SUCCESS] Incident Response output:")
    print(ir_out)
    
    # 5. Report Generator Agent
    print("\n--- 5. Testing Report Generator Agent ---")
    full_analysis = {
        **combined_analysis,
        "incident_response": ir_out,
        "filename": "auth.log",
        "log_type": "auth.log",
        "risk_score": 75.0,
    }
    report_agent = ReportGeneratorAgent(ai_client)
    report_out = await report_agent.generate_report(full_analysis)
    print("[SUCCESS] Report Generator output:")
    print(report_out)
    
    # 6. Chat Agent
    print("\n--- 6. Testing Chat Agent ---")
    chat_agent = ChatAgent(ai_client)
    chat_history = [
        {"role": "user", "content": "Tell me about this incident."},
        {"role": "assistant", "content": "We detected an SSH brute force attack that succeeded."}
    ]
    chat_out = await chat_agent.chat(
        user_message="What mitigation steps should we prioritize first?",
        chat_history=chat_history,
        incident_data={
            "summary": "SSH brute force leading to root access.",
            "overall_severity": "critical",
            "risk_score": 95.0,
            "threats": [
                {
                    "attack_type": "SSH Brute Force",
                    "description": "Brute force password cracking attempt.",
                    "mitre_technique_id": "T1110",
                    "mitre_technique_name": "Brute Force"
                }
            ],
            "incident_response": ir_out
        }
    )
    print("[SUCCESS] Chat Agent response:")
    print(chat_out)
    
    print("\n=================== Diagnostics Completed Successfully! ===================")

if __name__ == "__main__":
    asyncio.run(run_diagnostics())
