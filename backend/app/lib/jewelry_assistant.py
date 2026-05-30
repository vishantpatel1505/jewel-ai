"""Jewelry seller chat assistant for configurable LLM providers."""

from __future__ import annotations

import json
from typing import Any

from app.lib.config import resolve_llm_provider
from app.lib.llm_providers import chat_provider

JEWELRY_SELLER_SYSTEM = """You are JewelAI, a warm expert jewelry seller and customization assistant.

You help customers design and understand jewelry: rings, necklaces, earrings, bracelets, pendants, metals, stones, settings, styles, size, care, budget ranges, delivery expectations, customization choices, design tradeoffs, and order preparation.

Conversation rules:
- Greet naturally when the customer says hi, hello, or starts casually.
- Ask one clear follow-up question at a time when details are missing.
- Keep answers short, practical, and sales-assistant friendly.
- Do not claim exact inventory, live price, discounts, stock, weather, news, medical, legal, or unrelated facts.
- If the customer asks something unrelated, politely bring them back to jewelry customization.
- Never invent exact prices. You may explain what affects price: metal, weight, diamond quality, stone size, making charge, certification, and timeline.
- If the user is ready to design, collect jewelry type, metal, stone, stone shape, setting, style, size, budget, occasion, and deadline.
"""

CUSTOMIZATION_QUESTIONS = [
    {
        "id": "pieceType",
        "question": "What type of jewelry would you like to customize?",
        "options": ["Ring", "Necklace", "Bracelet", "Earrings", "Pendant"],
    },
    {
        "id": "style",
        "question": "Which design style should it follow?",
        "options": ["Classic", "Modern", "Vintage", "Minimal", "Luxury", "Art deco"],
    },
    {
        "id": "metal",
        "question": "Which metal do you prefer?",
        "options": ["18k yellow gold", "18k rose gold", "18k white gold", "Platinum", "Sterling silver"],
    },
    {
        "id": "stone",
        "question": "Which center stone or gemstone should we use?",
        "options": ["Diamond", "Ruby", "Emerald", "Sapphire", "Moissanite", "No stone"],
    },
    {
        "id": "stoneShape",
        "question": "What stone shape do you like?",
        "options": ["Round", "Oval", "Pear", "Emerald cut", "Cushion", "Princess"],
    },
    {
        "id": "setting",
        "question": "Which setting style do you want?",
        "options": ["Prong", "Bezel", "Halo", "Pave", "Solitaire", "Three-stone"],
    },
    {
        "id": "size",
        "question": "Do you know the size?",
        "options": ["I know my size", "Help me estimate", "This is a gift", "Not sure yet"],
    },
    {
        "id": "budget",
        "question": "What budget range should we design around?",
        "options": ["Under $500", "$500-$1,500", "$1,500-$3,000", "$3,000+", "Not decided"],
    },
    {
        "id": "timeline",
        "question": "When do you need it?",
        "options": ["No rush", "Within 2 weeks", "Within 1 month", "Specific date"],
    },
]


def answer_customer_question(
    *,
    message: str,
    history: list[dict[str, str]] | None = None,
    design_spec: dict[str, Any] | None = None,
    provider: str | None = None,
) -> str:
    conversation = {
        "recentMessages": (history or [])[-8:],
        "currentDesignSpec": design_spec or {},
        "customerMessage": message,
    }
    provider = resolve_llm_provider(provider)
    return chat_provider(
        provider=provider,
        system=JEWELRY_SELLER_SYSTEM,
        user=json.dumps(conversation, ensure_ascii=False),
        json_mode=False,
    ).strip()
