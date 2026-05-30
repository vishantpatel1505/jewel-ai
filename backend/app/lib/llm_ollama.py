"""Ollama — free local LLM (https://ollama.com)."""

from __future__ import annotations

import httpx

from app.lib.config import get_ollama_base_url, get_ollama_model


def chat_ollama(*, system: str, user: str, json_mode: bool = True) -> str:
    url = f"{get_ollama_base_url()}/api/chat"
    body = {
        "model": get_ollama_model(),
        "messages": [
            {"role": "system", "content": system},
            {"role": "user", "content": user},
        ],
        "stream": False,
    }
    if json_mode:
        body["format"] = "json"
    r = httpx.post(url, json=body, timeout=120.0)
    r.raise_for_status()
    data = r.json()
    return data.get("message", {}).get("content", "")
