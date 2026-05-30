"""Environment configuration for LLM + free image providers."""

from __future__ import annotations

import os
import httpx

LLM_PROVIDERS = ("ollama", "pollinations", "mock")
IMAGE_PROVIDERS = ("auto", "pollinations", "mock")


def load_env() -> None:
    try:
        from dotenv import load_dotenv

        load_dotenv()
    except ImportError:
        pass


def get_ai_provider() -> str:
    p = (os.environ.get("AI_PROVIDER") or "ollama").strip().lower()
    if p not in LLM_PROVIDERS:
        return "ollama"
    return p


def get_image_provider() -> str:
    p = (os.environ.get("IMAGE_PROVIDER") or "auto").strip().lower()
    if p not in IMAGE_PROVIDERS:
        return "auto"
    return p


def get_ollama_base_url() -> str:
    return (os.environ.get("OLLAMA_BASE_URL") or "http://localhost:11434").rstrip("/")


def get_ollama_model() -> str:
    return os.environ.get("OLLAMA_MODEL") or "llama3.2"


def get_pollinations_base_url() -> str:
    return (os.environ.get("POLLINATIONS_BASE_URL") or "https://gen.pollinations.ai").rstrip("/")


def get_pollinations_api_key() -> str | None:
    return (os.environ.get("POLLINATIONS_API_KEY") or "").strip() or None


def is_ollama_reachable() -> bool:
    try:
        r = httpx.get(f"{get_ollama_base_url()}/api/tags", timeout=3.0)
        return r.status_code == 200
    except Exception:
        return False


def is_ollama_model_available() -> bool:
    try:
        r = httpx.get(f"{get_ollama_base_url()}/api/tags", timeout=3.0)
        if r.status_code != 200:
            return False
        models = r.json().get("models") or []
        configured = get_ollama_model()
        for model in models:
            name = str(model.get("name") or "")
            if name == configured or name.split(":", 1)[0] == configured:
                return True
        return False
    except Exception:
        return False


def is_pollinations_reachable() -> bool:
    try:
        headers = {}
        api_key = get_pollinations_api_key()
        if api_key:
            headers["Authorization"] = f"Bearer {api_key}"
        r = httpx.get(f"{get_pollinations_base_url()}/text/hello", headers=headers, timeout=5.0)
        return r.status_code == 200 and bool(str(r.text or "").strip())
    except Exception:
        return False


def resolve_llm_provider(chosen: str | None = None) -> str:
    provider = (chosen or get_ai_provider() or "ollama").strip().lower()
    if provider not in LLM_PROVIDERS:
        provider = get_ai_provider()

    if is_llm_provider_available(provider):
        return provider

    for alt in LLM_PROVIDERS:
        if alt == provider:
            continue
        if is_llm_provider_available(alt):
            return alt

    return "mock"


def is_llm_provider_available(chosen: str | None = None) -> bool:
    provider = (chosen or get_ai_provider() or "ollama").strip().lower()
    if provider not in LLM_PROVIDERS:
        provider = get_ai_provider()

    if provider == "ollama":
        return is_ollama_model_available()
    if provider == "pollinations":
        return is_pollinations_reachable()
    if provider == "mock":
        return True
    return False


def resolve_image_provider() -> str:
    chosen = get_image_provider()
    if chosen == "mock":
        return "mock"
    if chosen == "pollinations":
        return "pollinations"
    # auto → free Pollinations (no API key)
    return "pollinations"


def ai_config_summary() -> dict:
    llm = resolve_llm_provider()
    img = resolve_image_provider()
    chat_model = get_ollama_model() if llm == "ollama" else llm

    image_model = "mock"
    if img == "pollinations":
        image_model = "pollinations"

    return {
        "ok": True,
        "aiMode": llm,
        "openaiConfigured": False,
        "chatModel": chat_model,
        "imageModel": image_model,
        "llmProvider": llm,
        "imageProvider": img,
        "ollamaReachable": is_ollama_reachable() if llm == "ollama" else False,
        "pollinationsReachable": is_pollinations_reachable() if llm == "pollinations" else False,
        "ollamaModelAvailable": is_ollama_model_available() if llm == "ollama" else False,
        "groqConfigured": False,
        "geminiConfigured": False,
        "openaiConfiguredReal": False,
        "ollamaModel": get_ollama_model() if llm == "ollama" else None,
        "groqModel": None,
        "geminiModel": None,
        "freeStack": True,
        "llmOnly": llm,
    }
