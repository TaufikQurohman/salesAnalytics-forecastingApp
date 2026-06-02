from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.ensemble import GradientBoostingRegressor, RandomForestRegressor
from sklearn.linear_model import LinearRegression
from sklearn.metrics import mean_absolute_error, mean_squared_error


@dataclass
class ForecastResult:
    forecast: pd.DataFrame
    chart_data: pd.DataFrame
    metrics: dict[str, float] | None
    method: str
    message: str
    model_comparison: pd.DataFrame


FEATURE_COLUMNS = [
    "month_index",
    "month_number",
    "quarter",
    "lag_1",
    "lag_2",
    "rolling_mean_3",
]


def prepare_monthly_sales(monthly_revenue: pd.DataFrame) -> pd.DataFrame:
    """Normalize monthly revenue to month/revenue columns."""
    if monthly_revenue.empty:
        return pd.DataFrame(columns=["month", "revenue"])

    monthly_sales = monthly_revenue[["month", "revenue"]].copy()
    monthly_sales["month"] = pd.to_datetime(monthly_sales["month"], errors="coerce")
    monthly_sales["revenue"] = pd.to_numeric(monthly_sales["revenue"], errors="coerce")
    monthly_sales = monthly_sales.dropna(subset=["month", "revenue"])
    return monthly_sales.sort_values("month").reset_index(drop=True)


def _add_features(df: pd.DataFrame) -> pd.DataFrame:
    featured = df.copy().sort_values("month").reset_index(drop=True)
    featured["month_index"] = np.arange(len(featured))
    featured["month_number"] = featured["month"].dt.month
    featured["quarter"] = featured["month"].dt.quarter
    featured["lag_1"] = featured["revenue"].shift(1)
    featured["lag_2"] = featured["revenue"].shift(2)
    featured["rolling_mean_3"] = featured["revenue"].shift(1).rolling(window=3, min_periods=1).mean()
    return featured


def _moving_average_forecast(history: pd.DataFrame, periods: int) -> pd.DataFrame:
    last_month = history["month"].max()
    future_months = pd.date_range(last_month + pd.offsets.MonthBegin(1), periods=periods, freq="MS")
    window = history["revenue"].tail(min(3, len(history)))
    value = float(window.mean()) if not window.empty else 0
    return pd.DataFrame({"month": future_months, "forecast_revenue": np.repeat(value, periods)})


def _get_models() -> dict[str, object]:
    return {
        "Linear Regression": LinearRegression(),
        "RandomForestRegressor": RandomForestRegressor(n_estimators=300, random_state=42, min_samples_leaf=1),
        "GradientBoostingRegressor": GradientBoostingRegressor(random_state=42),
    }


def _forecast_with_model(history: pd.DataFrame, periods: int, model: object) -> pd.DataFrame:
    featured = _add_features(history).dropna(subset=FEATURE_COLUMNS)
    model.fit(featured[FEATURE_COLUMNS], featured["revenue"])

    extended = history.copy().sort_values("month").reset_index(drop=True)
    forecasts: list[dict[str, float | pd.Timestamp]] = []

    for _ in range(periods):
        next_month = extended["month"].iloc[-1] + pd.offsets.MonthBegin(1)
        placeholder = pd.DataFrame({"month": [next_month], "revenue": [np.nan]})
        feature_source = pd.concat([extended, placeholder], ignore_index=True)
        next_features = _add_features(feature_source).iloc[[-1]]
        predicted = float(model.predict(next_features[FEATURE_COLUMNS])[0])
        predicted = max(predicted, 0)

        forecasts.append({"month": next_month, "forecast_revenue": predicted})
        extended = pd.concat(
            [extended, pd.DataFrame({"month": [next_month], "revenue": [predicted]})],
            ignore_index=True,
        )

    return pd.DataFrame(forecasts)


def _calculate_metrics(actual: np.ndarray, predictions: np.ndarray) -> dict[str, float]:
    non_zero_mask = actual != 0
    mape = (
        float(np.mean(np.abs((actual[non_zero_mask] - predictions[non_zero_mask]) / actual[non_zero_mask])) * 100)
        if non_zero_mask.any()
        else np.nan
    )

    return {
        "mae": float(mean_absolute_error(actual, predictions)),
        "rmse": float(np.sqrt(mean_squared_error(actual, predictions))),
        "mape": mape,
    }


