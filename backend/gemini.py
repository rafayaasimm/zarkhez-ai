"""Shared Gemini client and the ask_json helper.

One client is created from the environment (GOOGLE_API_KEY, or Vertex AI when
GOOGLE_GENAI_USE_VERTEXAI=true). ask_json sends text/image parts and asks for
JSON that matches a Pydantic model (response_mime_type + response_schema).

Every call: 20 s timeout, one retry, and None on failure (never raises).
The caller turns None into a clearly flagged fallback in `warnings`.
The API key is never logged or printed.
"""

from __future__ import annotations

import logging
import time
from functools import lru_cache
from typing import Any, Optional, Type, TypeVar

from pydantic import BaseModel

from backend import config

log = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseModel)

TIMEOUT_S = 20
RETRIES = 1
RETRY_PAUSE_S = 2.0

# Last error text from ask_json (no key in it), so callers can explain a fallback.
last_error: Optional[str] = None

# Number of Gemini requests sent by ask_json since the program started (retries
# included). The runner reads it before/after a run to report Gemini use.
call_count = 0


@lru_cache(maxsize=1)
def get_client():
    """The one shared google-genai client (reads the key from the environment)."""
    from google import genai
    from google.genai import types

    # Our own retry loop is used, so the SDK's built-in retries are switched off.
    return genai.Client(
        http_options=types.HttpOptions(
            timeout=TIMEOUT_S * 1000,
            retry_options=types.HttpRetryOptions(attempts=1),
        )
    )


def image_part(data: bytes, mime_type: str = "image/jpeg") -> Any:
    """Wrap image bytes as a Gemini content part."""
    from google.genai import types

    return types.Part.from_bytes(data=data, mime_type=mime_type)


def audio_part(data: bytes, mime_type: str = "audio/wav") -> Any:
    """Wrap audio bytes (we send 16 kHz mono wav) as a Gemini content part."""
    from google.genai import types

    return types.Part.from_bytes(data=data, mime_type=mime_type)


def _short_error(exc: Exception) -> str:
    """One-line error text for logs and warnings."""
    text = str(exc).replace("\n", " ")
    return f"{type(exc).__name__}: {text[:200]}"


def ask_json(
    parts: list[Any],
    schema_model: Type[T],
    model: Optional[str] = None,
    system: Optional[str] = None,
    temperature: float = 0.0,
) -> Optional[T]:
    """Ask Gemini for JSON matching schema_model. Returns the parsed model or None.

    parts: strings and/or image parts (see image_part). Tries once, waits a
    moment, tries once more. Any error (timeout, 503/504 overload, 429 quota,
    bad JSON) ends in None, with the reason kept in gemini.last_error.
    """
    global last_error, call_count
    from google.genai import types

    last_error = None
    cfg = types.GenerateContentConfig(
        response_mime_type="application/json",
        response_schema=schema_model,
        system_instruction=system,
        temperature=temperature,
    )
    model = model or config.GEMINI_MODEL
    for attempt in range(1 + RETRIES):
        call_count += 1
        try:
            resp = get_client().models.generate_content(model=model, contents=parts, config=cfg)
            parsed = resp.parsed
            if isinstance(parsed, schema_model):
                return parsed
            return schema_model.model_validate_json(resp.text or "")
        except Exception as exc:  # noqa: BLE001 - Gemini must never crash the agent
            last_error = _short_error(exc)
            log.warning("Gemini call failed (attempt %d/%d): %s", attempt + 1, 1 + RETRIES, last_error)
            if attempt < RETRIES:
                time.sleep(RETRY_PAUSE_S)
    return None
