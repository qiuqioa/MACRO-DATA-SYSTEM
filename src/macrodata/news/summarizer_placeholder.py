from __future__ import annotations

import html
import re


def summarize_news_placeholder(title: str, raw_excerpt: str) -> str:
    cleaned = re.sub(r"<[^>]+>", " ", raw_excerpt or "")
    cleaned = html.unescape(cleaned)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    if cleaned:
        return cleaned
    return f"{title}（当前无公开摘要，建议打开原文链接查看。）"
