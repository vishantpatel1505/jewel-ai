"""
Pollinations.ai image generation — free, no API key required.

IMPORTANT: Pollinations free tier returns 402 for prompts > ~200 chars in the URL.
Keep all prompts short and focused.
"""

from __future__ import annotations

import base64
import logging
from typing import Any
from urllib.parse import quote

import httpx

logger = logging.getLogger(__name__)

FETCH_TIMEOUT  = 60.0
CONNECT_TIMEOUT = 10.0

# ── Five short, distinct style prompts (keep each < 120 chars) ───────────────
VARIATION_STYLES = [
    {
        "id": "royal_opulence",
        "title": "Royal Opulence",
        "prompt_suffix": "Indian royal jewelry in palace, dramatic golden lighting, elaborate filigree, ornate crown jewels",
    },
    {
        "id": "modern_luxury",
        "title": "Modern Luxury",
        "prompt_suffix": "minimalist luxury jewelry, pure white studio background, stark clean product photography",
    },
    {
        "id": "vintage_romance",
        "title": "Vintage Romance",
        "prompt_suffix": "Victorian antique jewelry, warm candlelight glow, soft romantic bokeh, vintage aesthetic",
    },
    {
        "id": "high_fashion",
        "title": "High Fashion",
        "prompt_suffix": "haute couture jewelry editorial, dark moody background, neon accent lighting, avant-garde",
    },
    {
        "id": "art_deco",
        "title": "Art Deco",
        "prompt_suffix": "Art Deco 1920s geometric jewelry, bold stepped architecture, strong directional rim lighting",
    },
]


# ── Three short angle prompts ──────────────────────────────────────────────────
ANGLE_VIEWS = [
    ("front",  "Front View",   "jewelry centered front view, clear details, bright even lighting, white seamless background"),
    ("angle",  "Angled View",  "45 degree three-quarter angle view, depth of field, studio lighting, elegant perspective"),
    ("detail", "Detail Shot",  "extreme macro close-up of gemstone, crystal sparkle effect, sharp focus on facets and metal texture"),
]


def _build_url(prompt: str, w: int, h: int) -> str:
    """Build a Pollinations URL. Keep prompt under 200 chars to avoid 402."""
    # Truncate to 200 chars max before encoding
    truncated = prompt[:200]
    encoded = quote(truncated, safe="")
    return f"https://image.pollinations.ai/prompt/{encoded}?width={w}&height={h}&nologo=true"


def _size(aspect_ratio: str) -> tuple[int, int]:
    ar = (aspect_ratio or "1:1").strip()
    if ar in ("9:16", "2:3", "3:4"):
        return 512, 768
    if ar in ("16:9", "3:2", "4:3"):
        return 768, 512
    return 512, 512  # smaller = faster generation


def _fetch_as_data_uri(url: str) -> str:
    """Fetch image and return as base64 data URI. Retries on transient errors, falls back to raw URL.

    Retries are conservative to avoid hitting Pollinations rate limits. Returns the raw URL on
    persistent failure so the frontend still has a usable image source.
    """
    attempts = 3
    backoff = 0.5
    for attempt in range(1, attempts + 1):
        try:
            with httpx.Client(
                timeout=httpx.Timeout(FETCH_TIMEOUT, connect=CONNECT_TIMEOUT),
                follow_redirects=True,
                headers={"User-Agent": "Mozilla/5.0"},
            ) as client:
                resp = client.get(url)
                resp.raise_for_status()
                ct = resp.headers.get("content-type", "image/jpeg").split(";")[0].strip()
                b64 = base64.b64encode(resp.content).decode("ascii")
                return f"data:{ct};base64,{b64}"
        except httpx.HTTPStatusError as exc:
            status = getattr(exc.response, "status_code", None)
            logger.warning("Image fetch HTTP error (status=%s) attempt %d/%d for %s", status, attempt, attempts, url[:60])
            # Client errors are unlikely to succeed on retry
            if status and 400 <= status < 500:
                break
        except Exception as exc:
            logger.warning("Image fetch failed attempt %d/%d for %s: %s", attempt, attempts, url[:60], exc)
        # Backoff before next retry
        if attempt < attempts:
            import time
            time.sleep(backoff)
            backoff *= 2

    logger.error("Image fetch failed after %d attempts, returning raw URL: %s", attempts, url[:80])
    return url


# ── Legacy compat ──────────────────────────────────────────────────────────────
def generate_pollinations_images(
    *,
    prompts: dict[str, str],
    outputs: list[str],
    aspect_ratio: str = "1:1",
) -> dict[str, list[dict[str, Any]]]:
    w, h = _size(aspect_ratio)
    result: dict[str, list[dict[str, Any]]] = {}
    for output_type in outputs:
        text = prompts.get(output_type)
        if not text:
            continue
        url = _build_url(text, w, h)
        result[output_type] = [{"conceptTitle": "Photoreal concept", "imageUrl": _fetch_as_data_uri(url), "url": None}]
    return result


# ── 5 style variations ─────────────────────────────────────────────────────────
def generate_five_variations(*, base_prompt: str, aspect_ratio: str = "1:1") -> list[dict[str, Any]]:
    """
    Generate 5 distinct jewelry concept images.
    Prompts are kept short (<200 chars) to stay within Pollinations free tier.
    """
    w, h = _size(aspect_ratio)
    # Short base: just the core subject
    short_base = base_prompt[:80].strip()
    out = []

    import random
    for i, style in enumerate(VARIATION_STYLES):
        seed = random.randint(1, 10_000_000)
        # Build a short, focused prompt and include a seed token to vary generation.
        # Prompts are intentionally different per style to avoid near-duplicate outputs.
        prompt = (
            f"luxury jewelry photograph, {short_base}, {style['prompt_suffix']}, "
            "ultra detailed product photography, realistic reflections, "
            f"photorealistic, studio lighting, 8k, seed:{seed}"
        )

        url = _build_url(prompt, w, h)
        logger.info("Fetching variation %d: %s | prompt len=%d | seed=%s", i + 1, style["title"], len(prompt), seed)
        data_uri = _fetch_as_data_uri(url)
        out.append({
            "id":       f"variant-{i + 1}",
            "title":    style["title"],
            "url":      data_uri,
            "style_id": style["id"],
            "type":     "photoreal",
            "prompt":   prompt,
            "seed":     seed,
        })

    return out


# ── 3 angle views ──────────────────────────────────────────────────────────────
def generate_angle_views(*, base_prompt: str, aspect_ratio: str = "1:1") -> list[dict[str, Any]]:
    """Generate 3 angle views with short prompts."""
    w, h = _size(aspect_ratio)
    short_base = base_prompt[:80].strip()
    out = []

    import random
    for i, (angle_id, angle_title, angle_desc) in enumerate(ANGLE_VIEWS):
        seed = random.randint(1, 10_000_000)
        prompt = f"luxury jewelry photograph, {short_base}, {angle_desc}, studio lighting, 8k, seed:{seed}"
        url = _build_url(prompt, w, h)
        logger.info("Fetching angle %d: %s | prompt len=%d | seed=%s", i + 1, angle_title, len(prompt), seed)
        data_uri = _fetch_as_data_uri(url)
        out.append({
            "id":       f"angle-{angle_id}",
            "title":    angle_title,
            "url":      data_uri,
            "type":     "angle_view",
            "prompt":   prompt,
            "seed":     seed,
        })

    return out
