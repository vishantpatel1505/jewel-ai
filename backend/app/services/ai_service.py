"""AI service — orchestrates design spec, concurrent image generation, chat, pricing."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from app.lib.design_spec import build_design_spec_from_input
from app.lib.free_images import generate_five_variations, generate_angle_views
from app.lib.image_gen import generate_images
from app.prompts.prompt_engine import build_image_variation_prompts, build_image_prompt
from app.lib.llm_client import enrich_with_llm, merge_llm_into_design_spec
from app.lib.jewelry_assistant import answer_customer_question
from app.db.schemas import DesignSpec, GenerateResponse, ImageVariant
from app.services.price_service import estimate_design_price
from app.services.pdf_service import export_design_pdf
from starlette.concurrency import run_in_threadpool

logger = logging.getLogger(__name__)


def _enhance_prompt(prompt: str, spec: DesignSpec) -> str:
    base = (prompt or "luxury jewelry").strip()
    return (
        f"Ultra realistic luxury jewelry photography, {base}, "
        f"{spec.metal}, {spec.carat or 1.0}ct {spec.stone}, "
        f"{spec.style} style, {spec.band_style or 'prong'} setting, "
        "photorealistic render, studio lighting, 8k resolution"
    )


def _build_spec(prompt: str, jewelry_type: str, options: dict[str, Any], llm_provider: str | None = None) -> DesignSpec:
    answers = {
        "pieceType": jewelry_type,
        "style": options.get("style"),
        "metal": options.get("metal"),
        "stoneType": options.get("stone"),
        "setting": options.get("band_style"),
        "budget": options.get("budget"),
        "occasion": options.get("occasion"),
        "ringSize": options.get("ring_size"),
    }
    baseline = build_design_spec_from_input(
        prompt=prompt,
        answers=answers,
        ring_size=options.get("ring_size"),
        aspect_ratio=options.get("aspect_ratio", "1:1"),
        session_id=options.get("session_id", "studio"),
    )

    llm_result = None
    try:
        llm_result = enrich_with_llm(
            prompt=prompt,
            answers=answers,
            ring_size=options.get("ring_size"),
            force_provider=llm_provider,
        )
    except Exception as exc:
        logger.warning("LLM enrichment skipped: %s", exc)

    spec_data = merge_llm_into_design_spec(baseline, llm_result)
    return DesignSpec(
        jewelry_type=spec_data.get("pieceType", "ring"),
        metal=spec_data.get("metal", "18k yellow gold"),
        stone=spec_data.get("stone", {}).get("type", "diamond"),
        style=spec_data.get("style", "luxury"),
        budget=str(spec_data.get("budget", {})),
        estimated_weight=spec_data.get("estimated_weight"),
        ring_size=str(spec_data.get("ringSize") or "N/A"),
        carat=options.get("carat", 1.0),
        band_style=spec_data.get("setting", "prong"),
        polish=options.get("polish", "high shine"),
        engraving=options.get("engraving", ""),
        occasion=spec_data.get("occasion"),
        free_text=spec_data.get("freeText"),
    )


async def generate_design_studio(
    *,
    prompt: str,
    jewelry_type: str,
    options: dict[str, Any],
    llm_provider: str | None = None,
) -> GenerateResponse:
    spec = _build_spec(prompt, jewelry_type, options, llm_provider=llm_provider)
    enhanced = _enhance_prompt(prompt, spec)
    # Short base prompt for image generation (keep under 80 chars)
    base = f"{jewelry_type}, {spec.metal}, {spec.stone}, {prompt[:60]}"
    ar = options.get("aspect_ratio", "1:1")

    # Build structured prompts for 5 style variations and 3 angle views
    variation_prompts = build_image_variation_prompts(spec, count=5)
    outputs = [f"variant-{i+1}" for i in range(len(variation_prompts))]
    prompts = {out: p for out, p in zip(outputs, variation_prompts)}

    # Angle views
    angle_prompts = []
    angle_keys = []
    for angle_id, _, angle_desc in [
        ("front", "Front View", "front view, centered, white background"),
        ("angle", "Angled View", "45 degree angle, three-quarter view"),
        ("detail", "Detail Shot", "macro close-up, gemstone and metal detail"),
    ]:
        key = f"angle-{angle_id}"
        angle_keys.append(key)
        angle_prompts.append(f"{build_image_prompt(spec)}, {angle_desc}, studio lighting, 8k")

    for k, p in zip(angle_keys, angle_prompts):
        prompts[k] = p

    # Run image generation + pricing in parallel via threadpool where appropriate
    loop = asyncio.get_event_loop()
    images_task = asyncio.create_task(
        generate_images(
            prompts=prompts,
            outputs=list(prompts.keys()),
            aspect_ratio=ar,
        )
    )
    price_task = run_in_threadpool(lambda: estimate_design_price(spec))

    (images_map, provider), price = await asyncio.gather(images_task, price_task)

    images: list[ImageVariant] = []
    for out_key in outputs:
        entries = images_map.get(out_key) or []
        if not entries:
            continue
        e = entries[0]
        metadata = {k: v for k, v in e.items() if k not in ("imageUrl", "conceptTitle")}
        images.append(ImageVariant(id=out_key, title=e.get("conceptTitle") or out_key, url=e.get("imageUrl"), type="photoreal", metadata=metadata))

    # angle views
    for k in angle_keys:
        entries = images_map.get(k) or []
        if not entries:
            continue
        e = entries[0]
        metadata = {k2: v2 for k2, v2 in e.items() if k2 not in ("imageUrl", "conceptTitle")}
        images.append(ImageVariant(id=k, title=e.get("conceptTitle") or k, url=e.get("imageUrl"), type="angle_view", metadata=metadata))

    return GenerateResponse(
        design_spec=spec,
        images=images,
        prompt=enhanced,
        metadata={
            "prompt": enhanced,
            "price_breakdown": price,
            "llm_provider": llm_provider or "ollama",
            "variation_count": 5,
        },
        price=price,
    )


async def jewelry_assistant_chat(
    *,
    message: str,
    history: list[dict[str, str]],
    design_spec: DesignSpec | None,
    provider: str | None = None,
) -> tuple[str, list[str]]:
    return await run_in_threadpool(
        lambda: _chat_sync(message=message, history=history, design_spec=design_spec, provider=provider)
    )


def _chat_sync(
    *,
    message: str,
    history: list[dict[str, str]],
    design_spec: DesignSpec | None,
    provider: str | None,
) -> tuple[str, list[str]]:
    reply = answer_customer_question(
        message=message,
        history=history,
        design_spec=design_spec.model_dump() if design_spec else {},
        provider=provider,
    )
    suggestions = [
        "What metal would you prefer — rose gold, white gold, or platinum?",
        "Would you like a diamond, sapphire, emerald, or ruby?",
        "Should the style be modern minimal, vintage romantic, or bold luxury?",
    ]
    return reply.strip(), suggestions
