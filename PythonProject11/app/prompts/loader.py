from __future__ import annotations

from pathlib import Path

from app.core.config import ROOT_DIR, load_settings
from app.knowledge.eol_calibration import EOL_CALIBRATION_KNOWLEDGE


def build_system_prompt() -> str:
    settings = load_settings()
    prompt_path = ROOT_DIR / settings.agent.system_prompt_path
    prompt_text = Path(prompt_path).read_text(encoding="utf-8").strip()
    return f"{prompt_text}\n\n{EOL_CALIBRATION_KNOWLEDGE}"
