from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

DEFAULT_MODEL = "stealth/ox-alpha"
DEFAULT_BASE_URL = "https://openrouter.ai/api/v1"


@dataclass(frozen=True)
class Settings:
    model: str
    base_url: str
    api_key: str


def _read_dotenv(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if path.is_file():
        for line in path.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, _, value = line.partition("=")
            values[key.strip()] = value.strip()
    return values


def load_settings(
    overrides: dict | None = None, env_file: Path | None = None
) -> Settings:
    overrides = overrides or {}
    if env_file is None:
        env_file = Path(__file__).resolve().parent.parent / ".env"
    file_values = _read_dotenv(env_file)
    api_key = os.environ.get("OPENROUTER_API_KEY") or file_values.get(
        "OPENROUTER_API_KEY"
    )
    if not api_key:
        raise RuntimeError("OPENROUTER_API_KEY not found in environment or .env file")
    return Settings(
        model=overrides.get("model", DEFAULT_MODEL),
        base_url=overrides.get("base_url", DEFAULT_BASE_URL),
        api_key=api_key,
    )
