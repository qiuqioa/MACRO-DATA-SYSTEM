import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.news.news_sources import get_enabled_sources, load_news_sources, validate_news_sources


def main() -> int:
    config = load_news_sources()
    report = validate_news_sources(config)

    print(f"Total sources: {len(report['sources'])}")
    print(f"Enabled sources: {len(get_enabled_sources(config))}")

    if report["warnings"]:
        print("Warnings:")
        for warning in report["warnings"]:
            print(f"- {warning}")

    if report["errors"]:
        print("Validation failed:")
        for error in report["errors"]:
            print(f"- {error}")
        return 1

    print("News sources validation passed.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
