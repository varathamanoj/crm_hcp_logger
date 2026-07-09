"""
Thin wrapper around the Groq SDK.

Every tool goes through `complete_json`, which forces the model to
return parseable JSON matching a caller-supplied shape description.
Keeping this in one place means retries / model swaps / logging only
need to be implemented once.
"""
from __future__ import annotations

import json
import logging

from groq import Groq

from app.config import get_settings

logger = logging.getLogger(__name__)
settings = get_settings()

_client: Groq | None = None


def get_client() -> Groq:
    global _client
    if _client is None:
        if not settings.groq_api_key:
            raise RuntimeError(
                "GROQ_API_KEY is not set. Create a key at "
                "https://console.groq.com/keys and add it to backend/.env"
            )
        _client = Groq(api_key=settings.groq_api_key)
    return _client


def complete_json(
    system_prompt: str,
    user_prompt: str,
    model: str | None = None,
    temperature: float = 0.2,
) -> dict:
    """
    Calls the Groq chat completion endpoint in JSON mode and returns a
    parsed dict. Raises ValueError if the model does not return valid JSON.
    """
    client = get_client()
    response = client.chat.completions.create(
        model=model or settings.groq_model,
        temperature=temperature,
        response_format={"type": "json_object"},
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    raw = response.choices[0].message.content
    try:
        return json.loads(raw)
    except json.JSONDecodeError as exc:
        logger.error("Model returned non-JSON output: %s", raw)
        raise ValueError(f"LLM did not return valid JSON: {exc}") from exc


def complete_text(
    system_prompt: str,
    user_prompt: str,
    model: str | None = None,
    temperature: float = 0.4,
) -> str:
    """Plain text completion, used for conversational QUESTION replies."""
    client = get_client()
    response = client.chat.completions.create(
        model=model or settings.groq_model,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
    )
    return response.choices[0].message.content
