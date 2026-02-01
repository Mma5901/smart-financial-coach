# Builds savings goal forecasts with Exponential Smoothing and guidance.
from __future__ import annotations

import pandas as pd
from statsmodels.tsa.holtwinters import ExponentialSmoothing


def _monthly_cashflow(transactions: pd.DataFrame) -> pd.DataFrame:
    """Aggregate monthly income and expenses."""
    df = transactions.copy()
    df["month"] = df["date"].dt.to_period("M").dt.to_timestamp()
    monthly = df.groupby("month")["amount"].sum().reset_index()
    monthly.rename(columns={"amount": "net_cashflow"}, inplace=True)
    return monthly


def _probabilistic_forecast(series: pd.Series, steps: int) -> dict:
    """Use Exponential Smoothing and simulate a simple confidence band."""
    # Exponential Smoothing gives a lightweight forecasting baseline for a demo.
    model = ExponentialSmoothing(series, trend="add", seasonal=None)
    fitted = model.fit(optimized=True)
    forecast = fitted.forecast(steps)

    residuals = series - fitted.fittedvalues
    sigma = residuals.std() if residuals.std() > 0 else 1.0

    lower = forecast - 1.28 * sigma
    upper = forecast + 1.28 * sigma

    return {
        "mean": forecast.tolist(),
        "lower": lower.tolist(),
        "upper": upper.tolist(),
    }


def build_goal_forecast(transactions: pd.DataFrame, goal_amount: float, months: int) -> dict:
    """Forecast savings trajectory and provide suggestions."""
    monthly = _monthly_cashflow(transactions)
    if monthly.empty or len(monthly) < 2:
        return {
            "on_track": False,
            "message": "Not enough history to forecast yet.",
            "forecast": {},
        }

    forecast = _probabilistic_forecast(monthly["net_cashflow"], months)
    expected_total = sum(forecast["mean"])
    on_track = expected_total >= goal_amount

    gap = max(goal_amount - expected_total, 0.0)
    gap_per_month = gap / months if months else gap

    suggestions = []
    if not on_track:
        suggestions.append(
            {
                "title": "Reduce flexible spend",
                "detail": (
                    f"Reduce discretionary spend by about ${gap_per_month:,.0f} per month "
                    "to hit your goal."
                ),
            }
        )
        suggestions.append(
            {
                "title": "Boost income",
                "detail": (
                    "Look for short-term gigs or sell unused items to close the gap faster."
                ),
            }
        )

    return {
        "on_track": on_track,
        "expected_savings": expected_total,
        "goal_amount": goal_amount,
        "months": months,
        "forecast": forecast,
        "suggestions": suggestions,
    }
