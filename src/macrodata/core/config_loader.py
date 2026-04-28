from pathlib import Path
from typing import Any

import yaml

from macrodata.utils.paths import CONFIG_DIR, PROJECT_ROOT


def resolve_path(path: str | Path) -> Path:
    candidate = Path(path)
    if candidate.is_absolute():
        return candidate
    return PROJECT_ROOT / candidate


def load_yaml(path: str | Path) -> dict[str, Any]:
    yaml_path = resolve_path(path)
    with yaml_path.open("r", encoding="utf-8") as file:
        data = yaml.safe_load(file)
    return data or {}


def load_project_config() -> dict[str, Any]:
    return load_yaml(CONFIG_DIR / "project.yaml")


def load_chapters_config() -> dict[str, Any]:
    return load_yaml(CONFIG_DIR / "chapters.yaml")


def load_sources_config() -> dict[str, Any]:
    return load_yaml(CONFIG_DIR / "sources.yaml")


def load_release_calendar() -> dict[str, Any]:
    return load_yaml(CONFIG_DIR / "release_calendar.yaml")


def load_indicator_config(path: str | Path) -> dict[str, Any]:
    return load_yaml(path)


def load_data_format_config(path: str | Path) -> dict[str, Any]:
    return load_yaml(path)
