import asyncio
import os
import sys
from dotenv import load_dotenv

# Load env variables first
load_dotenv(r"c:\Users\Guru Prasanna\Documents\AMD project\.env")

# Add project root to path for backend/agents imports
sys.path.insert(0, r"c:\Users\Guru Prasanna\Documents\AMD project\SentinelAI")

from backend.src.ai.client import ai_client
from agents.threat_detection.agent import ThreatDetectionAgent

async def main():
    print("Fireworks API Key:", os.environ.get("FIREWORKS_API_KEY"))
    print("Fireworks Model:", os.environ.get("FIREWORKS_MODEL"))
    
    # Try a simple chat first
    try:
        print("\n--- Testing simple chat ---")
        simple_res = await ai_client.chat([
            {"role": "user", "content": "Say hello!"}
        ])
        print("Simple response:", simple_res)
    except Exception as e:
        print("Simple chat failed:", e)

    # Try a json chat with response_format
    try:
        print("\n--- Testing chat_json ---")
        json_res = await ai_client.chat_json([
            {"role": "user", "content": "Respond with a JSON object: {\"message\": \"hello\"}"}
        ])
        print("JSON response:", json_res)
    except Exception as e:
        print("JSON chat failed:", e)

    # Try running the actual threat agent
    try:
        print("\n--- Testing Threat Detection Agent ---")
        agent = ThreatDetectionAgent(ai_client)
        log_content = (
            "Jun 27 10:10:01 server sshd[1234]: Failed password for root from 192.168.1.10 port 52341 ssh2\n"
            "Jun 27 10:10:05 server sshd[1235]: Failed password for root from 192.168.1.10 port 52342 ssh2\n"
            "Jun 27 10:10:09 server sshd[1236]: Failed password for root from 192.168.1.10 port 52343 ssh2\n"
            "Jun 27 10:10:15 server sshd[1237]: Accepted password for root from 192.168.1.10 port 52344 ssh2\n"
        )
        threats = await agent.analyze(log_content, "auth.log", "auth.log")
        print("Detected threats:", threats)
    except Exception as e:
        print("Threat agent failed:", e)

if __name__ == "__main__":
    asyncio.run(main())
