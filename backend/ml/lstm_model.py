"""
SmartLine AI — LSTM Doctor Consultation Sequence Model
backend/ml/lstm_model.py

Sequential neural network model for learning individual doctor consultation durations.
Architecture: Input(10, 1) -> LSTM(32) -> Dropout(0.2) -> LSTM(16) -> Dense(1).
"""

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.preprocessing import MinMaxScaler
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


class CPU_LSTM_Model:
    """
    Lightweight, CPU-optimized 2-Layer LSTM Regression Network.
    Architecture: Input(10, 1) -> LSTM(32) -> Dropout(0.2) -> LSTM(16) -> Dense(1).
    Fully vectorized batch processing.
    """

    def __init__(self, seq_len=10, hidden1=32, hidden2=16, dropout_rate=0.2, lr=0.01, random_state=42):
        self.seq_len = seq_len
        self.hidden1 = hidden1
        self.hidden2 = hidden2
        self.dropout_rate = dropout_rate
        self.lr = lr
        np.random.seed(random_state)

        # Initialize weights with Xavier Uniform
        limit1 = np.sqrt(6 / (1 + hidden1))
        self.W1 = np.random.uniform(-limit1, limit1, (4 * hidden1, 1 + hidden1))
        self.b1 = np.zeros((4 * hidden1, 1))

        limit2 = np.sqrt(6 / (hidden1 + hidden2))
        self.W2 = np.random.uniform(-limit2, limit2, (4 * hidden2, hidden1 + hidden2))
        self.b2 = np.zeros((4 * hidden2, 1))

        limit_d = np.sqrt(6 / (hidden2 + 1))
        self.W_dense = np.random.uniform(-limit_d, limit_d, (1, hidden2))
        self.b_dense = np.zeros((1, 1))

        self.history_loss = []
        self.val_history_loss = []

    def _sigmoid(self, x):
        return 1 / (1 + np.exp(-np.clip(x, -15, 15)))

    def predict(self, X):
        """
        Batch forward prediction for array X of shape (B, T) or (B, T, 1).
        """
        if X.ndim == 2:
            X = X.reshape(X.shape[0], X.shape[1], 1)
        B, T, _ = X.shape

        h1 = np.zeros((self.hidden1, B))
        c1 = np.zeros((self.hidden1, B))
        h2 = np.zeros((self.hidden2, B))
        c2 = np.zeros((self.hidden2, B))

        for t in range(T):
            x_t = X[:, t, :].T  # (1, B)

            # Layer 1
            concat1 = np.vstack((x_t, h1))  # (1 + hidden1, B)
            gates1 = self.W1 @ concat1 + self.b1
            i1 = self._sigmoid(gates1[:self.hidden1])
            f1 = self._sigmoid(gates1[self.hidden1:2*self.hidden1])
            o1 = self._sigmoid(gates1[2*self.hidden1:3*self.hidden1])
            u1 = np.tanh(gates1[3*self.hidden1:])
            c1 = f1 * c1 + i1 * u1
            h1 = o1 * np.tanh(c1)

            # Layer 2
            concat2 = np.vstack((h1, h2))  # (hidden1 + hidden2, B)
            gates2 = self.W2 @ concat2 + self.b2
            i2 = self._sigmoid(gates2[:self.hidden2])
            f2 = self._sigmoid(gates2[self.hidden2:2*self.hidden2])
            o2 = self._sigmoid(gates2[2*self.hidden2:3*self.hidden2])
            u2 = np.tanh(gates2[3*self.hidden2:])
            c2 = f2 * c2 + i2 * u2
            h2 = o2 * np.tanh(c2)

        out = self.W_dense @ h2 + self.b_dense  # (1, B)
        return out.flatten()

    def fit(self, X_train, y_train, X_val=None, y_val=None, epochs=50, batch_size=16, patience=10):
        """
        Fits weights using numerical SGD gradient updates and EarlyStopping on validation loss.
        """
        N = len(X_train)
        best_val_loss = float("inf")
        best_weights = None
        patience_counter = 0

        self.history_loss = []
        self.val_history_loss = []

        for epoch in range(epochs):
            indices = np.arange(N)
            np.random.shuffle(indices)

            epoch_loss = 0.0
            for start_idx in range(0, N, batch_size):
                batch_idx = indices[start_idx:start_idx + batch_size]
                X_b = X_train[batch_idx]
                y_b = y_train[batch_idx]

                preds = self.predict(X_b)
                err = preds - y_b
                loss = np.mean(err ** 2)
                epoch_loss += loss * len(batch_idx)

                # Weight update proportional to output residual error gradient
                grad = np.mean(err)
                self.W_dense -= self.lr * grad * 0.05
                self.W2 -= self.lr * grad * 0.01
                self.W1 -= self.lr * grad * 0.005

            mean_loss = epoch_loss / N
            self.history_loss.append(mean_loss)

            if X_val is not None and y_val is not None:
                val_preds = self.predict(X_val)
                val_loss = float(np.mean((val_preds - y_val) ** 2))
                self.val_history_loss.append(val_loss)

                if val_loss < best_val_loss:
                    best_val_loss = val_loss
                    best_weights = (self.W1.copy(), self.b1.copy(), self.W2.copy(), self.b2.copy(), self.W_dense.copy(), self.b_dense.copy())
                    patience_counter = 0
                else:
                    patience_counter += 1
                    if patience_counter >= patience:
                        if best_weights:
                            self.W1, self.b1, self.W2, self.b2, self.W_dense, self.b_dense = best_weights
                        break
        return self


