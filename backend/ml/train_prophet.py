"""
SmartLine AI — Prophet Model Training Script
backend/ml/train_prophet.py

Executes dataset loading, 30-minute time-slot aggregation, 80/20 chronological
train-test split, Meta Prophet fitting, evaluation, visual component plotting,
model serialization, and sample time-context prediction verification.
"""

import os
import logging
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

# Suppress Prophet / CmdStanPy verbose logs
logging.getLogger("cmdstanpy").setLevel(logging.WARNING)
logging.getLogger("prophet").setLevel(logging.WARNING)

from prophet_model import (
    load_dataset,
    prepare_time_series,
    train_model,
    evaluate_model,
    save_model,
    predict_time_context,
    REGRESSORS
)

sns.set_theme(style="whitegrid")


def run_prophet_pipeline():
    dataset_path = "OPD_Queue_Data_500.xlsx"
    model_dir = os.path.join("backend", "ml", "models")
    plots_dir = os.path.join("backend", "ml", "plots")
    os.makedirs(model_dir, exist_ok=True)
    os.makedirs(plots_dir, exist_ok=True)

    print("=" * 60)
    print("      SMARTLINE AI — PROPHET TIME-SERIES FORECAST PIPELINE")
    print("=" * 60)

    # 1. Load Dataset & Prepare Time-Series
    print(f"\n[1/6] Loading dataset from: {dataset_path}...")
    raw_df = load_dataset(dataset_path)
    ts_df = prepare_time_series(raw_df, freq="30min")

    min_date = ts_df["ds"].min().strftime("%Y-%m-%d %H:%M")
    max_date = ts_df["ds"].max().strftime("%Y-%m-%d %H:%M")
    total_slots = len(ts_df)

    print(f"      Data Period:            {min_date} to {max_date}")
    print(f"      Time Granularity:       30-minute time-slot aggregation")
    print(f"      Total Time-Slots (y):   {total_slots}")
    print(f"      Regressors Included:    {', '.join(REGRESSORS)}")

    # 2. Chronological Train / Test Split
    print("\n[2/6] Performing Chronological Train/Test split (80/20)...")
    split_idx = int(total_slots * 0.8)
    train_df = ts_df.iloc[:split_idx].copy()
    test_df = ts_df.iloc[split_idx:].copy()

    print(f"      Training slots (80%):   {len(train_df)} ({train_df['ds'].min().strftime('%Y-%m-%d')} to {train_df['ds'].max().strftime('%Y-%m-%d')})")
    print(f"      Testing slots (20%):    {len(test_df)} ({test_df['ds'].min().strftime('%Y-%m-%d')} to {test_df['ds'].max().strftime('%Y-%m-%d')})")

    # 3. Train Prophet Model
    print("\n[3/6] Fitting Meta Prophet model (Weekly & Daily seasonality active)...")
    print("      Note: Yearly seasonality explicitly disabled (dataset span = 21 days).")
    model = train_model(train_df)

    # 4. Evaluate Model
    print("\n[4/6] Evaluating forecast performance on chronological test set...")
    metrics = evaluate_model(model, test_df)

    print(f"      MAE:   {metrics['MAE']:.4f} minutes")
    print(f"      MSE:   {metrics['MSE']:.4f}")
    print(f"      RMSE:  {metrics['RMSE']:.4f} minutes")
    print(f"      R²:    {metrics['R2']:.4f}")

    # 5. Save Artifacts & Visual Plots
    model_path = os.path.join(model_dir, "prophet_wait_model.pkl")
    save_model(model, model_path)
    print(f"\n[5/6] Saved Prophet model to: {model_path}")

    # Plot actual vs forecast
    plot_prophet_forecast(metrics["merged_df"], plots_dir)

    # Plot Prophet decomposition components
    full_forecast = model.predict(ts_df[["ds"] + REGRESSORS])
    plot_prophet_components(model, full_forecast, plots_dir)
    print(f"      Saved diagnostic plots to: {plots_dir}")

    # 6. Verify Sample Time-Context Prediction
    print("\n[6/6] Verifying sample predict_time_context() function...")
    sample_dt = "2026-01-24 10:30:00"
    sample_res = predict_time_context(
        datetime_value=sample_dt,
        peak_hour=True,
        holiday_season=False,
        weather_condition="Sunny",
        model=model
    )
    print(f"      Sample Prediction for '{sample_dt}':")
    print(f"      {sample_res}")

    # Final Report
    print("\n" + "=" * 60)
    print("           PROPHET MODEL SUMMARY REPORT")
    print("=" * 60)
    print(f"Data Period:                 {min_date} to {max_date} (21 days)")
    print(f"Number of Observations:      {total_slots} 30-minute time slots")
    print(f"Time Granularity:            30-minute slot aggregation")
    print(f"Seasonality Used:            Weekly = True, Daily = True, Yearly = False")
    print(f"Regressors Used:             peak_hour, holiday_season, rain_weather")
    print("-" * 60)
    print(f"MAE:                         {metrics['MAE']:.4f} minutes")
    print(f"MSE:                         {metrics['MSE']:.4f}")
    print(f"RMSE:                        {metrics['RMSE']:.4f} minutes")
    print(f"R² Score:                    {metrics['R2']:.4f}")
    print("-" * 60)
    print("Dataset Limitations:")
    print("  - Data spans 21 calendar days (Jan 2 - Jan 23, 2026).")
    print("  - Yearly seasonality & multi-month festival trends cannot be estimated.")
    print("  - Serves as a macro time-context signal for SmartLine AI ensemble.")
    print("=" * 60 + "\n")


def plot_prophet_forecast(merged_df, plots_dir):
    plt.figure(figsize=(12, 6))
    plt.plot(merged_df["ds"], merged_df["y"], "k.", label="Actual Wait Time (y)")
    plt.plot(merged_df["ds"], merged_df["yhat"], "b-", label="Prophet Forecast (yhat)", linewidth=2)
    plt.fill_between(
        merged_df["ds"],
        merged_df["yhat_lower"],
        merged_df["yhat_upper"],
        color="#1f77b4",
        alpha=0.25,
        label="80% Confidence Interval"
    )
    plt.title("SmartLine AI Prophet — Actual vs Forecasted Waiting Time (Test Set)", fontsize=13, fontweight="bold")
    plt.xlabel("Timestamp (ds)", fontsize=11)
    plt.ylabel("Waiting Time (minutes)", fontsize=11)
    plt.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "prophet_actual_vs_forecast.png"), dpi=300)
    plt.close()


def plot_prophet_components(model, forecast, plots_dir):
    fig = model.plot_components(forecast)
    fig.suptitle("SmartLine AI Prophet — Time-Series Decomposition Components", fontsize=13, fontweight="bold", y=1.02)
    plt.tight_layout()
    fig.savefig(os.path.join(plots_dir, "prophet_components.png"), dpi=300)
    plt.close(fig)


if __name__ == "__main__":
    run_prophet_pipeline()
