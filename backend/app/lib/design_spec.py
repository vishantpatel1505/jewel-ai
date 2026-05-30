"""Build structured design specs and image prompts from user text + answers."""

from __future__ import annotations

from typing import Any


def build_design_spec_from_input(
    *,
    prompt: str,
    answers: dict[str, Any] | None,
    ring_size: dict[str, Any] | None,
    aspect_ratio: str,
    session_id: str,
) -> dict[str, Any]:
    a = answers or {}
    p = (prompt or "").strip()

    spec = {
        "sessionId": session_id,
        "aspectRatio": aspect_ratio or "1:1",
        "pieceType": _safe_str(a.get("pieceType")) or _infer_piece_type(p) or "ring",
        "style": _safe_str(a.get("style")) or _infer_style(p) or "classic",
        "metal": _safe_str(a.get("metal")) or _infer_metal(p) or "18k yellow gold",
        "stone": {
            "type": _safe_str(a.get("stoneType")) or _infer_stone_type(p) or "diamond",
            "shape": _safe_str(a.get("stoneShape")) or _infer_stone_shape(p) or "oval",
        },
        "setting": _safe_str(a.get("setting")) or _infer_setting(p) or "prong",
        "budget": {
            "min": a.get("budgetMin") if isinstance(a.get("budgetMin"), (int, float)) else None,
            "max": a.get("budgetMax") if isinstance(a.get("budgetMax"), (int, float)) else None,
        },
        "occasion": _safe_str(a.get("occasion")),
        "timeline": _safe_str(a.get("timeline")),
        "ringSize": ring_size,
        
        # Advanced Replica Parameters
        "lighting": _safe_str(a.get("lighting")),
        "position": _safe_str(a.get("position")),
        "halo": _safe_str(a.get("halo")),
        "sideStones": _safe_str(a.get("sideStones")),
        "finish": _safe_str(a.get("finish")),
        "view": _safe_str(a.get("view")),
        
        "freeText": p,
    }
    return spec


def build_prompts_for_outputs(design_spec: dict[str, Any], outputs: list[str]) -> dict[str, str]:
    stone = design_spec.get("stone") or {}
    base = [
        f"{design_spec.get('pieceType', 'ring')} jewelry design",
        f"metal: {design_spec.get('metal', '')}",
        f"gemstone: {stone.get('type', '')}, shape: {stone.get('shape', '')}",
        f"setting: {design_spec.get('setting', '')}",
        f"style: {design_spec.get('style', '')}",
    ]

    # Append advanced parameters if they are set to non-default values
    for key in ("lighting", "position", "halo", "sideStones", "finish", "view"):
        val = design_spec.get(key)
        if val and val.strip().lower() not in ("original", "none", "any", "skip"):
            base.append(f"{key}: {val.strip()}")

    budget = design_spec.get("budget") or {}
    if budget.get("min") or budget.get("max"):
        base.append(f"budget: {budget.get('min', '?')}-{budget.get('max', '?')}")
    if design_spec.get("occasion"):
        base.append(f"occasion: {design_spec['occasion']}")

    prompts: dict[str, str] = {}

    if "photoreal" in outputs:
        prompts["photoreal"] = ", ".join(
            base
            + [
                "high detail product photography",
                "studio softbox lighting",
                "white seamless background",
                "sharp focus",
                "realistic reflections on metal",
                "do not include text or watermark",
            ]
        )

    if "sketch" in outputs:
        prompts["sketch"] = ", ".join(
            base
            + [
                "technical jewelry sketch",
                "clean line art",
                "front view and side view",
                "white background",
                "no shading (or minimal)",
                "do not include text or watermark",
            ]
        )

    return prompts


def _safe_str(v: Any) -> str | None:
    if not isinstance(v, str):
        return None
    s = v.strip()
    return s if s else None


def _includes_any(text: str, words: list[str]) -> bool:
    t = text.lower()
    return any(w in t for w in words)


def _infer_piece_type(prompt: str) -> str | None:
    if not prompt:
        return None
    if _includes_any(prompt, ["ring", "engagement"]):
        return "ring"
    if _includes_any(prompt, ["necklace", "pendant"]):
        return "necklace"
    if _includes_any(prompt, ["earring", "stud", "hoop"]):
        return "earrings"
    if _includes_any(prompt, ["bracelet", "bangle"]):
        return "bracelet"
    return None


def _infer_metal(prompt: str) -> str | None:
    p = prompt.lower()
    if "rose gold" in p:
        return "18k rose gold"
    if "white gold" in p:
        return "18k white gold"
    if "yellow gold" in p:
        return "18k yellow gold"
    if "platinum" in p:
        return "platinum"
    if "silver" in p:
        return "sterling silver"
    return None


def _infer_stone_type(prompt: str) -> str | None:
    p = prompt.lower()
    for name in ("diamond", "emerald", "sapphire", "ruby", "opal"):
        if name in p:
            return name
    return None


def _infer_stone_shape(prompt: str) -> str | None:
    p = prompt.lower()
    for shape in ("round", "oval", "pear", "cushion", "princess", "marquise"):
        if shape in p:
            return shape
    if "emerald cut" in p or "emerald-cut" in p:
        return "emerald cut"
    return None


def _infer_setting(prompt: str) -> str | None:
    p = prompt.lower()
    if "halo" in p:
        return "halo"
    if "bezel" in p:
        return "bezel"
    if "pavé" in p or "pave" in p:
        return "pavé"
    if "solitaire" in p:
        return "solitaire"
    if "three stone" in p or "three-stone" in p:
        return "three-stone"
    return None


def _infer_style(prompt: str) -> str | None:
    p = prompt.lower()
    if "art deco" in p or "art-deco" in p:
        return "art deco"
    if "vintage" in p:
        return "vintage"
    if "minimal" in p:
        return "modern minimal"
    if "luxury" in p:
        return "luxury"
    if "bold" in p:
        return "bold statement"
    return None
