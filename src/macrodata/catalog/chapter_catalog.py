import pandas as pd

from macrodata.core.registry import get_chapter_registry


def load_chapter_catalog() -> list[dict]:
    return get_chapter_registry(as_dataframe=False)


def chapter_catalog_to_dataframe() -> pd.DataFrame:
    return get_chapter_registry(as_dataframe=True)
