from __future__ import annotations

import pandas as pd
import statsmodels.api as sm
from statsmodels.stats.outliers_influence import variance_inflation_factor


def calculate_basic_stats(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    numeric = df.loc[:, columns].apply(pd.to_numeric, errors="coerce")
    summary = numeric.agg(["count", "mean", "std", "min", "median", "max"]).T
    summary["missing_count"] = len(numeric) - summary["count"]
    return summary.reset_index().rename(columns={"index": "column"})


def calculate_correlation_matrix(df: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    numeric = df.loc[:, columns].apply(pd.to_numeric, errors="coerce")
    return numeric.corr()


def calculate_vif(df: pd.DataFrame, x_cols: list[str]) -> pd.DataFrame:
    if not x_cols:
        return pd.DataFrame(columns=["variable", "vif"])

    numeric = df.loc[:, x_cols].apply(pd.to_numeric, errors="coerce").dropna()
    if numeric.empty:
        return pd.DataFrame(columns=["variable", "vif"])
    if len(x_cols) == 1:
        return pd.DataFrame([{"variable": x_cols[0], "vif": float("nan")}])

    design_matrix = sm.add_constant(numeric, has_constant="add")
    vif_rows = []
    for index, column in enumerate(design_matrix.columns):
        if column == "const":
            continue
        vif_rows.append(
            {
                "variable": column,
                "vif": float(variance_inflation_factor(design_matrix.values, index)),
            }
        )
    return pd.DataFrame(vif_rows)


def residual_summary(residuals: pd.Series) -> dict[str, float]:
    numeric = pd.to_numeric(residuals, errors="coerce").dropna()
    return {
        "count": float(numeric.count()),
        "mean": float(numeric.mean()),
        "std": float(numeric.std(ddof=0)),
        "min": float(numeric.min()),
        "max": float(numeric.max()),
    }


def check_time_series_warning(df: pd.DataFrame, y_col: str, x_cols: list[str]) -> list[str]:
    _ = (df, y_col, x_cols)
    return [
        "宏观时间序列水平值回归可能存在伪回归。",
        "如果变量存在共同趋势，建议使用同比、环比、差分或增长率。",
        "若样本存在自相关，建议考虑 HAC 标准误。",
        "当前模块仅提供探索性分析，不替代正式计量模型检验。",
    ]
