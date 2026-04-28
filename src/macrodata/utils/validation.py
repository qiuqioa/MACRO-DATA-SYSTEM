from pathlib import Path


def ensure_file_exists(path: Path) -> None:
    if not path.exists():
        raise FileNotFoundError(f"Missing file: {path}")


def ensure_required_keys(data: dict, keys: list[str], context: str) -> list[str]:
    return [key for key in keys if key not in data]
