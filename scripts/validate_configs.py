import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.core.config_loader import (
    load_chapters_config,
    load_data_format_config,
    load_indicator_config,
    load_release_calendar,
    load_sources_config,
    load_yaml,
    resolve_path,
)


YAML_FILES = [
    "config/project.yaml",
    "config/chapters.yaml",
    "config/sources.yaml",
    "config/release_calendar.yaml",
    "config/analysis/regression_lab.yaml",
    "config/indicators/indicator_schema.yaml",
    "config/indicators/chapter_01_placeholder.yaml",
    "config/data_formats/data_format_schema.yaml",
    "config/data_formats/chapter_01_placeholder.yaml",
    "books/macroeconomic_data_analysis_manual/chapter_index.yaml",
]


def validate_yaml_readable(errors: list[str]) -> None:
    for path in YAML_FILES:
        try:
            load_yaml(path)
            print(f"OK YAML: {path}")
        except Exception as exc:
            errors.append(f"YAML 读取失败 {path}: {exc}")


def validate_chapter_references(errors: list[str]) -> None:
    chapters = load_chapters_config().get("chapters", [])
    for chapter in chapters:
        for key in ["note_path", "indicator_config", "data_format_config"]:
            target = resolve_path(chapter[key])
            if not target.exists():
                errors.append(f"章节 {chapter.get('chapter_id')} 引用不存在: {key}={target}")
            else:
                print(f"OK reference: {key} -> {target}")


def validate_placeholder_structures(errors: list[str]) -> None:
    sources = load_sources_config().get("sources", [])
    rules = load_release_calendar().get("release_rules", [])
    indicators = load_indicator_config("config/indicators/chapter_01_placeholder.yaml").get("indicators", [])
    formats = load_data_format_config("config/data_formats/chapter_01_placeholder.yaml").get("data_formats", [])

    if not sources or sources[0].get("source_id") != "placeholder_source":
        errors.append("sources.yaml 缺少 placeholder_source。")
    if not rules or rules[0].get("update_rule_id") != "placeholder_update_rule":
        errors.append("release_calendar.yaml 缺少 placeholder_update_rule。")
    if not indicators or indicators[0].get("indicator_id") != "example_placeholder":
        errors.append("chapter_01_placeholder.yaml 缺少 example_placeholder 指标。")
    if not formats or formats[0].get("format_id") != "example_placeholder_format":
        errors.append("chapter_01_placeholder.yaml 缺少 example_placeholder_format 数据格式。")


def validate_regression_lab_config(errors: list[str]) -> None:
    config = load_yaml("config/analysis/regression_lab.yaml")
    required_keys = [
        "default_data_priority",
        "allowed_transformations",
        "allowed_standard_errors",
        "default_hac_lags",
        "warning_texts",
        "output_dir",
    ]
    for key in required_keys:
        if key not in config:
            errors.append(f"regression_lab.yaml 缺少字段: {key}")
        else:
            print(f"OK regression config key: {key}")


def main() -> int:
    errors: list[str] = []
    validate_yaml_readable(errors)
    validate_chapter_references(errors)
    validate_placeholder_structures(errors)
    validate_regression_lab_config(errors)

    if errors:
        print("\n配置检查未通过:")
        for error in errors:
            print(f"- {error}")
        return 1

    print("\n配置检查通过。")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