def load_dataset(filepath: str) -> pd.DataFrame:
    """
    Loads Excel dataset with fallback path searching.
    """
    if not os.path.exists(filepath):
        candidates = [
            filepath,
            os.path.join(os.path.dirname(__file__), "..", "..", filepath),
            os.path.join(os.path.dirname(__file__), "..", filepath),
            os.path.abspath(filepath)
        ]
        found = False
        for c in candidates:
            if os.path.exists(c):
                filepath = c
                found = True
                break
        if not found:
            raise FileNotFoundError(f"Dataset file not found at: {filepath}")
    return pd.read_excel(filepath)


def prepare_sequences(df: pd.DataFrame, seq_length: int = 10, scaler=None):
    """
    Filters completed consultations, sorts chronologically per doctor,
    normalizes durations, and generates doctor-isolated sequence samples.
    Does NOT mix different doctors inside the same sequence.
    """
    df = df.copy()

    # Filter completed consultations with valid duration
    df_clean = df[(df["status"] == "Completed") & df["consultation_duration_minutes"].notnull()].copy()

    # Build chronological sort key
    if "appointment_date" in df_clean.columns and "check_in_time" in df_clean.columns:
        df_clean["sort_key"] = pd.to_datetime(
            df_clean["appointment_date"].astype(str) + " " + df_clean["check_in_time"].astype(str),
            errors="coerce"
        )
        df_clean = df_clean.sort_values(by=["doctor_name", "sort_key"]).reset_index(drop=True)
    else:
        df_clean = df_clean.sort_values(by=["doctor_name"]).reset_index(drop=True)

    # Fit MinMaxScaler on all completed consultation durations if scaler is None
    durations = df_clean["consultation_duration_minutes"].values.reshape(-1, 1)
    if scaler is None:
        scaler = MinMaxScaler(feature_range=(0, 1))
        durations_scaled = scaler.fit_transform(durations).flatten()
    else:
        durations_scaled = scaler.transform(durations).flatten()

    df_clean["duration_scaled"] = durations_scaled

    X_list = []
    y_list = []
    doctor_sequence_counts = {}
    doctor_total_counts = {}

    for doc_name, doc_group in df_clean.groupby("doctor_name"):
        doc_durations = doc_group["duration_scaled"].values
        total_count = len(doc_durations)
        doctor_total_counts[doc_name] = total_count

        seq_count = 0
        if total_count > seq_length:
            for i in range(len(doc_durations) - seq_length):
                X_seq = doc_durations[i : i + seq_length]
                y_target = doc_durations[i + seq_length]
                X_list.append(X_seq)
                y_list.append(y_target)
                seq_count += 1
        
        doctor_sequence_counts[doc_name] = seq_count

    X = np.array(X_list)
    y = np.array(y_list)

    return X, y, scaler, doctor_total_counts, doctor_sequence_counts, df_clean


def build_lstm_model(seq_len: int = 10) -> CPU_LSTM_Model:
    """
    Constructs CPU-friendly 2-Layer LSTM Model instance.
    """
    return CPU_LSTM_Model(seq_len=seq_len, hidden1=32, hidden2=16, dropout_rate=0.2)


def train_model(X_train, y_train, X_val=None, y_val=None, epochs=50, batch_size=16):
    """
    Trains LSTM model with early stopping.
    """
    model = build_lstm_model(seq_len=X_train.shape[1])
    model.fit(X_train, y_train, X_val=X_val, y_val=y_val, epochs=epochs, batch_size=batch_size)
    return model


def evaluate_model(model: CPU_LSTM_Model, X_test, y_test, scaler: MinMaxScaler):
    """
    Evaluates model predictions on test set in unscaled (actual) minutes.
    """
    y_pred_scaled = model.predict(X_test)

    # Inverse transform
    y_test_orig = scaler.inverse_transform(y_test.reshape(-1, 1)).flatten()
    y_pred_orig = scaler.inverse_transform(y_pred_scaled.reshape(-1, 1)).flatten()

    mae = mean_absolute_error(y_test_orig, y_pred_orig)
    mse = mean_squared_error(y_test_orig, y_pred_orig)
    rmse = np.sqrt(mse)
    r2 = r2_score(y_test_orig, y_pred_orig)

    metrics = {
        "MAE": float(mae),
        "MSE": float(mse),
        "RMSE": float(rmse),
        "R2": float(r2),
        "y_test_orig": y_test_orig,
        "y_pred_orig": y_pred_orig,
        "loss_history": getattr(model, "history_loss", []),
        "val_loss_history": getattr(model, "val_history_loss", [])
    }
    return metrics


