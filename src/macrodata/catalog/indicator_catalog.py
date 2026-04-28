import pandas as pd

from macrodata.core.registry import get_indicator_registry


def load_indicator_catalog() -> list[dict]:
    return get_indicator_registry(as_dataframe=False)


def indicator_catalog_to_dataframe() -> pd.DataFrame:
    return get_indicator_registry(as_dataframe=True)
