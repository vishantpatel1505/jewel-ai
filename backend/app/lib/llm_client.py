"""LLM enrichment + merge helpers (free providers via llm_providers)."""

from __future__ import annotations

from typing import Any

from app.lib.llm_providers import enrich_with_llm

__all__ = ["enrich_with_llm", "merge_llm_into_design_spec"]


def merge_llm_into_design_spec(
    baseline: dict[str, Any],
    llm_result: dict[str, Any] | None,
) -> dict[str, Any]:
    """Overlay LLM designSpec fields onto rule-based baseline."""
    if not llm_result:
        return baseline

    partial = llm_result.get("designSpec")
    if not isinstance(partial, dict):
        return baseline

    merged = dict(baseline)

    for key in ("pieceType", "style", "metal", "setting", "occasion", "timeline"):
        val = partial.get(key)
        if isinstance(val, str) and val.strip():
            merged[key] = val.strip()

    stone = partial.get("stone")
    if isinstance(stone, dict):
        base_stone = dict(merged.get("stone") or {})
        if isinstance(stone.get("type"), str) and stone["type"].strip():
            base_stone["type"] = stone["type"].strip()
        if isinstance(stone.get("shape"), str) and stone["shape"].strip():
            base_stone["shape"] = stone["shape"].strip()
        merged["stone"] = base_stone

    budget = partial.get("budget")
    if isinstance(budget, dict):
        b = dict(merged.get("budget") or {})
        if isinstance(budget.get("min"), (int, float)):
            b["min"] = budget["min"]
        if isinstance(budget.get("max"), (int, float)):
            b["max"] = budget["max"]
        merged["budget"] = b

    return merged
