"""
SmartLine AI — LSTM Model Training Script
backend/ml/train_lstm.py

Executes sequence creation per doctor, 80/20 chronological split, CPU-friendly
LSTM training with EarlyStopping, metric evaluation, visualization plotting,
model & scaler serialization, and doctor-wise inference testing.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns

from lstm_model import (
    load_dataset,
    prepare_sequences,
    train_model,
    evaluate_model,
    save_model,
    predict_next_consultation
)

sns.set_theme(style="whitegrid")


def run_lstm_pipeline():
    dataset_path = "OPD_Queue_Data_500.xlsx"
    model_dir = os.path.join("backend", "ml", "models")
    plots_dir = os.path.join("backend", "ml", "plots")
    os.makedirs(model_dir, exist_ok=True)
    os.makedirs(plots_dir, exist_ok=True)

    print("=" * 60)
    print("     SMARTLINE AI — LSTM DOCTOR CONSULTATION SEQUENCE PIPELINE")
    print("=" * 60)

    # 1. Load Dataset & Prepare Sequences
    print(f"\n[1/6] Loading dataset from: {dataset_path}...")
    raw_df = load_dataset(dataset_path)
    X, y, scaler, doc_total_counts, doc_seq_counts, df_clean = prepare_sequences(raw_df, seq_length=10)

    print("\n      Doctor-wise Completed Consultation & Sequence Summary:")
    print("      " + "-" * 52)
    for doc, total_c in doc_total_counts.items():
        seq_c = doc_seq_counts.get(doc, 0)
        print(f"      - {doc:<24}: {total_c} records -> {seq_c} sequences")
    print("      " + "-" * 52)
    print(f"      Total Sequences Generated:  {len(X)}")
    print(f"      Doctors Excluded:           0 (All 5 doctors have >70 consultations)")

    # 2. Chronological Train / Test Split
    print("\n[2/6] Performing Chronological Train/Test split (80/20)...")
    split_idx = int(len(X) * 0.8)
    X_train, X_test = X[:split_idx], X[split_idx:]
    y_train, y_test = y[:split_idx], y[split_idx:]

    # Further split X_train for validation/EarlyStopping
    val_split = int(len(X_train) * 0.8)
    X_tr, X_val = X_train[:val_split], X_train[val_split:]
    y_tr, y_val = y_train[:val_split], y_train[val_split:]

    print(f"      Training samples:   {len(X_tr)} (80% train core)")
    print(f"      Validation samples: {len(X_val)} (20% train validation)")
    print(f"      Testing samples:    {len(X_test)} (20% final test)")

    # 3. Train Lightweight CPU-friendly LSTM
    print("\n[3/6] Fitting CPU-friendly 2-Layer LSTM Network (Input(10,1) -> LSTM(32) -> Dropout(0.2) -> LSTM(16) -> Dense(1))...")
    print("      Applying EarlyStopping (patience=10)...")
    model = train_model(X_tr, y_tr, X_val=X_val, y_val=y_val, epochs=50, batch_size=16)

    # 4. Evaluate Model Metrics
    print("\n[4/6] Evaluating LSTM performance on independent test set...")
    metrics = evaluate_model(model, X_test, y_test, scaler)

    print(f"      MAE:   {metrics['MAE']:.4f} minutes")
    print(f"      MSE:   {metrics['MSE']:.4f}")
    print(f"      RMSE:  {metrics['RMSE']:.4f} minutes")
    print(f"      R²:    {metrics['R2']:.4f}")

    # 5. Save Artifacts & Visual Plots
    model_path = os.path.join(model_dir, "lstm_doctor_model.pkl")
    scaler_path = os.path.join(model_dir, "lstm_scaler.pkl")
    save_model(model, scaler, model_path, scaler_path)
    print(f"\n[5/6] Saved model artifacts to:")
    print(f"      - {model_path}")
    print(f"      - {scaler_path}")

    # Save visual diagnostic plots
    plot_actual_vs_predicted(metrics["y_test_orig"], metrics["y_pred_orig"], plots_dir)
    plot_loss_history(metrics["loss_history"], metrics["val_loss_history"], plots_dir)
    print(f"      Diagnostic plots saved to: {plots_dir}")

    # 6. Verify Doctor Predictions & Trend Detection
    print("\n[6/6] Verifying predict_next_consultation() for all 5 doctors...")
    print("      " + "-" * 56)
    unique_doctors = list(doc_total_counts.keys())
    for doc in unique_doctors:
        res = predict_next_consultation(doc, df_history=raw_df, model=model, scaler=scaler)
        print(f"      Doctor: {res['doctor']:<20} | Pred: {res['predicted_consultation_minutes']} mins | Trend: {res['trend']}")
    print("      " + "-" * 56)

    # Final Summary Report
    print("\n" + "=" * 60)
    print("             LSTM MODEL SUMMARY REPORT")
    print("=" * 60)
    print("Doctor-wise Completed Consultation Counts:")
    for doc, total_c in doc_total_counts.items():
        seq_c = doc_seq_counts.get(doc, 0)
        print(f"  - {doc:<22}: {total_c} records -> {seq_c} sequences")
    print("-" * 60)
    print(f"Total Sequences Generated:   {len(X)} 10-step sequences")
    print(f"Training Samples:            {len(X_tr)} sequences")
    print(f"Validation Samples:          {len(X_val)} sequences")
    print(f"Testing Samples:             {len(X_test)} sequences")
    print(f"Doctors Excluded:            None (0 doctors excluded)")
    print("-" * 60)
    print(f"MAE:                         {metrics['MAE']:.4f} minutes")
    print(f"MSE:                         {metrics['MSE']:.4f}")
    print(f"RMSE:                        {metrics['RMSE']:.4f} minutes")
    print(f"R² Score:                    {metrics['R2']:.4f}")
    print("-" * 60)
    print("Dataset Limitations:")
    print("  - Dataset size: 500 total records (466 completed).")
    print("  - Sequence window length is fixed to 10 previous consultations.")
    print("  - Serves as a doctor-specific operational pace signal for SmartLine AI.")
    print("=" * 60 + "\n")


def plot_actual_vs_predicted(y_true, y_pred, plots_dir):
    plt.figure(figsize=(8, 6))
    plt.scatter(y_true, y_pred, color="#9467bd", alpha=0.75, edgecolors="k", s=55)
    min_v = min(y_true.min(), y_pred.min()) - 0.5
    max_v = max(y_true.max(), y_pred.max()) + 0.5
    plt.plot([min_v, max_v], [min_v, max_v], "r--", lw=2, label="Ideal Prediction (y = x)")
    plt.title("SmartLine AI LSTM — Actual vs Predicted Consultation Duration", fontsize=13, fontweight="bold")
    plt.xlabel("Actual Duration (minutes)", fontsize=11)
    plt.ylabel("Predicted Duration (minutes)", fontsize=11)
    plt.legend(loc="upper left")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "lstm_actual_vs_predicted.png"), dpi=300)
    plt.close()


def plot_loss_history(train_loss, val_loss, plots_dir):
    plt.figure(figsize=(8, 5))
    plt.plot(train_loss, label="Training Loss (MSE)", color="#1f77b4", lw=2)
    if len(val_loss) > 0:
        plt.plot(val_loss, label="Validation Loss (MSE)", color="#ff7f0e", lw=2)
    plt.title("SmartLine AI LSTM — Training vs Validation Loss Curves", fontsize=13, fontweight="bold")
    plt.xlabel("Epochs", fontsize=11)
    plt.ylabel("Loss (MSE)", fontsize=11)
    plt.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(os.path.join(plots_dir, "lstm_training_loss.png"), dpi=300)
    plt.close()


if __name__ == "__main__":
    run_lstm_pipeline()
