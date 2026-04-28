from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

import pandas as pd

from macrodata.utils import paths as macro_paths


NEWS_DIR = getattr(macro_paths, "NEWS_DIR", macro_paths.PROJECT_ROOT / "content" / "news")
NEWS_STORE_PATH = NEWS_DIR / "news_items.csv"
NEWS_SAMPLE_PATH = NEWS_DIR / "news_items_sample.csv"


def get_news_store_path(news_dir: str | Path | None = None) -> Path:
    base_dir = Path(news_dir) if news_dir is not None else NEWS_DIR
    base_dir.mkdir(parents=True, exist_ok=True)
    return base_dir / "news_items.csv"


def load_news_items(store_path: str | Path | None = None) -> list[dict[str, Any]]:
    target_path = Path(store_path) if store_path is not None else NEWS_STORE_PATH
    source_path = target_path if target_path.exists() else NEWS_SAMPLE_PATH
    if not source_path.exists():
        return []
    df = pd.read_csv(source_path)
    items = df.to_dict(orient="records")
    return [normalize_loaded_news_item(item) for item in items]


def save_news_items(news_items: list[dict[str, Any]], store_path: str | Path | None = None) -> Path:
    target_path = Path(store_path) if store_path is not None else NEWS_STORE_PATH
    target_path.parent.mkdir(parents=True, exist_ok=True)
    df = news_items_to_dataframe(news_items)
    df.to_csv(target_path, index=False, encoding="utf-8-sig")
    return target_path


def append_news_items(news_items: list[dict[str, Any]], store_path: str | Path | None = None) -> list[dict[str, Any]]:
    existing_items = load_news_items(store_path=store_path)
    combined = deduplicate_news_items([*existing_items, *news_items])
    save_news_items(combined, store_path=store_path)
    return combined


def deduplicate_news_items(news_items: list[dict[str, Any]]) -> list[dict[str, Any]]:
    deduplicated: list[dict[str, Any]] = []
    seen_keys: set[str] = set()
    for item in news_items:
        news_id = str(item.get("news_id") or "").strip()
        key = news_id or _make_fallback_news_key(item)
        if key in seen_keys:
            continue
        seen_keys.add(key)
        deduplicated.append(item)
    return deduplicated


def news_items_to_dataframe(news_items: list[dict[str, Any]]) -> pd.DataFrame:
    rows = []
    for item in news_items:
        normalized = normalize_loaded_news_item(item)
        rows.append(
            {
                "news_id": normalized.get("news_id", ""),
                "title": normalized.get("title", ""),
                "source_name": normalized.get("source_name", ""),
                "source_type": normalized.get("source_type", ""),
                "url": normalized.get("url", ""),
                "published_at": normalized.get("published_at", ""),
                "fetched_at": normalized.get("fetched_at", ""),
                "summary": normalized.get("summary", ""),
                "tags": ";".join(normalized.get("tags", [])),
                "country_or_region": normalized.get("country_or_region", ""),
                "macro_category": normalized.get("macro_category", ""),
                "language": normalized.get("language", ""),
                "importance": normalized.get("importance", ""),
                "raw_excerpt": normalized.get("raw_excerpt", ""),
                "status": normalized.get("status", ""),
            }
        )
    return pd.DataFrame(rows)


def normalize_loaded_news_item(item: dict[str, Any]) -> dict[str, Any]:
    normalized = dict(item)
    normalized["tags"] = _parse_tags(normalized.get("tags"))
    if not normalized.get("news_id"):
        normalized["news_id"] = hashlib.sha1(_make_fallback_news_key(normalized).encode("utf-8")).hexdigest()[:16]
    for key in [
        "title",
        "source_name",
        "source_type",
        "url",
        "published_at",
        "fetched_at",
        "summary",
        "country_or_region",
        "macro_category",
        "language",
        "importance",
        "raw_excerpt",
        "status",
    ]:
        normalized[key] = "" if normalized.get(key) is None else str(normalized.get(key))
    return normalized


def _parse_tags(value: Any) -> list[str]:
    if value is None or (isinstance(value, float) and pd.isna(value)):
        return []
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    text = str(value).strip()
    if not text:
        return []
    if text.startswith("[") and text.endswith("]"):
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except json.JSONDecodeError:
            pass
    separators = [";", ",", "|"]
    for separator in separators:
        if separator in text:
            return [item.strip() for item in text.split(separator) if item.strip()]
    return [text]


def _make_fallback_news_key(item: dict[str, Any]) -> str:
    return "|".join(
        [
            str(item.get("source_name", "")),
            str(item.get("title", "")),
            str(item.get("url", "")),
            str(item.get("published_at", "")),
        ]
    )
