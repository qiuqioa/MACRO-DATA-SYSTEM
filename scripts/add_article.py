import argparse
import re
from datetime import date
from pathlib import Path

import yaml


PROJECT_ROOT = Path(__file__).resolve().parents[1]
ARTICLES_DIR = PROJECT_ROOT / "content" / "articles"


def slugify(text: str) -> str:
    slug = re.sub(r"[^\w\u4e00-\u9fff-]+", "-", text.lower()).strip("-_")
    return slug or "untitled"


def build_article_template(title: str, chapter_id: str, tags: list[str]) -> str:
    front_matter = {
        "title": title,
        "date": str(date.today()),
        "tags": tags,
        "chapter_id": chapter_id,
        "source": "personal",
    }
    header = yaml.safe_dump(front_matter, allow_unicode=True, sort_keys=False).strip()
    body = (
        "---\n"
        f"{header}\n"
        "---\n\n"
        f"# {title}\n\n"
        "这里开始写你的文章内容。\n"
    )
    return body


def main() -> int:
    parser = argparse.ArgumentParser(description="Create a new Markdown article template.")
    parser.add_argument("--title", required=True, help="Article title")
    parser.add_argument("--chapter_id", default="", help="Optional chapter id")
    parser.add_argument("--tags", nargs="*", default=[], help="Optional tags")
    args = parser.parse_args()

    ARTICLES_DIR.mkdir(parents=True, exist_ok=True)
    filename_base = f"{date.today().isoformat()}-{slugify(args.title)}"
    target_path = ARTICLES_DIR / f"{filename_base}.md"
    suffix = 1
    while target_path.exists():
        target_path = ARTICLES_DIR / f"{filename_base}-{suffix}.md"
        suffix += 1

    content = build_article_template(args.title, args.chapter_id, args.tags)
    target_path.write_text(content, encoding="utf-8")
    print(f"Article created: {target_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
