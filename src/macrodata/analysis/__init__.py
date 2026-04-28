"""Regression lab utilities for exploratory macro data analysis."""

from macrodata.analysis.dataset_builder import (
    align_by_time,
    build_regression_dataset,
    discover_available_datasets,
    drop_missing_for_regression,
    infer_numeric_columns,
    infer_time_column,
    load_dataset,
)
from macrodata.analysis.diagnostics import (
    calculate_basic_stats,
    calculate_correlation_matrix,
    calculate_vif,
    check_time_series_warning,
    residual_summary,
)
from macrodata.analysis.plotting import (
    plot_correlation_heatmap,
    plot_residuals,
    plot_scatter_with_fit,
    plot_time_series,
)
from macrodata.analysis.regression import (
    add_fitted_and_residuals,
    export_regression_result,
    format_equation,
    make_regression_summary_dict,
    regression_result_to_dataframe,
    run_ols,
)
from macrodata.analysis.transformations import apply_transformation

__all__ = [
    "add_fitted_and_residuals",
    "align_by_time",
    "apply_transformation",
    "build_regression_dataset",
    "calculate_basic_stats",
    "calculate_correlation_matrix",
    "calculate_vif",
    "check_time_series_warning",
    "discover_available_datasets",
    "drop_missing_for_regression",
    "export_regression_result",
    "format_equation",
    "infer_numeric_columns",
    "infer_time_column",
    "load_dataset",
    "make_regression_summary_dict",
    "plot_correlation_heatmap",
    "plot_residuals",
    "plot_scatter_with_fit",
    "plot_time_series",
    "regression_result_to_dataframe",
    "residual_summary",
    "run_ols",
]
