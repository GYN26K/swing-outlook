"""Settings from config/settings.yaml (override the folder with SWINGOUTLOOK_CONFIG_DIR)."""
from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import yaml

PROJECT_ROOT = Path(__file__).resolve().parents[2]
CONFIG_DIR = Path(os.environ.get("SWINGOUTLOOK_CONFIG_DIR", PROJECT_ROOT / "config"))


@lru_cache
def load(name: str = "settings.yaml") -> dict[str, Any]:
    with open(CONFIG_DIR / name, encoding="utf-8") as fh:
        return yaml.safe_load(fh) or {}
