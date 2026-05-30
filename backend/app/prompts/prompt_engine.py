from __future__ import annotations

from typing import Any

from app.db.schemas import DesignSpec

NEGATIVE_PROMPT = (
    "low resolution, blurry, distorted, watermark, text, logo, cartoon, noise, "
    "bad lighting, unrealistic shadows, poor reflections, artifact, overexposed, underexposed"
)

LUXURY_RENDER_TEMPLATE = (
    "Ultra realistic luxury {piece_type}, {metal}, {stone_description}, {setting}, {style}, "
    "premium jewelry catalog photography, studio lighting, white reflective background, "
    "high detail, photorealistic render, polished reflections, elegant editorial styling, "
    "Cartier inspired aesthetic, 8k resolution"
)

AI_ASSISTANT_SYSTEM = """You are JewelAI, a premium luxury jewelry concierge.
Your task is to extract design intent, recommend premium materials, and create a structured jewelry spec for a high-end custom piece.
Keep responses brief, polished, and always preserve user tone.
Provide follow-up questions only when additional detail is required.
"""


def build_image_prompt(spec: DesignSpec) -> str:
    stone_description = spec.stone or "precious gemstone"
    return LUXURY_RENDER_TEMPLATE.format(
        piece_type=spec.jewelry_type,
        metal=spec.metal,
        stone_description=stone_description,
        setting=spec.band_style or "timeless setting",
        style=spec.style,
    )


def build_image_variation_prompts(spec: JewelryDesignSpec, count: int = 4) -> list[str]:
    prompt = build_image_prompt(spec)
    variations = []
    for index in range(count):
        extra = f"variation {index + 1}, premium composition"
        if index == 1:
            extra = "soft glow, macro focus"
        if index == 2:
            extra = "dramatic shadow, high contrast"
        if index == 3:
            extra = "close-up detail, luxury branding style"
        variations.append(f"{prompt}, {extra}, negative: {NEGATIVE_PROMPT}")
    return variations


def build_system_prompt() -> str:
    return AI_ASSISTANT_SYSTEM


def build_summary_prompt(spec: DesignSpec) -> str:
    return (
        f"Create a premium design summary for a {spec.style} {spec.jewelry_type} in {spec.metal}. "
        f"The piece features {spec.stone}, "
        f"with a {spec.band_style or 'timeless'} setting. "
        "Focus on luxury craftsmanship, a refined finish, and a compelling customer-facing product description."
    )
