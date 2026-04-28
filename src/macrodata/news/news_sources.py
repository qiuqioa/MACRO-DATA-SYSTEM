from __future__ import annotations

from pathlib import Path
from typing import Any

import pandas as pd

from macrodata.core.config_loader import load_yaml
from macrodata.utils import paths as macro_paths


NEWS_DIR = getattr(macro_paths, "NEWS_DIR", macro_paths.PROJECT_ROOT / "content" / "news")
NEWS_SOURCES_PATH = NEWS_DIR / "news_sources.yaml"


def load_news_sources(path: str | Path = NEWS_SOURCES_PATH) -> dict[str, Any]:
    source_path = Path(path)
    if not source_path.exists():
        return {"sources": []}
    data = load_yaml(source_path)
    sources = data.get("sources", [])
    if not isinstance(sources, list):
        sources = []
    return {"sources": sources}


def validate_news_sources(config_or_path: dict[str, Any] | str | Path | None = None) -> dict[str, Any]:
    if config_or_path is None or isinstance(config_or_path, (str, Path)):
        config = load_news_sources(config_or_path or NEWS_SOURCES_PATH)
    else:
        config = config_or_path

    sources = config.get("sources", [])
    errors: list[str] = []
    warnings: list[str] = []

    if not isinstance(sources, list):
        errors.append("sources 必须是列表。")
        sources = []

    seen_ids: set[str] = set()
    for source in sources:
        source_id = str(source.get("source_id", "")).strip()
        if not source_id:
            errors.append("存在缺少 source_id 的资讯源。")
            continue
        if source_id in seen_ids:
            errors.append(f"source_id 重复: {source_id}")
        seen_ids.add(source_id)

        enabled = bool(source.get("enabled", False))
        rss_url = str(source.get("rss_url", "") or "").strip()
        url = str(source.get("url", "") or "").strip()
        if enabled and not (rss_url or url):
            errors.append(f"启用的资讯源缺少 rss_url 或 url: {source_id}")
        if enabled and str(source.get("fetch_method", "")).strip() == "placeholder":
            warnings.append(f"资讯源 {source_id} 已启用，但仍是 placeholder fetch_method。")

    return {
        "is_valid": not errors,
        "errors": errors,
        "warnings": warnings,
        "sources": sources,
    }


def news_sources_to_dataframe(sources_or_path: dict[str, Any] | str | Path | None = None) -> pd.DataFrame:
    if sources_or_path is None or isinstance(sources_or_path, (str, Path)):
        sources = load_news_sources(sources_or_path or NEWS_SOURCES_PATH).get("sources", [])
    else:
        sources = sources_or_path.get("sources", [])
    if not sources:
        return pd.DataFrame(
            columns=[
                "source_id",
                "source_name",
                "source_type",
                "institution",
                "url",
                "rss_url",
                "language",
                "country_or_region",
                "macro_categories",
                "fetch_method",
                "enabled",
                "notes",
            ]
        )
    return pd.DataFrame(sources)


def get_enabled_sources(sources_or_path: dict[str, Any] | str | Path | None = None) -> list[dict[str, Any]]:
    if sources_or_path is None or isinstance(sources_or_path, (str, Path)):
        sources = load_news_sources(sources_or_path or NEWS_SOURCES_PATH).get("sources", [])
    else:
        sources = sources_or_path.get("sources", [])
    return [source for source in sources if bool(source.get("enabled", False))]
