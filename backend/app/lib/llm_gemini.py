"""Disabled: Gemini text LLM integration is intentionally off."""


def chat_gemini(*, system: str, user: str) -> str:
    _ = (system, user)
    raise RuntimeError("Gemini LLM is disabled. This project currently uses only Ollama/Llama.")
