"""
SentinelAI — Fireworks AI Client Wrapper

Shared AI client used by all agents to call the Fireworks AI chat completions API.
Uses the OpenAI-compatible interface for simplicity and portability.
"""

import json
import os
from typing import Optional, List, Dict, Any

from openai import AsyncOpenAI
from loguru import logger

from backend.src.core.config import settings


class FireworksClient:
    """Async wrapper around the Fireworks AI API using OpenAI-compatible SDK."""

    def __init__(
        self,
        api_key: Optional[str] = None,
        model: Optional[str] = None,
    ):
        self.api_key = api_key or settings.FIREWORKS_API_KEY
        self.model = model or settings.FIREWORKS_MODEL
        self.client = AsyncOpenAI(
            api_key=self.api_key,
            base_url="https://api.fireworks.ai/inference/v1",
        )

    async def chat(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.3,
        max_tokens: int = 4096,
        response_format: Optional[Dict[str, str]] = None,
    ) -> str:
        """Send a chat completion request to Fireworks AI.

        Args:
            messages: List of message dicts with 'role' and 'content'.
            temperature: Controls randomness (0.0 = deterministic, 1.0 = creative).
            max_tokens: Maximum tokens in the response.
            response_format: Optional format constraint (e.g., {"type": "json_object"}).

        Returns:
            The assistant's response text.
        """
        try:
            kwargs = {
                "model": self.model,
                "messages": messages,
                "temperature": temperature,
                "max_tokens": max_tokens,
            }
            if response_format:
                kwargs["response_format"] = response_format

            completion = await self.client.chat.completions.create(**kwargs)
            response = completion.choices[0].message.content
            logger.debug(f"Fireworks AI response ({len(response)} chars)")
            return response

        except Exception as e:
            logger.error(f"Fireworks AI API error: {e}")
            raise

    async def chat_json(
        self,
        messages: List[Dict[str, str]],
        temperature: float = 0.2,
        max_tokens: int = 4096,
    ) -> Dict[str, Any]:
        """Send a chat request and parse the response as JSON.

        Args:
            messages: List of message dicts.
            temperature: Controls randomness.
            max_tokens: Maximum tokens.

        Returns:
            Parsed JSON dict from the response.

        Raises:
            json.JSONDecodeError: If the response isn't valid JSON.
        """
        response = await self.chat(
            messages=messages,
            temperature=temperature,
            max_tokens=max_tokens,
            response_format={"type": "json_object"},
        )

        # Try to parse JSON from the response
        try:
            return json.loads(response)
        except json.JSONDecodeError:
            # Try to extract JSON from markdown code blocks
            if "```json" in response:
                json_str = response.split("```json")[1].split("```")[0].strip()
                return json.loads(json_str)
            elif "```" in response:
                json_str = response.split("```")[1].split("```")[0].strip()
                return json.loads(json_str)
            raise


# Singleton client instance
ai_client = FireworksClient()
