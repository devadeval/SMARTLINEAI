"""
SmartLine AI — No-Show Model Training Script
backend/ml/train_no_show.py

Executes dataset loading, leakage filtering, stratified 80/20 train-test split,
model comparison (Logistic Regression vs Random Forest vs XGBoost), metric evaluation,
visual plotting, serialization, and sample probability inference.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from sklearn.model_selection import train_test_split
from sklearn.metrics import roc_curve, auc

from no_show_model import (
    load_dataset,
    preprocess_data,
    train_model,
    evaluate_model,
    save_model,
    predict_no_show_probability,
    EXCLUDED_IDENTIFIERS,
    EXCLUDED_TARGET_LEAKAGE
)

sns.set_theme(style="whitegrid")


def run_no_show_pipeline():
    dataset_path = "OPD_Queue_Data_500.xlsx"
    model_dir = os.path.join("backend", "ml", "models")
    plots_dir = os.path.join("backend", "ml", "plots")
    os.makedirs(model_dir, exist_ok=True)
    os.makedirs(plots_dir, exist_ok=True)

    print("=" * 65)
    print("      SMARTLINE AI — NO-SHOW CLASSIFICATION PIPELINE")
    print("=" * 65)

    # 1. Load Dataset & Inspect Balance
    print(f"\n[1/6] Loading dataset from: {dataset_path}...")
    raw_df = load_dataset(dataset_path)
    
    total_records = len(raw_df)
    no_show_count = int(raw_df["no_show"].sum())
    attended_count = total_records - no_show_count
    no_show_pct = (no_show_count / total_records) * 100.0

    print(f"      Total Records:             {total_records}")
    print(f"      Attended Appointments (0): {attended_count} ({100.0 - no_show_pct:.1f}%)")
    print(f"      No-Show Appointments (1):  {no_show_count} ({no_show_pct:.1f}%) [CLASS IMBALANCED]")

    # 2. Preprocess Data & Exclude Leakage
    print("\n[2/6] Preprocessing data and preventing target leakage...")
    X, y, preprocessor, feature_names, df_engineered = preprocess_data(raw_df, is_training=True)

    print(f"      Features after One-Hot Encoding: {X.shape[1]}")
    print(f"      Excluded Identifier Columns:     {EXCLUDED_IDENTIFIERS}")
    print(f"      Excluded Leakage Columns:        {EXCLUDED_TARGET_LEAKAGE}")

    # 3. Stratified 80/20 Train/Test Split
    print("\n[3/6] Performing Stratified 80/20 Train/Test split...")
    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.20, random_state=42, stratify=y
    )

    print(f"      Training Samples: {len(X_train)} (No-Shows: {int(y_train.sum())})")
    print(f"      Testing Samples:  {len(X_test)} (No-Shows: {int(y_test.sum())})")

    # 4. Model Comparison (Logistic Regression vs Random Forest vs XGBoost)
    print("\n[4/6] Comparing Classifiers with Class Weight Balancing...")
    model_types = ["logistic_regression", "random_forest", "xgboost"]
    results = {}

    best_model_name = None
    best_model = None
    best_score = -1.0

    print("      " + "-" * 58)
    print(f"      {'Model Name':<22} | {'Precision':<10} | {'Recall':<8} | {'F1':<8} | {'ROC-AUC':<8}")
    print("      " + "-" * 58)

    for m_type in model_types:
        clf = train_model(X_train, y_train, model_type=m_type)
        eval_res = evaluate_model(clf, X_test, y_test, decision_threshold=0.5)

        results[m_type] = {
            "model": clf,
            "metrics": eval_res
        }

        p = eval_res["precision"]
        r = eval_res["recall"]
        f1 = eval_res["f1_score"]
        auc_val = eval_res["roc_auc"]

        print(f"      {m_type:<22} | {p:<10.4f} | {r:<8.4f} | {f1:<8.4f} | {auc_val:<8.4f}")

        # Selection criterion: ROC-AUC + Recall score
        selection_score = auc_val + (r * 0.5)
        if selection_score > best_score:
            best_score = selection_score
            best_model_name = m_type
            best_model = clf

    print("      " + "-" * 58)
    print(f"      Selected Best Classifier: {best_model_name}")

    best_metrics = results[best_model_name]["metrics"]

    # 5. Save Model & Diagnostic Visualizations
    model_path = os.path.join(model_dir, "no_show_model.pkl")
    preprocessor_path = os.path.join(model_dir, "no_show_preprocessor.pkl")
    save_model(best_model, preprocessor, model_path, preprocessor_path)

    print(f"\n[5/6] Saved best model artifacts to:")
    print(f"      - {model_path}")
    print(f"      - {preprocessor_path}")

    # Plot ROC Curves for all models
    plot_roc_curves(results, y_test, X_test, plots_dir)

    # Plot Confusion Matrix for best model
    plot_confusion_matrix(best_metrics["confusion_matrix"], best_model_name, plots_dir)
    print(f"      Diagnostic plots saved to: {plots_dir}")

    # 6. Verify Probability Predictions & Risk Levels
    print("\n[6/6] Verifying predict_no_show_probability() on sample patient payloads...")
    sample_patients = [
        {
            "name": "High Risk Patient (Walk-in, Rain, Holiday)",
            "data": {
                "age": 28,
                "gender": "F",
                "city": "Chennai",
                "department": "Cardiology",
                "doctor_name": "Dr. Dinesh Kumar",
                "appointment_date": "2026-01-15",
                "appointment_day": "Monday",
                "appointment_time_slot": "09:00-09:30",
                "appointment_type": "New",
                "check_in_time": "09:15",
                "is_walk_in": True,
                "holiday_season": True,
                "weather_condition": "Rain",
                "doctor_experience_years": 12,
                "peak_hour": True
            }
        },
        {
            "name": "Low Risk Patient (Follow-up, Sunny)",
            "data": {
                "age": 54,
                "gender": "M",
                "city": "Coimbatore",
                "department": "ENT",
                "doctor_name": "Dr. Karthikeyan R",
                "appointment_date": "2026-01-08",
                "appointment_day": "Thursday",
                "appointment_time_slot": "10:30-11:00",
                "appointment_type": "Follow-up",
                "check_in_time": "10:25",
                "is_walk_in": False,
                "holiday_season": False,
                "weather_condition": "Sunny",
                "doctor_experience_years": 15,
                "peak_hour": False
            }
        }
    ]

    for sample in sample_patients:
        res = predict_no_show_probability(sample["data"], model=best_model, preprocessor=preprocessor)
        print(f"      - {sample['name']}: Probability = {res['no_show_probability']} | Risk Level = {res['risk_level']}")

    # Final Model Report
    print("\n" + "=" * 65)
    print("             NO-SHOW MODEL SUMMARY REPORT")
    print("=" * 65)
    print(f"Dataset Size:                {total_records} total appointments")
    print(f"Class Distribution:          {attended_count} Attended / {no_show_count} No-Show ({no_show_pct:.1f}% positive)")
    print(f"Training Samples:            {len(X_train)} (Stratified 80%)")
    print(f"Testing Samples:             {len(X_test)} (Stratified 20%)")
    print(f"Selected Classifier:         {best_model_name}")
    print(f"Features Excluded (Leakage): {', '.join(EXCLUDED_TARGET_LEAKAGE)}")
    print(f"Features Excluded (IDs):     {', '.join(EXCLUDED_IDENTIFIERS)}")
    print("-" * 65)
    print(f"Precision (No-Show):         {best_metrics['precision']:.4f}")
    print(f"Recall (No-Show):            {best_metrics['recall']:.4f}")
    print(f"F1-Score (No-Show):          {best_metrics['f1_score']:.4f}")
    print(f"ROC-AUC Score:               {best_metrics['roc_auc']:.4f}")
    print("-" * 65)
    print("Confusion Matrix:")
    cm = best_metrics["confusion_matrix"]
    print(f"  [TN: {cm[0][0]:<3} FP: {cm[0][1]:<3}]  (True Negative: Attended correctly predicted)")
    print(f"  [FN: {cm[1][0]:<3} TP: {cm[1][1]:<3}]  (True Positive: No-Show correctly identified)")
    print("-" * 65)
    print("Validation Statement:")
    print("  * IMPORTANT: The dataset contains 34 no-show events out of 500 records.")
    print("  * This model provides operational risk scoring for queue adjustment.")
    print("  * Model requires further validation on larger real-world clinical datasets.")
    print("=" * 65 + "\n")


def plot_roc_curves(results_dict, y_test, X_test, plots_dir):
    plt.figure(figsize=(8, 6))
    colors = {"logistic_regression": "#1f77b4", "random_forest": "#2ca02c", "xgboost": "#ff7f0e"}

    for name, res in results_dict.items():
        clf = res["model"]
        probs = clf.predict_proba(X_test)[:, 1]
        fpr, tpr, _ = roc_curve(y_test, probs)
        roc_auc_val = auc(fpr, tpr)
        plt.plot(fpr, tpr, color=colors.get(name, "blue"), lw=2, label=f"{name} (AUC = {roc_auc_val:.3f})")

    plt.plot([0, 1], [0, 1], "k--", lw=1.5, label="Random Guessing (AUC = 0.50)")
    plt.title("SmartLine AI — No-Show Model ROC Curves Comparison", fontsize=13, fontweight="bold")
    plt.xlabel("False Positive Rate (1 - Specificity)", fontsize=11)
    plt.ylabel("True Positive Rate (Recall)", fontsize=11)
    plt.legend(loc="lower right")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "no_show_roc_curve.png"), dpi=300)
    plt.close()


def plot_confusion_matrix(cm, model_name, plots_dir):
    plt.figure(figsize=(6, 5))
    sns.heatmap(cm, annot=True, fmt="d", cmap="Blues", cbar=False,
                xticklabels=["Attended (0)", "No-Show (1)"],
                yticklabels=["Attended (0)", "No-Show (1)"])
    plt.title(f"No-Show Confusion Matrix ({model_name})", fontsize=12, fontweight="bold")
    plt.xlabel("Predicted Class", fontsize=10)
    plt.ylabel("Actual Class", fontsize=10)
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "no_show_confusion_matrix.png"), dpi=300)
    plt.close()


if __name__ == "__main__":
    run_no_show_pipeline()
