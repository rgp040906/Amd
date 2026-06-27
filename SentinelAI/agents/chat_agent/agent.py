"""
SentinelAI — Chat Agent

Conversational AI assistant for security analysts to ask questions about
detected threats, get explanations, and generate documents.
"""

from typing import Dict, Any, List, Optional
from loguru import logger

from agents.chat_agent.prompts import CHAT_SYSTEM, CHAT_WITH_CONTEXT


class ChatAgent:
    """Conversational AI assistant for security Q&A."""

    def __init__(self, ai_client):
        self.ai_client = ai_client

    def _build_context_prompt(self, incident_data: Optional[Dict[str, Any]]) -> str:
        """Build context prompt from incident data if available."""
        if not incident_data:
            return ""

        threats = incident_data.get("threats", [])
        threats_summary = "\n".join(
            f"- {t.get('attack_type', 'Unknown')}: {t.get('description', 'N/A')}"
            for t in threats[:5]
        ) or "No threats available."

        mitre_summary = "\n".join(
            f"- {t.get('mitre_technique_id', 'N/A')} ({t.get('mitre_technique_name', 'N/A')})"
            for t in threats[:5]
            if t.get("mitre_technique_id")
        ) or "No MITRE mappings available."

        ir_data = incident_data.get("incident_response", {})
        ir_summary = ""
        if isinstance(ir_data, dict):
            for key in ["containment", "recommendations"]:
                items = ir_data.get(key, [])
                if isinstance(items, list):
                    ir_summary += f"\n{key.title()}: {'; '.join(str(i) for i in items[:2])}"

        return CHAT_WITH_CONTEXT.format(
            summary=incident_data.get("summary", "No summary available"),
            severity=incident_data.get("overall_severity", "unknown").upper(),
            risk_score=incident_data.get("risk_score", 0),
            threats_summary=threats_summary,
            mitre_summary=mitre_summary,
            ir_summary=ir_summary or "No IR plan available.",
        )

    async def chat(
        self,
        user_message: str,
        chat_history: List[Dict[str, str]],
        incident_data: Optional[Dict[str, Any]] = None,
    ) -> str:
        """Process a user chat message and generate a response.

        Args:
            user_message: The user's question/message.
            chat_history: Previous messages in the conversation.
            incident_data: Optional incident context for the conversation.

        Returns:
            The AI assistant's response text.
        """
        # Build system prompt with optional context
        system_prompt = CHAT_SYSTEM
        context = self._build_context_prompt(incident_data)
        if context:
            system_prompt += "\n\n" + context

        # Build messages list
        messages = [{"role": "system", "content": system_prompt}]

        # Add chat history (last 20 messages to stay within context limits)
        for msg in chat_history[-20:]:
            messages.append({
                "role": msg.get("role", "user"),
                "content": msg.get("content", ""),
            })

        # Add current user message
        messages.append({"role": "user", "content": user_message})

        try:
            response = await self.ai_client.chat(
                messages=messages,
                temperature=0.5,
                max_tokens=2048,
            )
            logger.info(f"Chat response generated ({len(response)} chars)")
            return response
        except Exception as e:
            logger.error(f"Chat Agent error: {e}")
            return (
                "I'm sorry, I encountered an error processing your question. "
                f"Please try again. Error: {str(e)}"
            )