def _evaluate_moving_average(history: pd.DataFrame) -> dict[str, float] | None:
    if len(history) < 5:
        return None

    test_size = min(6, max(2, len(history) // 4))
    train = history.iloc[:-test_size].copy()
    test = history.iloc[-test_size:].copy()

    predictions: list[float] = []
    rolling_history = train["revenue"].tolist()

    for actual in test["revenue"]:
        predictions.append(float(np.mean(rolling_history[-3:])))
        rolling_history.append(float(actual))

    return _calculate_metrics(test["revenue"].to_numpy(), np.array(predictions))


def compare_models(history: pd.DataFrame) -> pd.DataFrame:
    """Compare stable baseline models and return metrics sorted by MAPE."""
    history = prepare_monthly_sales(history)
    rows: list[dict[str, float | str]] = []

    moving_average_metrics = _evaluate_moving_average(history)
    if moving_average_metrics:
        rows.append({"model": "Moving Average", **moving_average_metrics})

    featured = _add_features(history).dropna(subset=FEATURE_COLUMNS)
    if len(featured) < 8:
        return pd.DataFrame(rows, columns=["model", "mae", "rmse", "mape"])

    test_size = min(6, max(2, len(featured) // 4))
    train = featured.iloc[:-test_size]
    test = featured.iloc[-test_size:]

    if train.empty or test.empty:
        return pd.DataFrame(rows, columns=["model", "mae", "rmse", "mape"])

    actual = test["revenue"].to_numpy()

    for model_name, model in _get_models().items():
        model.fit(train[FEATURE_COLUMNS], train["revenue"])
        predictions = np.maximum(model.predict(test[FEATURE_COLUMNS]), 0)
        rows.append({"model": model_name, **_calculate_metrics(actual, predictions)})

    comparison = pd.DataFrame(rows)
    if comparison.empty:
        return pd.DataFrame(columns=["model", "mae", "rmse", "mape"])

    return comparison.sort_values(["mape", "rmse"], ascending=True, na_position="last").reset_index(drop=True)


def forecast_revenue(monthly_revenue: pd.DataFrame, periods: int = 3) -> ForecastResult:
    """Forecast future monthly revenue with Random Forest and moving-average fallback."""
    history = prepare_monthly_sales(monthly_revenue)

    if history.empty:
        empty_forecast = pd.DataFrame(columns=["month", "forecast_revenue"])
        empty_comparison = pd.DataFrame(columns=["model", "mae", "rmse", "mape"])
        return ForecastResult(empty_forecast, empty_forecast, None, "Unavailable", "Data revenue bulanan kosong.", empty_comparison)

    comparison = compare_models(history)

    if len(history) < 6:
        forecast = _moving_average_forecast(history, periods)
        method = "Moving Average"
        message = "Data bulanan masih sedikit, sehingga forecasting memakai moving average."
        metrics = comparison.iloc[0][["mae", "rmse", "mape"]].to_dict() if not comparison.empty else None
    else:
        method = str(comparison["model"].iloc[0]) if not comparison.empty else "RandomForestRegressor"
        if method == "Moving Average":
            forecast = _moving_average_forecast(history, periods)
        else:
            model = _get_models().get(method, RandomForestRegressor(n_estimators=300, random_state=42, min_samples_leaf=1))
            forecast = _forecast_with_model(history, periods, model)
        metrics = comparison.iloc[0][["mae", "rmse", "mape"]].to_dict() if not comparison.empty else None
        message = f"Forecasting memakai model terbaik dari model comparison: {method}."

    actual_chart = history.rename(columns={"revenue": "value"}).assign(series="Actual Revenue")
    forecast_chart = forecast.rename(columns={"forecast_revenue": "value"}).assign(series="Forecast Revenue")
    chart_data = pd.concat([actual_chart[["month", "value", "series"]], forecast_chart[["month", "value", "series"]]])

    return ForecastResult(forecast, chart_data, metrics, method, message, comparison)
