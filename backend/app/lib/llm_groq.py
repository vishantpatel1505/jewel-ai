"""Disabled: Groq text LLM integration is intentionally off."""


def chat_groq(*, system: str, user: str) -> str:
    _ = (system, user)
    raise RuntimeError("Groq LLM is disabled. This project currently uses only Ollama/Llama.")
