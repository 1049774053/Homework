from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path

import yaml
from pydantic import BaseModel, ConfigDict, Field


ROOT_DIR = Path(__file__).resolve().parents[2]
DEFAULT_SETTINGS_PATH = ROOT_DIR / "config" / "settings.yaml"
DEFAULT_ENV_PATH = ROOT_DIR / ".env"
EXAMPLE_ENV_PATH = ROOT_DIR / ".env.example"


class AppSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    name: str
    env: str


class LLMSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    provider: str
    base_url: str
    model: str
    temperature: float = 0
    timeout_seconds: int = 0
    api_key: str = Field(default="")


class AgentSettings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    system_prompt_path: str


class Settings(BaseModel):
    model_config = ConfigDict(extra="forbid")

    app: AppSettings
    llm: LLMSettings
    agent: AgentSettings


def _normalize_base_url(value: str) -> str:
    normalized = value.rstrip("/")
    if normalized.endswith("/chat/completions"):
        return normalized[: -len("/chat/completions")]
    return normalized


def _load_env_file() -> dict[str, str]:
    env_path = DEFAULT_ENV_PATH if DEFAULT_ENV_PATH.exists() else EXAMPLE_ENV_PATH
    if not env_path.exists():
        return {}

    env_values: dict[str, str] = {}
    for raw_line in env_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        env_values[key.strip()] = value.strip()
    return env_values


@lru_cache(maxsize=1)
def load_settings() -> Settings:
    with DEFAULT_SETTINGS_PATH.open("r", encoding="utf-8") as file:
        raw_settings = yaml.safe_load(file) or {}

    env_values = _load_env_file()
    llm_settings = raw_settings.setdefault("llm", {})
    base_url = os.getenv("LLM_BASE_URL", env_values.get("LLM_BASE_URL", llm_settings.get("base_url", "")))
    llm_settings["base_url"] = _normalize_base_url(base_url)
    llm_settings["model"] = os.getenv("LLM_MODEL", env_values.get("LLM_MODEL", llm_settings.get("model", "")))
    llm_settings["api_key"] = os.getenv("LLM_API_KEY", env_values.get("LLM_API_KEY", ""))
    timeout_value = os.getenv(
        "LLM_TIMEOUT_SECONDS",
        env_values.get("LLM_TIMEOUT_SECONDS", llm_settings.get("timeout_seconds", 0)),
    )
    llm_settings["timeout_seconds"] = int(timeout_value)
    return Settings.model_validate(raw_settings)