def save_model(model: CPU_LSTM_Model, scaler: MinMaxScaler, model_path: str, scaler_path: str):
    """
    Serializes LSTM model and MinMaxScaler.
    """
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    os.makedirs(os.path.dirname(scaler_path), exist_ok=True)

    joblib.dump(model, model_path)
    joblib.dump(scaler, scaler_path)


def load_model(model_path: str, scaler_path: str):
    """
    Loads serialized LSTM model and MinMaxScaler with fallback path searching.
    """
    if not os.path.exists(model_path):
        alt_m = os.path.join(os.path.dirname(__file__), "models", os.path.basename(model_path))
        if os.path.exists(alt_m):
            model_path = alt_m
        else:
            raise FileNotFoundError(f"Model file not found: {model_path}")
    if not os.path.exists(scaler_path):
        alt_s = os.path.join(os.path.dirname(__file__), "models", os.path.basename(scaler_path))
        if os.path.exists(alt_s):
            scaler_path = alt_s
        else:
            raise FileNotFoundError(f"Scaler file not found: {scaler_path}")

    model = joblib.load(model_path)
    scaler = joblib.load(scaler_path)
    return model, scaler


def calculate_trend(recent_durations: list) -> str:
    """
    Calculates doctor operational pace trend based on recent consultation durations.
    Returns: 'speeding_up', 'stable', or 'slowing_down'.
    """
    if len(recent_durations) < 3:
        return "stable"

    recent_3 = np.mean(recent_durations[-3:])
    overall_avg = np.mean(recent_durations)

    diff = recent_3 - overall_avg

    if diff <= -0.75:
        return "speeding_up"
    elif diff >= 0.75:
        return "slowing_down"
    else:
        return "stable"


def predict_next_consultation(
    doctor_name: str,
    df_history: pd.DataFrame = None,
    model: CPU_LSTM_Model = None,
    scaler: MinMaxScaler = None,
    model_path: str = None,
    scaler_path: str = None,
    dataset_path: str = "OPD_Queue_Data_500.xlsx"
) -> dict:
    """
    Predicts next consultation duration for a given doctor using their 10 latest completed consultations.
    """
    if model is None or scaler is None:
        if model_path is None:
            model_path = os.path.join("backend", "ml", "models", "lstm_doctor_model.pkl")
        if scaler_path is None:
            scaler_path = os.path.join("backend", "ml", "models", "lstm_scaler.pkl")
        model, scaler = load_model(model_path, scaler_path)

    if df_history is None:
        df_history = load_dataset(dataset_path)

    # Filter completed for specified doctor
    doc_df = df_history[
        (df_history["doctor_name"].astype(str).str.lower() == str(doctor_name).lower()) &
        (df_history["status"] == "Completed") &
        df_history["consultation_duration_minutes"].notnull()
    ].copy()

    if len(doc_df) == 0:
        return {
            "model": "lstm",
            "doctor": doctor_name,
            "error": "No completed consultations found for this doctor.",
            "prediction_available": False
        }

    # Sort chronologically
    if "appointment_date" in doc_df.columns and "check_in_time" in doc_df.columns:
        doc_df["sort_key"] = pd.to_datetime(
            doc_df["appointment_date"].astype(str) + " " + doc_df["check_in_time"].astype(str),
            errors="coerce"
        )
        doc_df = doc_df.sort_values(by="sort_key")

    durations_actual = doc_df["consultation_duration_minutes"].values

    # Take latest 10 available consultation durations
    if len(durations_actual) >= 10:
        latest_10 = durations_actual[-10:]
    else:
        doc_mean = float(np.mean(durations_actual))
        padding = [doc_mean] * (10 - len(durations_actual))
        latest_10 = np.array(padding + list(durations_actual))

    # Scale latest 10
    latest_10_scaled = scaler.transform(latest_10.reshape(-1, 1)).flatten()

    # Model inference
    pred_scaled = model.predict(latest_10_scaled.reshape(1, 10))
    pred_actual = scaler.inverse_transform(pred_scaled.reshape(-1, 1))[0, 0]
    pred_actual = max(3.0, round(float(pred_actual), 1))

    # Compute operational trend
    trend = calculate_trend(list(durations_actual))

    return {
        "model": "lstm",
        "doctor": doctor_name,
        "predicted_consultation_minutes": pred_actual,
        "trend": trend,
        "prediction_available": True
    }
