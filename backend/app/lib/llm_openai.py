"""Disabled: OpenAI text LLM integration is intentionally off."""


def chat_openai(*, system: str, user: str) -> str:
    _ = (system, user)
    raise RuntimeError("OpenAI LLM is disabled. This project currently uses only Ollama/Llama.")
