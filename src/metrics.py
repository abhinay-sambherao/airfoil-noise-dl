"""Regression metrics and evaluation helpers."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


def regression_metrics(y_true, y_pred) -> dict:
    """Return standard regression metrics in original target units."""
    y_true = np.asarray(y_true).ravel()
    y_pred = np.asarray(y_pred).ravel()
    mse = mean_squared_error(y_true, y_pred)
    return {
        "mae": float(mean_absolute_error(y_true, y_pred)),
        "mse": float(mse),
        "rmse": float(np.sqrt(mse)),
        "r2": float(r2_score(y_true, y_pred)),
    }


def format_metrics(metrics: dict) -> str:
    return (
        f"MAE={metrics['mae']:.3f} dB, "
        f"RMSE={metrics['rmse']:.3f} dB, "
        f"MSE={metrics['mse']:.3f} dB^2, "
        f"R2={metrics['r2']:.4f}"
    )
