from __future__ import annotations

import math
import re
from pathlib import Path


FRONT_MATTER_PATTERN = re.compile(r"^---\s*\n(.*?)\n---\s*\n?", re.DOTALL)
HEADING_PATTERN = re.compile(r"^(#{1,6})\s+(.*)$", re.MULTILINE)


def read_markdown(path: str | Path) -> str:
    return Path(path).read_text(encoding="utf-8")


def strip_front_matter(md_text: str) -> str:
    return FRONT_MATTER_PATTERN.sub("", md_text, count=1)


def extract_headings(md_text: str) -> list[dict[str, str | int]]:
    content = strip_front_matter(md_text)
    headings: list[dict[str, str | int]] = []
    for match in HEADING_PATTERN.finditer(content):
        level = len(match.group(1))
        text = match.group(2).strip()
        anchor = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", text.lower()).strip("-")
        headings.append({"level": level, "text": text, "anchor": anchor})
    return headings


def estimate_reading_time(md_text: str) -> int:
    content = strip_front_matter(md_text)
    tokens = re.findall(r"[\u4e00-\u9fff]|[A-Za-z0-9_]+", content)
    minutes = math.ceil(len(tokens) / 250) if tokens else 1
    return max(minutes, 1)
