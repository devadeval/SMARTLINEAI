"""
SmartLine AI — Prophet OPD Waiting-Time Time-Series Model
backend/ml/prophet_model.py

Time-series forecasting module using Meta/Facebook Prophet.
Captures daily, weekly, peak-hour, and holiday time-context dynamics.
"""

import os
import joblib
import numpy as np
import pandas as pd
from prophet import Prophet
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


REGRESSORS = ["peak_hour", "holiday_season", "rain_weather"]


def load_dataset(filepath: str) -> pd.DataFrame:
    """
    Loads Excel dataset.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dataset file not found at: {filepath}")
    return pd.read_excel(filepath)


def prepare_time_series(df: pd.DataFrame, freq: str = "30min") -> pd.DataFrame:
    """
    Cleans dataset, filters missing targets, constructs datetime ds,
    aggregates into regular time-slots (default 30-min), and extracts regressors.
    """
    df = df.copy()

    # Filter out missing target records (No Show / Cancelled)
    if "waiting_time_minutes" in df.columns:
        df = df[df["waiting_time_minutes"].notnull()].copy()

    # Construct combined datetime timestamp
    if "appointment_date" in df.columns and "check_in_time" in df.columns:
        df["ds_full"] = pd.to_datetime(
            df["appointment_date"].astype(str) + " " + df["check_in_time"].astype(str),
            errors="coerce"
        )
    else:
        raise ValueError("Dataset missing appointment_date or check_in_time columns.")

    df = df.dropna(subset=["ds_full"]).copy()

    # Floor timestamps to 30-minute time-slots for proper time-series aggregation
    df["ds"] = df["ds_full"].dt.floor(freq)

    # Encode binary regressors
    df["peak_hour_num"] = df["peak_hour"].astype(int) if "peak_hour" in df.columns else 0
    df["holiday_num"] = df["holiday_season"].astype(int) if "holiday_season" in df.columns else 0
    df["rain_num"] = (df["weather_condition"].astype(str).str.lower() == "rain").astype(int) if "weather_condition" in df.columns else 0

    # Aggregate by time-slot
    agg_df = df.groupby("ds").agg(
        y=("waiting_time_minutes", "mean"),
        peak_hour=("peak_hour_num", "max"),
        holiday_season=("holiday_num", "max"),
        rain_weather=("rain_num", "max")
    ).reset_index()

    # Sort chronologically
    agg_df = agg_df.sort_values("ds").reset_index(drop=True)
    return agg_df


def train_model(train_df: pd.DataFrame, params: dict = None) -> Prophet:
    """
    Configures and fits Meta Prophet time-series model.
    Yearly seasonality is disabled due to 21-day dataset span.
    Weekly & daily seasonality and custom regressors are enabled.
    """
    default_params = {
        "yearly_seasonality": False,
        "weekly_seasonality": True,
        "daily_seasonality": True,
        "interval_width": 0.80,
        "seasonality_mode": "additive"
    }

    if params:
        default_params.update(params)

    m = Prophet(**default_params)

    # Add extra operational regressors
    for reg in REGRESSORS:
        if reg in train_df.columns:
            m.add_regressor(reg)

    m.fit(train_df)
    return m


def evaluate_model(model: Prophet, test_df: pd.DataFrame) -> dict:
    """
    Evaluates Prophet predictions on chronological test set.
    """
    forecast_cols = ["ds"] + [col for col in REGRESSORS if col in test_df.columns]
    forecast = model.predict(test_df[forecast_cols])

    merged = test_df.merge(forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]], on="ds")
    y_true = merged["y"].values
    y_pred = merged["yhat"].values
    residuals = y_true - y_pred

    mae = mean_absolute_error(y_true, y_pred)
    mse = mean_squared_error(y_true, y_pred)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_true, y_pred)

    metrics = {
        "MAE": float(mae),
        "MSE": float(mse),
        "RMSE": float(rmse),
        "R2": float(r2),
        "merged_df": merged,
        "residuals": residuals
    }
    return metrics


def save_model(model: Prophet, filepath: str):
    """
    Serializes Prophet model to disk.
    """
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    joblib.dump(model, filepath)


def load_model(filepath: str) -> Prophet:
    """
    Loads serialized Prophet model from disk.
    """
    if not os.path.exists(filepath):
        candidates = [
            filepath,
            os.path.join(os.path.dirname(__file__), "models", os.path.basename(filepath)),
            os.path.join("backend", "ml", "models", os.path.basename(filepath)),
            os.path.abspath(filepath)
        ]
        found = False
        for c in candidates:
            if os.path.exists(c):
                filepath = c
                found = True
                break
        if not found:
            raise FileNotFoundError(f"Prophet model file not found: {filepath}")
    return joblib.load(filepath)


def forecast_wait_time(
    datetime_value,
    peak_hour: bool = None,
    holiday_season: bool = None,
    weather_condition: str = None,
    model: Prophet = None,
    model_path: str = None
) -> dict:
    """
    Predicts expected OPD queue waiting time for a target datetime context.
    Returns structured prediction dictionary.
    """
    if model is None:
        if model_path is None:
            model_path = os.path.join("backend", "ml", "models", "prophet_wait_model.pkl")
        model = load_model(model_path)

    ds_target = pd.to_datetime(datetime_value)

    # Infer default regressor values if not provided
    if peak_hour is None:
        hour = ds_target.hour
        peak_hour_val = 1 if ((9 <= hour <= 12) or (16 <= hour <= 18)) else 0
    else:
        peak_hour_val = int(peak_hour)

    if holiday_season is None:
        holiday_val = 0
    else:
        holiday_val = int(holiday_season)

    if weather_condition is None:
        rain_val = 0
    else:
        rain_val = 1 if str(weather_condition).lower() == "rain" else 0

    input_df = pd.DataFrame([{
        "ds": ds_target,
        "peak_hour": peak_hour_val,
        "holiday_season": holiday_val,
        "rain_weather": rain_val
    }])

    forecast = model.predict(input_df)
    row = forecast.iloc[0]

    predicted_wait = max(0.0, round(float(row["yhat"]), 1))
    lower_bound = max(0.0, round(float(row["yhat_lower"]), 1))
    upper_bound = max(predicted_wait, round(float(row["yhat_upper"]), 1))

    return {
        "model": "prophet",
        "datetime": ds_target.strftime("%Y-%m-%d %H:%M:%S"),
        "predicted_wait_minutes": predicted_wait,
        "lower_bound": lower_bound,
        "upper_bound": upper_bound,
        "time_context_available": True
    }


# Alias function name as specified in prompt
predict_time_context = forecast_wait_time
