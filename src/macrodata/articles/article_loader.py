from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

import pandas as pd
import yaml

from macrodata.articles.markdown_utils import estimate_reading_time, read_markdown, strip_front_matter
from macrodata.utils import paths as macro_paths


PROJECT_ROOT = macro_paths.PROJECT_ROOT
ARTICLES_DIR = getattr(macro_paths, "ARTICLES_DIR", PROJECT_ROOT / "content" / "articles")


def scan_articles(article_dir: str | Path = ARTICLES_DIR) -> list[Path]:
    base_dir = Path(article_dir)
    if not base_dir.exists():
        return []
    patterns = ["*.md", "*.markdown"]
    files: list[Path] = []
    for pattern in patterns:
        files.extend(base_dir.rglob(pattern))
    return sorted(
        path
        for path in files
        if path.is_file() and path.name.lower() not in {"readme.md", "readme.markdown"}
    )


def parse_front_matter(md_text: str) -> tuple[dict[str, Any], str]:
    if not md_text.startswith("---"):
        return {}, md_text

    lines = md_text.splitlines()
    if len(lines) < 3:
        return {}, md_text

    closing_index = None
    for index in range(1, len(lines)):
        if lines[index].strip() == "---":
            closing_index = index
            break

    if closing_index is None:
        return {}, md_text

    front_matter_text = "\n".join(lines[1:closing_index])
    body = "\n".join(lines[closing_index + 1 :]).lstrip("\n")
    try:
        parsed = yaml.safe_load(front_matter_text) or {}
    except yaml.YAMLError:
        parsed = {}
    if not isinstance(parsed, dict):
        parsed = {}
    return parsed, body


def load_article(path: str | Path) -> dict[str, Any]:
    article_path = Path(path)
    md_text = read_markdown(article_path)
    front_matter, body = parse_front_matter(md_text)
    metadata = article_to_metadata(article_path)
    metadata.update(
        {
            "content": body,
            "raw_markdown": md_text,
            "front_matter": front_matter,
            "reading_time_minutes": estimate_reading_time(md_text),
        }
    )
    return metadata


def article_to_metadata(path: str | Path) -> dict[str, Any]:
    article_path = Path(path)
    md_text = read_markdown(article_path)
    front_matter, body = parse_front_matter(md_text)
    title = front_matter.get("title") or _infer_title(article_path, body)
    tags = _normalize_tags(front_matter.get("tags"))
    chapter_id = front_matter.get("chapter_id")
    source = front_matter.get("source", "personal")
    date_value = front_matter.get("date")
    relative_path = _relative_path(article_path)
    article_id = _build_article_id(relative_path)
    word_count = len(_tokenize(strip_front_matter(md_text)))
    updated_time = pd.Timestamp(article_path.stat().st_mtime, unit="s").isoformat()

    return {
        "article_id": article_id,
        "title": title,
        "date": str(date_value) if date_value is not None else "",
        "tags": tags,
        "chapter_id": chapter_id or "",
        "source": source,
        "path": relative_path.as_posix(),
        "word_count": word_count,
        "updated_time": updated_time,
    }


def build_article_index(article_dir: str | Path = ARTICLES_DIR) -> list[dict[str, Any]]:
    return [article_to_metadata(path) for path in scan_articles(article_dir)]


def article_index_to_dataframe(article_index: list[dict[str, Any]]) -> pd.DataFrame:
    df = pd.DataFrame(article_index)
    if df.empty:
        return pd.DataFrame(
            columns=[
                "article_id",
                "title",
                "date",
                "tags",
                "chapter_id",
                "source",
                "path",
                "word_count",
                "updated_time",
            ]
        )
    return df.sort_values(by=["date", "updated_time", "title"], ascending=[False, False, True], na_position="last").reset_index(drop=True)


def _build_article_id(relative_path: Path) -> str:
    digest = hashlib.sha1(relative_path.as_posix().encode("utf-8")).hexdigest()[:10]
    return f"{relative_path.stem}-{digest}"


def _infer_title(article_path: Path, body: str) -> str:
    for line in body.splitlines():
        stripped = line.strip()
        if stripped.startswith("#"):
            return stripped.lstrip("#").strip()
    return article_path.stem


def _normalize_tags(tags: Any) -> list[str]:
    if tags is None:
        return []
    if isinstance(tags, list):
        return [str(item).strip() for item in tags if str(item).strip()]
    return [item.strip() for item in str(tags).split(",") if item.strip()]


def _tokenize(text: str) -> list[str]:
    import re

    return re.findall(r"[\u4e00-\u9fff]|[A-Za-z0-9_]+", text)


def _relative_path(path: Path) -> Path:
    try:
        return path.resolve().relative_to(PROJECT_ROOT.resolve())
    except ValueError:
        return path
