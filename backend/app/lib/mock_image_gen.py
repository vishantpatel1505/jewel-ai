"""Mock image generator — placeholder SVGs so you can test without paid AI APIs."""

from __future__ import annotations

import asyncio
import base64
from html import escape
from typing import Any


async def mock_generate_images(*, prompts: dict[str, str], outputs: list[str]) -> dict[str, list[dict[str, str]]]:
    await asyncio.sleep(0.8)
    result: dict[str, list[dict[str, str]]] = {}
    if "photoreal" in outputs:
        result["photoreal"] = [_make_svg_card("Photoreal (mock)", prompts.get("photoreal", ""))]
    if "sketch" in outputs:
        result["sketch"] = [_make_svg_card("Sketch (mock)", prompts.get("sketch", ""))]
    return result


def _make_svg_card(title: str, prompt: str) -> dict[str, str]:
    safe_prompt = escape(prompt or "")
    safe_title = escape(title)
    svg = f"""<?xml version="1.0" encoding="UTF-8"?>
<svg xmlns="http://www.w3.org/2000/svg" width="768" height="768">
  <defs>
    <linearGradient id="bg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#0b0b0f"/>
      <stop offset="100%" stop-color="#1c1c2a"/>
    </linearGradient>
  </defs>
  <rect width="100%" height="100%" fill="url(#bg)"/>
  <rect x="42" y="42" width="684" height="684" rx="28" fill="rgba(255,255,255,0.06)" stroke="rgba(255,255,255,0.15)"/>
  <text x="72" y="120" font-family="Helvetica, Arial, sans-serif" font-size="36" fill="#ffffff">{safe_title}</text>
  <text x="72" y="170" font-family="Helvetica, Arial, sans-serif" font-size="18" fill="rgba(255,255,255,0.8)">Placeholder — swap for a real image model later.</text>
  <foreignObject x="72" y="220" width="624" height="470">
    <div xmlns="http://www.w3.org/1999/xhtml" style="color: rgba(255,255,255,0.88); font-family: Helvetica, Arial, sans-serif; font-size: 16px; line-height: 1.4;">
      <div style="opacity:0.7; margin-bottom:10px;">Prompt used:</div>
      <div style="background: rgba(0,0,0,0.25); padding: 14px; border-radius: 12px; border: 1px solid rgba(255,255,255,0.10); white-space: pre-wrap;">{safe_prompt}</div>
    </div>
  </foreignObject>
</svg>"""
    data_url = "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")
    return {"conceptTitle": title, "imageUrl": data_url}
