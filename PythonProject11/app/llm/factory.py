from __future__ import annotations

from langchain_openai import ChatOpenAI

from app.core.config import load_settings
from app.llm.providers import LLMProvider


def create_llm_client():
    settings = load_settings()
    provider = LLMProvider(settings.llm.provider)
    timeout = settings.llm.timeout_seconds if settings.llm.timeout_seconds > 0 else None

    if provider == LLMProvider.OPENAI_COMPATIBLE:
        return ChatOpenAI(
            model=settings.llm.model,
            base_url=settings.llm.base_url,
            api_key=settings.llm.api_key or "local-llm",
            temperature=settings.llm.temperature,
            timeout=timeout,
        )

    if provider == LLMProvider.OLLAMA:
        raise NotImplementedError("Ollama provider is not implemented yet.")

    raise ValueError(f"Unsupported LLM provider: {provider}")
