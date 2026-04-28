import sys
from pathlib import Path

import pandas as pd

PROJECT_ROOT = Path(__file__).resolve().parents[1]
SRC_DIR = PROJECT_ROOT / "src"
if str(SRC_DIR) not in sys.path:
    sys.path.insert(0, str(SRC_DIR))

from macrodata.analysis.regression import (
    add_fitted_and_residuals,
    make_regression_summary_dict,
    regression_result_to_dataframe,
    run_ols,
)


def test_run_ols_returns_coefficients_and_metrics():
    df = pd.DataFrame(
        {
            "y": [1.0, 2.0, 3.1, 3.9, 5.2, 6.1],
            "x1": [1.0, 2.0, 3.0, 4.0, 5.0, 6.0],
            "x2": [2.0, 1.0, 0.0, 1.0, 2.0, 3.0],
        }
    )
    result = run_ols(df, y_col="y", x_cols=["x1", "x2"], add_constant=True)

    coefficients = regression_result_to_dataframe(result)
    summary = make_regression_summary_dict(result)
    enriched = add_fitted_and_residuals(df, result, y_col="y", x_cols=["x1", "x2"])

    assert not coefficients.empty
    assert "coefficient" in coefficients.columns
    assert "r_squared" in summary
    assert summary["nobs"] == len(df)
    assert "fitted_value" in enriched.columns
    assert "residual" in enriched.columns
