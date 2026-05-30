"""Disabled: OpenAI image generation is intentionally off."""


def generate_openai_images(*args, **kwargs):
    _ = (args, kwargs)
    raise RuntimeError("OpenAI image generation is disabled. This project uses free image generation only.")
