import pandas as pd

from macrodata.core.registry import get_data_format_registry


def load_format_catalog() -> list[dict]:
    return get_data_format_registry(as_dataframe=False)


def format_catalog_to_dataframe() -> pd.DataFrame:
    return get_data_format_registry(as_dataframe=True)
