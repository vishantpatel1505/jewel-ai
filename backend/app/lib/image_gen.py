"""Image generation: Pollinations (free) or mock placeholders."""

from __future__ import annotations

import asyncio
import logging
from typing import Any

from app.lib.config import resolve_image_provider
from app.lib.free_images import generate_pollinations_images
from app.lib.mock_image_gen import mock_generate_images

logger = logging.getLogger(__name__)


async def generate_images(
    *,
    prompts: dict[str, str],
    outputs: list[str],
    aspect_ratio: str = "1:1",
) -> tuple[dict[str, list[dict[str, Any]]], str]:
    provider = resolve_image_provider()

    if provider == "pollinations":
        try:
            loop = asyncio.get_event_loop()
            images = await loop.run_in_executor(
                None,
                lambda: generate_pollinations_images(
                    prompts=prompts, outputs=outputs, aspect_ratio=aspect_ratio
                ),
            )
            return images, "pollinations"
        except Exception as exc:
            logger.warning("Pollinations failed, using mock: %s", exc)

    images = await mock_generate_images(prompts=prompts, outputs=outputs)
    return images, "mock"
