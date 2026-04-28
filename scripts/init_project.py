from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]

REQUIRED_DIRS = [
    "docs",
    "books/macroeconomic_data_analysis_manual",
    "notes/chapter_templates",
    "notes/chapters",
    "config/indicators",
    "config/data_formats",
    "data/raw",
    "data/interim",
    "data/processed",
    "data/warehouse",
    "data/manual_import",
    "src/macrodata",
    "app_streamlit/pages",
    "scripts",
    "tests",
]


def main() -> None:
    for directory in REQUIRED_DIRS:
        (PROJECT_ROOT / directory).mkdir(parents=True, exist_ok=True)
    print(f"项目初始化完成：{PROJECT_ROOT}")


if __name__ == "__main__":
    main()
