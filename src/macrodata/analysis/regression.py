from __future__ import annotations

from datetime import datetime
from pathlib import Path

import pandas as pd
import statsmodels.api as sm


def run_ols(
    df: pd.DataFrame,
    y_col: str,
    x_cols: list[str],
    add_constant: bool = True,
    robust_se: str | None = None,
    hac_maxlags: int | None = None,
):
    if not x_cols:
        raise ValueError("x_cols cannot be empty.")

    y = pd.to_numeric(df[y_col], errors="coerce")
    x = df.loc[:, x_cols].apply(pd.to_numeric, errors="coerce")
    if add_constant:
        x = sm.add_constant(x, has_constant="add")

    model = sm.OLS(y, x, missing="drop")
    robust_key = robust_se.upper() if robust_se else None

    if robust_key is None:
        result = model.fit()
    elif robust_key in {"HC1", "HC3"}:
        result = model.fit(cov_type=robust_key)
    elif robust_key == "HAC":
        result = model.fit(cov_type="HAC", cov_kwds={"maxlags": hac_maxlags or 1})
    else:
        raise ValueError(f"Unsupported robust_se option: {robust_se}")

    result.macrodata_meta = {
        "y_col": y_col,
        "x_cols": x_cols,
        "add_constant": add_constant,
        "robust_se": robust_key,
        "hac_maxlags": hac_maxlags,
    }
    return result


def format_equation(result, y_col: str, x_cols: list[str], precision: int = 4) -> str:
    params = result.params
    intercept = params.get("const", 0.0)
    equation = f"{y_col} = {intercept:.{precision}f}"
    for column in x_cols:
        coefficient = params.get(column, 0.0)
        sign = "+" if coefficient >= 0 else "-"
        equation += f" {sign} {abs(coefficient):.{precision}f} * {column}"
    return equation


def regression_result_to_dataframe(result) -> pd.DataFrame:
    conf_int = result.conf_int()
    return pd.DataFrame(
        {
            "term": result.params.index,
            "coefficient": result.params.values,
            "std_error": result.bse.values,
            "t_value": result.tvalues.values,
            "p_value": result.pvalues.values,
            "conf_low": conf_int.iloc[:, 0].values,
            "conf_high": conf_int.iloc[:, 1].values,
        }
    )


def make_regression_summary_dict(result) -> dict[str, float | int | str | None]:
    meta = getattr(result, "macrodata_meta", {})
    y_col = meta.get("y_col", "y")
    x_cols = meta.get("x_cols", [])
    return {
        "r_squared": float(result.rsquared),
        "adj_r_squared": float(result.rsquared_adj),
        "nobs": int(result.nobs),
        "aic": float(result.aic),
        "bic": float(result.bic),
        "cov_type": getattr(result, "cov_type", None),
        "equation_string": format_equation(result, y_col=y_col, x_cols=x_cols),
    }


def add_fitted_and_residuals(df: pd.DataFrame, result, y_col: str, x_cols: list[str]) -> pd.DataFrame:
    meta = getattr(result, "macrodata_meta", {})
    add_constant = meta.get("add_constant", True)

    output = df.copy()
    x = output.loc[:, x_cols].apply(pd.to_numeric, errors="coerce")
    if add_constant:
        x = sm.add_constant(x, has_constant="add")

    output["fitted_value"] = result.predict(x)
    output["residual"] = pd.to_numeric(output[y_col], errors="coerce") - output["fitted_value"]
    return output


def export_regression_result(result, output_dir: str | Path, prefix: str) -> dict[str, str]:
    output_path = Path(output_dir)
    output_path.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    coefficients_path = output_path / f"{prefix}_{timestamp}_coefficients.csv"
    summary_path = output_path / f"{prefix}_{timestamp}_summary.csv"

    regression_result_to_dataframe(result).to_csv(coefficients_path, index=False, encoding="utf-8-sig")
    pd.DataFrame([make_regression_summary_dict(result)]).to_csv(summary_path, index=False, encoding="utf-8-sig")

    return {
        "coefficients_csv": str(coefficients_path),
        "summary_csv": str(summary_path),
    }
