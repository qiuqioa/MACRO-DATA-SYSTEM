import pandas as pd

from macrodata.core.registry import get_source_registry


def load_source_catalog() -> list[dict]:
    return get_source_registry(as_dataframe=False)


def source_catalog_to_dataframe() -> pd.DataFrame:
    return get_source_registry(as_dataframe=True)
