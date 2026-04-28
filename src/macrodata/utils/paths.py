from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[3]
CONFIG_DIR = PROJECT_ROOT / "config"
DATA_DIR = PROJECT_ROOT / "data"
WAREHOUSE_DIR = DATA_DIR / "warehouse"
CONTENT_DIR = PROJECT_ROOT / "content"
ARTICLES_DIR = CONTENT_DIR / "articles"
ANNOTATIONS_DIR = CONTENT_DIR / "annotations"
NEWS_DIR = CONTENT_DIR / "news"
OUTPUTS_DIR = PROJECT_ROOT / "outputs"


def project_path(*parts: str) -> Path:
    return PROJECT_ROOT.joinpath(*parts)
