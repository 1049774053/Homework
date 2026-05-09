from pathlib import Path

from app.core.config import load_settings


def test_project_scaffold_files_exist():
    required = [
        "pyproject.toml",
        "config/settings.yaml",
        "prompts/eol_log_analyzer_system.txt",
        "app/main.py",
    ]
    for path in required:
        assert Path(path).exists()


def test_load_settings_reads_yaml_values():
    settings = load_settings()
    assert settings.llm.provider == "openai_compatible"
    assert settings.agent.system_prompt_path.endswith("eol_log_analyzer_system.txt")


def test_load_settings_reads_env_example_overrides():
    load_settings.cache_clear()
    settings = load_settings()
    assert settings.llm.base_url == "http://172.29.255.187:11446/v1"
    assert settings.llm.model == "qwen35-35b-a3b-gptq-int4"
    assert settings.llm.api_key == "sk-hflD9P67y1dBv1sFLSrHyuZ4ISA5xwpJLd7LhClaglFM0U33igHcrCVeLPLuyKou"


def test_load_settings_reads_timeout_override_from_env(monkeypatch):
    monkeypatch.setenv("LLM_TIMEOUT_SECONDS", "0")
    load_settings.cache_clear()
    settings = load_settings()
    assert settings.llm.timeout_seconds == 0
    load_settings.cache_clear()
