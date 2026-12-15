"""
SmartLine AI — XGBoost Model Training Script
backend/ml/train_xgboost.py

Executes dataset loading, validation, leakage filtering, 80/20 train-test split,
cross-validation, model training, metric evaluation, visualization plotting,
model serialization, and sample inference verification.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split, KFold, cross_val_score

from xgboost_model import (
    load_dataset,
    validate_dataset,
    preprocess_data,
    train_model,
    evaluate_model,
    save_model,
    get_feature_importance,
    predict_wait_time,
    EXCLUDED_IDENTIFIERS,
    EXCLUDED_TARGET_LEAKAGE
)

# Set visual style
plt.style.use("ggplot")
sns.set_theme(style="whitegrid")


def run_training_pipeline():
    dataset_path = "OPD_Queue_Data_500.xlsx"
    model_dir = os.path.join("backend", "ml", "models")
    plots_dir = os.path.join("backend", "ml", "plots")
    os.makedirs(model_dir, exist_ok=True)
    os.makedirs(plots_dir, exist_ok=True)

    print("=" * 60)
    print("      SMARTLINE AI — XGBOOST MODEL TRAINING PIPELINE")
    print("=" * 60)

    # 1. Load Dataset
    print(f"\n[1/7] Loading dataset from: {dataset_path}...")
    df_raw = load_dataset(dataset_path)
    val_summary = validate_dataset(df_raw)

    print(f"      Total records: {val_summary['total_records']}")
    print(f"      Valid regression records (non-null target): {val_summary['valid_records']}")
    print(f"      Excluded missing target records (No Show): {val_summary['missing_target_records']}")
    print(f"      Duplicate rows: {val_summary['duplicate_rows']}")

    # 2. Preprocess Data & Prevent Leakage
    print("\n[2/7] Preprocessing data and building feature pipeline...")
    X, y, preprocessor, feature_names, df_engineered = preprocess_data(df_raw, is_training=True)

    print(f"      Total features after One-Hot Encoding: {X.shape[1]}")
    print(f"      Excluded Identifier Columns: {EXCLUDED_IDENTIFIERS}")
    print(f"      Excluded Leakage Columns: {EXCLUDED_TARGET_LEAKAGE}")

    # 3. Train / Test Split
    print("\n[3/7] Performing 80/20 Train/Test split (random_state=42)...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42
    )
    print(f"      Training samples: {len(X_train)} (80%)")
    print(f"      Testing samples:  {len(X_test)} (20%)")

    # 4. Cross-Validation & Model Training
    print("\n[4/7] Running 5-Fold Cross-Validation and training XGBoostRegressor...")
    cv = KFold(n_splits=5, shuffle=True, random_state=42)
    temp_model = train_model(X_train, y_train)
    cv_scores = cross_val_score(temp_model, X_train, y_train, cv=cv, scoring="neg_mean_absolute_error")
    cv_mae = -np.mean(cv_scores)
    print(f"      5-Fold CV MAE: {cv_mae:.4f} minutes")

    # Chronological Split Benchmark for comparison
    df_sorted = df_engineered.sort_values(by=["appointment_date", "check_in_time"])
    X_chrono, y_chrono, _, _, _ = preprocess_data(df_sorted, is_training=True, preprocessor=preprocessor)
    split_idx = int(len(X_chrono) * 0.8)
    X_train_c, X_test_c = X_chrono[:split_idx], X_chrono[split_idx:]
    y_train_c, y_test_c = y_chrono[:split_idx], y_chrono[split_idx:]
    chrono_model = train_model(X_train_c, y_train_c)
    chrono_eval = evaluate_model(chrono_model, X_test_c, y_test_c)
    print(f"      Chronological Split Test MAE Benchmark: {chrono_eval['MAE']:.4f} minutes")

    # Train final model on training set
    model = train_model(X_train, y_train)

    # 5. Evaluate Model
    print("\n[5/7] Evaluating model performance on independent test set...")
    metrics = evaluate_model(model, X_test, y_test)

    print(f"      MAE:                     {metrics['MAE']:.4f} minutes")
    print(f"      MSE:                     {metrics['MSE']:.4f}")
    print(f"      RMSE:                    {metrics['RMSE']:.4f} minutes")
    print(f"      R² Score:                {metrics['R2']:.4f}")
    print(f"      Median Absolute Error:   {metrics['Median_AE']:.4f} minutes")
    print(f"      Predictions within ±3m:  {metrics['pct_within_3min']:.2f}%")
    print(f"      Predictions within ±5m:  {metrics['pct_within_5min']:.2f}%")

    # 6. Save Artifacts & Visualizations
    model_path = os.path.join(model_dir, "xgboost_wait_model.pkl")
    preprocessor_path = os.path.join(model_dir, "xgboost_preprocessor.pkl")
    save_model(model, preprocessor, model_path, preprocessor_path)
    print(f"\n[6/7] Saved model artifacts to:")
    print(f"      - {model_path}")
    print(f"      - {preprocessor_path}")

    # Generate Visual Diagnostic Plots
    plot_actual_vs_predicted(metrics['y_test'], metrics['y_pred'], plots_dir)
    plot_residuals(metrics['residuals'], plots_dir)

    importance_df = get_feature_importance(model, feature_names)
    plot_feature_importance(importance_df, plots_dir)
    print(f"      Diagnostic plots saved to: {plots_dir}")

    # 7. Verification of predict_wait_time()
    print("\n[7/7] Verifying sample prediction function output...")
    sample_patient = {
        "age": 45,
        "gender": "M",
        "city": "Coimbatore",
        "department": "Cardiology",
        "doctor_name": "Dr. Dinesh Kumar",
        "appointment_date": "2026-01-10",
        "appointment_day": "Wednesday",
        "appointment_time_slot": "10:00-10:30",
        "appointment_type": "New",
        "check_in_time": "09:55",
        "patients_ahead": 3,
        "is_walk_in": False,
        "holiday_season": False,
        "weather_condition": "Sunny",
        "doctor_experience_years": 12,
        "doctor_avg_consultation_time": 7.5,
        "peak_hour": True
    }

    prediction_result = predict_wait_time(
        sample_patient,
        model=model,
        preprocessor=preprocessor
    )

    print("\n      Sample Prediction Output Structure:")
    print(f"      {prediction_result}")

    # Concise Model Summary Report
    print("\n" + "=" * 60)
    print("              MODEL SUMMARY REPORT")
    print("=" * 60)
    print(f"Dataset Size:                {val_summary['total_records']} total rows")
    print(f"Valid Regression Samples:    {val_summary['valid_records']} rows")
    print(f"Training Samples:            {len(X_train)} (80%)")
    print(f"Testing Samples:             {len(X_test)} (20%)")
    print(f"Features Used:               {X.shape[1]} engineered features")
    print(f"Features Excluded (Leakage): {', '.join(EXCLUDED_TARGET_LEAKAGE)}")
    print(f"Features Excluded (IDs):     {', '.join(EXCLUDED_IDENTIFIERS)}")
    print("-" * 60)
    print(f"MAE:                         {metrics['MAE']:.4f} minutes")
    print(f"MSE:                         {metrics['MSE']:.4f}")
    print(f"RMSE:                        {metrics['RMSE']:.4f} minutes")
    print(f"R² Score:                    {metrics['R2']:.4f}")
    print(f"Median Absolute Error:       {metrics['Median_AE']:.4f} minutes")
    print(f"Accuracy within ±3 mins:     {metrics['pct_within_3min']:.2f}%")
    print(f"Accuracy within ±5 mins:     {metrics['pct_within_5min']:.2f}%")
    print("-" * 60)
    print("Top 5 Predictive Features:")
    for idx, row in importance_df.head(5).iterrows():
        print(f"  {idx+1}. {row['feature']:<30} {row['importance']*100:.2f}%")
    print("=" * 60 + "\n")


def plot_actual_vs_predicted(y_true, y_pred, plots_dir):
    plt.figure(figsize=(8, 6))
    plt.scatter(y_true, y_pred, alpha=0.7, color="#1f77b4", edgecolors="k", s=50)
    min_val = min(y_true.min(), y_pred.min()) - 1
    max_val = max(y_true.max(), y_pred.max()) + 1
    plt.plot([min_val, max_val], [min_val, max_val], 'r--', lw=2, label="Ideal Prediction (y = x)")
    plt.title("SmartLine AI XGBoost — Actual vs Predicted Waiting Time", fontsize=13, fontweight="bold")
    plt.xlabel("Actual Waiting Time (minutes)", fontsize=11)
    plt.ylabel("Predicted Waiting Time (minutes)", fontsize=11)
    plt.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "actual_vs_predicted.png"), dpi=300)
    plt.close()


def plot_residuals(residuals, plots_dir):
    plt.figure(figsize=(8, 6))
    sns.histplot(residuals, kde=True, color="#2ca02c", bins=20)
    plt.axvline(0, color="red", linestyle="--", linewidth=1.5, label="Zero Error")
    plt.title("SmartLine AI XGBoost — Residual Distribution", fontsize=13, fontweight="bold")
    plt.xlabel("Residual (Actual - Predicted Waiting Time in mins)", fontsize=11)
    plt.ylabel("Frequency", fontsize=11)
    plt.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "residuals_distribution.png"), dpi=300)
    plt.close()


def plot_feature_importance(importance_df, plots_dir, top_n=10):
    plt.figure(figsize=(10, 6))
    top_df = importance_df.head(top_n).sort_values(by="importance", ascending=True)
    plt.barh(top_df["feature"], top_df["importance"], color="#ff7f0e", edgecolor="k")
    plt.title(f"Top {top_n} Feature Importances (XGBoost Gain)", fontsize=13, fontweight="bold")
    plt.xlabel("Relative Importance", fontsize=11)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "feature_importance.png"), dpi=300)
    plt.close()


if __name__ == "__main__":
    run_training_pipeline()
