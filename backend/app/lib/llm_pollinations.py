"""Pollinations text LLM integration for free cloud text generation."""

from __future__ import annotations

import httpx
from urllib.parse import quote

from app.lib.config import get_pollinations_api_key, get_pollinations_base_url


def chat_pollinations(*, system: str, user: str) -> str:
    prompt = f"System:\n{system}\n\nUser:\n{user}"
    encoded = quote(prompt, safe="")
    url = f"{get_pollinations_base_url().rstrip('/')}/text/{encoded}"
    headers: dict[str, str] = {}
    api_key = get_pollinations_api_key()
    if api_key:
        headers["Authorization"] = f"Bearer {api_key}"

    try:
        response = httpx.get(url, headers=headers, timeout=120.0)
        response.raise_for_status()
    except httpx.RequestError as exc:
        raise RuntimeError(f"Pollinations request failed: {exc}") from exc
    except httpx.HTTPStatusError as exc:
        message = exc.response.text.strip() or exc.response.reason_phrase
        raise RuntimeError(f"Pollinations service returned {exc.response.status_code}: {message}") from exc

    text = (response.text or "").strip()
    if not text:
        raise RuntimeError("Pollinations returned an empty response.")
    return text
