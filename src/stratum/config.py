"""Configuration loading for the Stratum SDK."""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from pathlib import Path

DEFAULT_BASE_URL = "https://api.stratum.dev/v1"
CONFIG_DIR = Path.home() / ".stratum"


@dataclass
class Config:
    api_key: str
    base_url: str = DEFAULT_BASE_URL
    cache_dir: Path = field(default_factory=lambda: CONFIG_DIR / "cache")


def load_config(
    api_key: str | None = None,
    base_url: str | None = None,
) -> Config:
    """Load configuration from arguments, env vars, or config file.

    Priority: explicit args > env vars > config file.
    """
    resolved_key = api_key or os.environ.get("STRATUM_API_KEY") or _read_config_file_key()

    if not resolved_key:
        msg = (
            "No API key found. Set it via:\n"
            "  1. stratum.connect(api_key='sk_...')\n"
            "  2. STRATUM_API_KEY environment variable\n"
            "  3. ~/.stratum/config file"
        )
        raise ValueError(msg)

    resolved_url = base_url or os.environ.get("STRATUM_BASE_URL") or DEFAULT_BASE_URL

    return Config(
        api_key=resolved_key,
        base_url=resolved_url,
    )


def _read_config_file_key() -> str | None:
    """Read API key from ~/.stratum/config."""
    config_file = CONFIG_DIR / "config"
    if not config_file.exists():
        return None

    for line in config_file.read_text().splitlines():
        line = line.strip()
        if line.startswith("api_key"):
            _, _, value = line.partition("=")
            return value.strip()

    return None
