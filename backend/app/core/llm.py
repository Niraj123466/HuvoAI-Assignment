"""
Thin wrapper around the Google Gemini SDK.
Nothing else in the codebase should import google.genai directly —
all LLM calls go through call_llm() or call_llm_structured() here.
This makes provider-swapping and mocking straightforward.
"""

import os
from pathlib import Path
from typing import Any

from google import genai
from google.genai import types
from pydantic import BaseModel

# Load .env automatically if present (handy for local dev and tests)
try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent.parent.parent / ".env")
except ImportError:
    pass

# ---------------------------------------------------------------------------
# Configuration — change model names here only, nowhere else in the codebase.
# ---------------------------------------------------------------------------

# Primary chat model — confirmed available on free tier with this key.
# Model names change over time; keep this as the single config point.
CHAT_MODEL = os.getenv("GEMINI_CHAT_MODEL", "gemini-2.5-flash")

# Analytics model — using same model; swap to a lighter one if rate-limited.
ANALYTICS_MODEL = os.getenv("GEMINI_ANALYTICS_MODEL", "gemini-2.5-flash")

# ---------------------------------------------------------------------------
# Gemini client — lazily initialised on first use so the module can be
# imported without GOOGLE_API_KEY set (e.g. during test collection).
# ---------------------------------------------------------------------------
_client: genai.Client | None = None


def _get_client() -> genai.Client:
    """Return the singleton Gemini client, initialising it on first call."""
    global _client
    if _client is None:
        api_key = os.environ.get("GOOGLE_API_KEY")
        if not api_key:
            raise RuntimeError(
                "GOOGLE_API_KEY environment variable is not set. "
                "Copy backend/.env.example to backend/.env and add your key."
            )
        _client = genai.Client(api_key=api_key)
    return _client


def _build_contents(messages: list[dict[str, str]]) -> list[types.Content]:
    """
    Convert our internal message list format:
        [{"role": "user"|"model", "text": "..."}]
    into the google-genai SDK's Content objects.
    """
    contents: list[types.Content] = []
    for msg in messages:
        role = msg["role"]  # "user" or "model"
        text = msg["text"]
        contents.append(
            types.Content(
                role=role,
                parts=[types.Part(text=text)],
            )
        )
    return contents


def call_llm(
    messages: list[dict[str, str]],
    system_prompt: str,
    tools: list[types.Tool] | None = None,
) -> types.GenerateContentResponse:
    """
    Send a conversation to the Gemini chat model.

    Args:
        messages: list of {"role": "user"|"model", "text": "..."} dicts.
        system_prompt: the system instruction string.
        tools: optional list of Gemini Tool objects for function calling.

    Returns:
        The raw GenerateContentResponse so callers can inspect candidates,
        function calls, etc.
    """
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        tools=tools or [],
        # Disable automatic function calling so we handle the function-call/
        # result loop explicitly in the chat router (gives us full control).
        automatic_function_calling=types.AutomaticFunctionCallingConfig(
            disable=True
        ),
    )
    response = _get_client().models.generate_content(
        model=CHAT_MODEL,
        contents=_build_contents(messages),
        config=config,
    )
    return response


def call_llm_structured(
    messages: list[dict[str, str]],
    system_prompt: str,
    response_schema: type[BaseModel],
) -> dict[str, Any]:
    """
    Send a conversation to the Gemini analytics model requesting a JSON response
    that conforms to response_schema (a Pydantic BaseModel subclass).

    Uses response_mime_type="application/json" + response_schema to guarantee
    structured output rather than fragile JSON-in-prose parsing.

    Returns:
        A dict parsed from the guaranteed-valid JSON response.
    """
    config = types.GenerateContentConfig(
        system_instruction=system_prompt,
        response_mime_type="application/json",
        response_schema=response_schema,
    )
    response = _get_client().models.generate_content(
        model=ANALYTICS_MODEL,
        contents=_build_contents(messages),
        config=config,
    )
    # The SDK guarantees valid JSON matching the schema; parse it.
    import json

    return json.loads(response.text)
