"""Shared LLM prompt + JSON parsing + provider dispatch."""

from __future__ import annotations

import json
import logging
import re
from typing import Any

from app.lib.config import resolve_llm_provider

logger = logging.getLogger(__name__)

SYSTEM_PROMPT = """You are an expert jewelry design assistant for a luxury jewelry e-commerce website.

Your job:
1. Understand what the customer wants from their message and any form answers.
2. Return a structured design specification (JSON).
3. Write a short, warm assistant reply (2-4 sentences).
4. Suggest 0-3 follow-up questions ONLY if important details are missing (budget, ring size, stone type, occasion).

Rules:
- Never invent exact prices or stock availability.
- Ring sizes: if customer gave US/UK/EU/mm, keep them; do not contradict.
- Be specific about metal (e.g. "18k rose gold" not just "gold").
- Concept images are previews only — not final CAD.

Respond with valid JSON only, matching this schema:
{
  "assistantReply": "string",
  "followUpQuestions": ["string"],
  "designSpec": {
    "pieceType": "ring|necklace|earrings|bracelet|pendant",
    "style": "string",
    "metal": "string",
    "stone": { "type": "string", "shape": "string" },
    "setting": "string",
    "occasion": "string or null",
    "timeline": "string or null",
    "budget": { "min": number or null, "max": number or null }
  }
}
"""


def parse_llm_json(raw: str) -> dict[str, Any]:
    text = (raw or "").strip()
    if not text:
        raise ValueError("Empty LLM response")

    fence = re.search(r"```(?:json)?\s*([\s\S]*?)```", text)
    if fence:
        text = fence.group(1).strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        start = text.find("{")
        end = text.rfind("}")
        if start >= 0 and end > start:
            return json.loads(text[start : end + 1])
        raise


def chat_provider(*, provider: str, system: str, user: str, json_mode: bool = True) -> str:
    provider = str(provider or "ollama").strip().lower()

    try:
        if provider == "ollama":
            from app.lib.llm_ollama import chat_ollama

            return chat_ollama(system=system, user=user, json_mode=json_mode)

        if provider == "pollinations":
            from app.lib.llm_pollinations import chat_pollinations

            return chat_pollinations(system=system, user=user)

        if provider == "mock":
            if json_mode:
                return json.dumps(
                    {
                        "assistantReply": "This is a mock LLM response.",
                        "followUpQuestions": [],
                        "designSpec": {},
                    },
                    ensure_ascii=False,
                )
            return "This is a mock LLM response."
    except Exception as exc:
        raise RuntimeError(f"LLM provider '{provider}' failed: {exc}") from exc

    raise ValueError(f"Unsupported LLM provider: {provider}")


def chat_with_provider(
    *,
    provider: str,
    user_payload: dict[str, Any],
) -> dict[str, Any]:
    user_text = json.dumps(user_payload, ensure_ascii=False)
    raw = chat_provider(provider=provider, system=SYSTEM_PROMPT, user=user_text, json_mode=True)
    try:
        return parse_llm_json(raw)
    except ValueError as exc:
        raise ValueError(
            f"Failed to parse LLM response from provider '{provider}': {exc}\nRaw output:\n{raw}"
        ) from exc


def enrich_with_llm(
    *,
    prompt: str,
    answers: dict[str, Any],
    ring_size: dict[str, Any] | None,
    force_provider: str | None = None,
) -> dict[str, Any] | None:
    provider = force_provider or resolve_llm_provider()
    payload = {
        "customerPrompt": prompt,
        "formAnswers": answers,
        "ringSize": ring_size,
    }
    return chat_with_provider(provider=provider, user_payload=payload)
