from __future__ import annotations

import hashlib
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any

import feedparser

from macrodata.news.news_classifier import tag_news_item
from macrodata.news.news_sources import get_enabled_sources, load_news_sources
from macrodata.news.summarizer_placeholder import summarize_news_placeholder


def fetch_rss_source(source: dict[str, Any]) -> list[dict[str, Any]]:
    if not bool(source.get("enabled", False)):
        return []
    if str(source.get("fetch_method", "")).lower() != "rss":
        return []

    rss_url = str(source.get("rss_url", "") or "").strip()
    if not rss_url:
        return []

    feed = feedparser.parse(rss_url)
    return parse_rss_entries(source, feed)


def parse_rss_entries(source: dict[str, Any], feed) -> list[dict[str, Any]]:
    entries = getattr(feed, "entries", []) or []
    items: list[dict[str, Any]] = []
    for entry in entries:
        raw_excerpt = (
            getattr(entry, "summary", "")
            or getattr(entry, "description", "")
            or getattr(entry, "subtitle", "")
            or ""
        )
        item = {
            "title": getattr(entry, "title", "") or "",
            "source_name": source.get("source_name", source.get("source_id", "")),
            "source_type": source.get("source_type", "rss"),
            "url": getattr(entry, "link", "") or source.get("url", ""),
            "published_at": _extract_published_at(entry),
            "fetched_at": datetime.now(timezone.utc).isoformat(),
            "summary": summarize_news_placeholder(getattr(entry, "title", "") or "", raw_excerpt),
            "tags": list(source.get("macro_categories", []) or []),
            "country_or_region": source.get("country_or_region", ""),
            "macro_category": "",
            "language": source.get("language", ""),
            "importance": "",
            "raw_excerpt": raw_excerpt,
            "status": "active",
        }
        items.append(normalize_news_item(item))
    return items


def fetch_all_enabled_rss_sources() -> list[dict[str, Any]]:
    config = load_news_sources()
    enabled_sources = get_enabled_sources(config)
    rss_sources = [
        source
        for source in enabled_sources
        if str(source.get("fetch_method", "")).lower() == "rss" and str(source.get("rss_url", "")).strip()
    ]

    if not rss_sources:
        return []

    items: list[dict[str, Any]] = []
    for source in rss_sources:
        try:
            items.extend(fetch_rss_source(source))
        except Exception:
            continue
    return items


def normalize_news_item(item: dict[str, Any]) -> dict[str, Any]:
    tagged_item = tag_news_item(item)
    source_name = str(tagged_item.get("source_name", "")).strip()
    title = str(tagged_item.get("title", "")).strip()
    url = str(tagged_item.get("url", "")).strip()
    published_at = str(tagged_item.get("published_at", "")).strip()
    news_id = str(tagged_item.get("news_id", "")).strip()
    if not news_id:
        raw_key = f"{source_name}|{title}|{url}|{published_at}"
        news_id = hashlib.sha1(raw_key.encode("utf-8")).hexdigest()[:16]

    normalized = tagged_item.copy()
    normalized["news_id"] = news_id
    normalized["title"] = title
    normalized["source_name"] = source_name
    normalized["source_type"] = str(normalized.get("source_type", "rss")).strip()
    normalized["url"] = url
    normalized["published_at"] = published_at
    normalized["fetched_at"] = str(normalized.get("fetched_at", datetime.now(timezone.utc).isoformat())).strip()
    normalized["summary"] = str(normalized.get("summary", "")).strip()
    normalized["country_or_region"] = str(normalized.get("country_or_region", "")).strip()
    normalized["language"] = str(normalized.get("language", "")).strip()
    normalized["importance"] = str(normalized.get("importance", "")).strip()
    normalized["raw_excerpt"] = str(normalized.get("raw_excerpt", "")).strip()
    normalized["status"] = str(normalized.get("status", "active")).strip()
    return normalized


def _extract_published_at(entry) -> str:
    parsed_candidates = [
        getattr(entry, "published", None),
        getattr(entry, "updated", None),
        getattr(entry, "created", None),
    ]
    for value in parsed_candidates:
        if value:
            try:
                return parsedate_to_datetime(value).isoformat()
            except (TypeError, ValueError, IndexError):
                return str(value)

    struct_candidates = [
        getattr(entry, "published_parsed", None),
        getattr(entry, "updated_parsed", None),
    ]
    for value in struct_candidates:
        if value:
            try:
                return datetime(*value[:6], tzinfo=timezone.utc).isoformat()
            except (TypeError, ValueError):
                continue

    return ""
