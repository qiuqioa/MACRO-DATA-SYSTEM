import json
import re
import sys
from datetime import datetime, timezone
import hashlib
from pathlib import Path
from typing import Any

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.articles.article_loader import parse_front_matter, scan_articles
from macrodata.core.config_loader import load_chapters_config, load_project_config, resolve_path
from macrodata.core.registry import (
    get_data_format_registry,
    get_indicator_registry,
    get_source_registry,
)
from macrodata.news.news_store import load_news_items
from macrodata.utils.paths import NEWS_DIR


SITE_DATA_DIR = PROJECT_ROOT / "site" / "public" / "data"
CONTENT_ARTICLES_DIR = PROJECT_ROOT / "content" / "articles"
NOTES_DIR = PROJECT_ROOT / "notes" / "chapters"


def ensure_site_data_dir() -> Path:
    SITE_DATA_DIR.mkdir(parents=True, exist_ok=True)
    return SITE_DATA_DIR


def read_text_if_exists(path: Path) -> str:
    if not path.exists() or not path.is_file():
        return ""
    return path.read_text(encoding="utf-8")


def strip_markdown(text: str) -> str:
    text = re.sub(r"```.*?```", " ", text, flags=re.DOTALL)
    text = re.sub(r"`([^`]+)`", r"\1", text)
    text = re.sub(r"!\[[^\]]*\]\([^)]+\)", " ", text)
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", text)
    text = re.sub(r"^#{1,6}\s*", "", text, flags=re.MULTILINE)
    text = re.sub(r"[*_>~-]+", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def make_excerpt(text: str, max_length: int = 180) -> str:
    cleaned = strip_markdown(text)
    if len(cleaned) <= max_length:
        return cleaned
    return cleaned[: max_length - 1].rstrip() + "…"


def relative_path_text(path: Path) -> str:
    try:
        return path.resolve().relative_to(PROJECT_ROOT.resolve()).as_posix()
    except ValueError:
        return path.name


def parse_public_flag(value: Any) -> bool:
    if isinstance(value, bool):
        return value
    if isinstance(value, str):
        return value.strip().lower() in {"1", "true", "yes", "y", "public"}
    return False


def sanitize_value(value: Any) -> Any:
    if isinstance(value, str):
      project_root_text = str(PROJECT_ROOT.resolve()).replace("\\", "/")
      normalized = value.replace("\\", "/")
      if normalized.startswith(project_root_text):
          return normalized.replace(project_root_text + "/", "")
      return value
    return value


def export_manifest() -> dict[str, Any]:
    project = load_project_config().get("project", {})
    return {
        "project_name": project.get("title_cn") or project.get("name") or "macro-data-system",
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "description": project.get("description", ""),
        "version": "0.1.0",
        "data_notice": "这是 GitHub Pages 静态展示版，仅包含轻量配置、摘要与目录信息。本地交互分析请使用 Streamlit。",
    }


def export_chapters() -> list[dict[str, Any]]:
    chapters = load_chapters_config().get("chapters", [])
    records: list[dict[str, Any]] = []
    for chapter in chapters:
        note_path = resolve_path(chapter.get("note_path", ""))
        note_text = read_text_if_exists(note_path)
        records.append(
            {
                "chapter_id": chapter.get("chapter_id", ""),
                "title_cn": chapter.get("title_cn", ""),
                "title_en": chapter.get("title_en", ""),
                "status": chapter.get("status", ""),
                "description": chapter.get("description", ""),
                "note_excerpt": make_excerpt(note_text),
                "note_path": relative_path_text(note_path) if note_text else "",
            }
        )
    return records


def _dataframe_to_records(df_or_records: Any) -> list[dict[str, Any]]:
    if isinstance(df_or_records, pd.DataFrame):
        records = df_or_records.fillna("").to_dict(orient="records")
    else:
        records = df_or_records or []
    normalized: list[dict[str, Any]] = []
    for row in records:
        clean_row = {}
        for key, value in row.items():
            if isinstance(value, Path):
                clean_row[key] = relative_path_text(value)
            elif isinstance(value, float) and pd.isna(value):
                clean_row[key] = ""
            else:
                clean_row[key] = sanitize_value(value)
        normalized.append(clean_row)
    return normalized


def export_articles() -> list[dict[str, Any]]:
    if not CONTENT_ARTICLES_DIR.exists():
        return []

    records: list[dict[str, Any]] = []
    for article_path in scan_articles(CONTENT_ARTICLES_DIR):
        md_text = read_text_if_exists(article_path)
        front_matter, body = parse_front_matter(md_text)
        public_flag = parse_public_flag(front_matter.get("public", False))
        digest = hashlib.sha1(relative_path_text(article_path).encode("utf-8")).hexdigest()[:10]
        article_id = f"{article_path.stem}-{digest}"
        raw_tags = front_matter.get("tags", [])
        tags = raw_tags if isinstance(raw_tags, list) else [item.strip() for item in str(raw_tags).split(",") if item.strip()]
        records.append(
            {
                "article_id": article_id,
                "title": front_matter.get("title") or article_path.stem,
                "date": str(front_matter.get("date", "")),
                "tags": tags,
                "chapter_id": front_matter.get("chapter_id", ""),
                "source": front_matter.get("source", "personal"),
                "excerpt": make_excerpt(body) if public_flag else "",
                "public": public_flag,
            }
        )
    return records


def export_news_items() -> list[dict[str, Any]]:
    items = load_news_items(NEWS_DIR / "news_items.csv")
    records: list[dict[str, Any]] = []
    for item in items:
        records.append(
            {
                "title": item.get("title", ""),
                "source_name": item.get("source_name", ""),
                "url": item.get("url", ""),
                "published_at": item.get("published_at", ""),
                "summary": item.get("summary", ""),
                "tags": item.get("tags", []),
                "macro_category": item.get("macro_category", ""),
                "country_or_region": item.get("country_or_region", ""),
                "language": item.get("language", ""),
                "importance": item.get("importance", ""),
            }
        )
    return records


def write_json(filename: str, data: Any) -> Path:
    ensure_site_data_dir()
    path = SITE_DATA_DIR / filename
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    return path


def main() -> int:
    manifest = export_manifest()
    chapters = export_chapters()
    indicators = _dataframe_to_records(get_indicator_registry())
    sources = _dataframe_to_records(get_source_registry())
    data_formats = _dataframe_to_records(get_data_format_registry())
    articles = export_articles()
    news_items = export_news_items()

    outputs = {
        "site_manifest.json": manifest,
        "chapters.json": chapters,
        "indicators.json": indicators,
        "sources.json": sources,
        "data_formats.json": data_formats,
        "articles.json": articles,
        "news_items.json": news_items,
    }

    for filename, data in outputs.items():
        write_json(filename, data)

    print(f"Exported static site data to {SITE_DATA_DIR}")
    for filename, data in outputs.items():
        size = len(data) if isinstance(data, list) else 1
        print(f"- {filename}: {size} record(s)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
