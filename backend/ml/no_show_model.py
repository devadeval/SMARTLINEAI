"""
SmartLine AI — No-Show Prediction Model
backend/ml/no_show_model.py

Binary classification model pipeline for predicting patient OPD appointment no-show probability.
Supports Logistic Regression, Random Forest Classifier, and XGBoost Classifier.
"""

import os
import joblib
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.impute import SimpleImputer
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from xgboost import XGBClassifier
from sklearn.metrics import (
    precision_score,
    recall_score,
    f1_score,
    roc_auc_score,
    confusion_matrix,
    classification_report
)

# Feature definitions
EXCLUDED_IDENTIFIERS = ["record_id", "patient_name", "token_number"]

EXCLUDED_TARGET_LEAKAGE = [
    "status",
    "consultation_start_time",
    "consultation_end_time",
    "consultation_duration_minutes",
    "waiting_time_minutes"
]

TARGET_COL = "no_show"

NUMERICAL_FEATURES = [
    "age",
    "doctor_experience_years",
    "check_in_hour",
    "check_in_minute",
    "appointment_month",
    "appointment_day_of_week"
]

CATEGORICAL_FEATURES = [
    "gender",
    "city",
    "department",
    "doctor_name",
    "appointment_day",
    "appointment_time_slot",
    "appointment_type",
    "weather_condition"
]

BOOLEAN_FEATURES = [
    "is_walk_in",
    "holiday_season",
    "peak_hour"
]

# Configurable risk thresholds
DEFAULT_RISK_THRESHOLDS = {
    "low_max": 0.30,        # 0 - 30% -> Low
    "medium_max": 0.50,     # 30 - 50% -> Medium
    "high_max": 0.70        # 50 - 70% -> High, > 70% -> Very High
}


def extract_derived_features(df: pd.DataFrame) -> pd.DataFrame:
    """
    Derives temporal features from check_in_time and appointment_date.
    Converts boolean columns to integers for scikit-learn compatibility.
    """
    df = df.copy()

    if "check_in_time" in df.columns:
        check_in_dt = pd.to_datetime(df["check_in_time"].astype(str), format="%H:%M", errors="coerce")
        df["check_in_hour"] = check_in_dt.dt.hour.fillna(9).astype(int)
        df["check_in_minute"] = check_in_dt.dt.minute.fillna(0).astype(int)
    else:
        df["check_in_hour"] = 9
        df["check_in_minute"] = 0

    if "appointment_date" in df.columns:
        app_dt = pd.to_datetime(df["appointment_date"], errors="coerce")
        df["appointment_month"] = app_dt.dt.month.fillna(1).astype(int)
        df["appointment_day_of_week"] = app_dt.dt.dayofweek.fillna(0).astype(int)
    else:
        df["appointment_month"] = 1
        df["appointment_day_of_week"] = 0

    for col in BOOLEAN_FEATURES:
        if col in df.columns:
            df[col] = df[col].astype(int)
        else:
            df[col] = 0

    return df


def load_dataset(filepath: str) -> pd.DataFrame:
    """
    Loads Excel dataset.
    """
    if not os.path.exists(filepath):
        raise FileNotFoundError(f"Dataset file not found at: {filepath}")
    return pd.read_excel(filepath)


def build_preprocessor():
    """
    Creates scikit-learn ColumnTransformer for numerical, categorical, and boolean features.
    """
    preprocessor = ColumnTransformer(
        transformers=[
            ("num", SimpleImputer(strategy="median"), NUMERICAL_FEATURES),
            ("cat", OneHotEncoder(handle_unknown="ignore", sparse_output=False), CATEGORICAL_FEATURES),
            ("bool", SimpleImputer(strategy="most_frequent"), BOOLEAN_FEATURES)
        ],
        remainder="drop"
    )
    return preprocessor


def preprocess_data(df: pd.DataFrame, is_training: bool = True, preprocessor=None):
    """
    Preprocesses dataset and extracts features and binary target y (1 for No Show, 0 for Attended).
    """
    df_engineered = extract_derived_features(df)

    if TARGET_COL in df_engineered.columns:
        y = df_engineered[TARGET_COL].astype(int).values
    else:
        y = None

    feature_cols = NUMERICAL_FEATURES + CATEGORICAL_FEATURES + BOOLEAN_FEATURES

    for col in feature_cols:
        if col not in df_engineered.columns:
            if col in NUMERICAL_FEATURES:
                df_engineered[col] = 0
            elif col in CATEGORICAL_FEATURES:
                df_engineered[col] = "Unknown"
            elif col in BOOLEAN_FEATURES:
                df_engineered[col] = 0

    X_raw = df_engineered[feature_cols]

    if is_training or preprocessor is None:
        preprocessor = build_preprocessor()
        X_processed = preprocessor.fit_transform(X_raw)
    else:
        X_processed = preprocessor.transform(X_raw)

    cat_ohe_names = list(preprocessor.named_transformers_["cat"].get_feature_names_out(CATEGORICAL_FEATURES))
    feature_names = NUMERICAL_FEATURES + cat_ohe_names + BOOLEAN_FEATURES

    return X_processed, y, preprocessor, feature_names, df_engineered


def train_model(X_train, y_train, model_type: str = "logistic_regression", params: dict = None):
    """
    Trains specified classification model with class imbalance handling.
    """
    num_neg = np.sum(y_train == 0)
    num_pos = np.sum(y_train == 1)
    pos_weight = float(num_neg / max(1, num_pos))

    if model_type == "logistic_regression":
        default_params = {
            "class_weight": "balanced",
            "max_iter": 1000,
            "random_state": 42
        }
        if params:
            default_params.update(params)
        model = LogisticRegression(**default_params)

    elif model_type == "random_forest":
        default_params = {
            "class_weight": "balanced",
            "n_estimators": 100,
            "max_depth": 5,
            "random_state": 42
        }
        if params:
            default_params.update(params)
        model = RandomForestClassifier(**default_params)

    elif model_type == "xgboost":
        default_params = {
            "scale_pos_weight": pos_weight,
            "n_estimators": 100,
            "max_depth": 3,
            "learning_rate": 0.05,
            "random_state": 42,
            "eval_metric": "logloss"
        }
        if params:
            default_params.update(params)
        model = XGBClassifier(**default_params)

    else:
        raise ValueError(f"Unsupported model_type: {model_type}")

    model.fit(X_train, y_train)
    return model


def evaluate_model(model, X_test, y_test, decision_threshold: float = 0.5):
    """
    Evaluates classifier on test set and returns complete metrics dictionary.
    """
    y_probs = model.predict_proba(X_test)[:, 1]
    y_preds = (y_probs >= decision_threshold).astype(int)

    precision = precision_score(y_test, y_preds, zero_division=0)
    recall = recall_score(y_test, y_preds, zero_division=0)
    f1 = f1_score(y_test, y_preds, zero_division=0)
    
    try:
        roc_auc = roc_auc_score(y_test, y_probs)
    except ValueError:
        roc_auc = 0.5

    cm = confusion_matrix(y_test, y_preds)

    metrics = {
        "precision": float(precision),
        "recall": float(recall),
        "f1_score": float(f1),
        "roc_auc": float(roc_auc),
        "confusion_matrix": cm,
        "y_true": y_test,
        "y_probs": y_probs,
        "y_preds": y_preds
    }
    return metrics


def save_model(model, preprocessor, model_path: str, preprocessor_path: str):
    """
    Serializes trained model and preprocessor.
    """
    os.makedirs(os.path.dirname(model_path), exist_ok=True)
    os.makedirs(os.path.dirname(preprocessor_path), exist_ok=True)

    joblib.dump(model, model_path)
    joblib.dump(preprocessor, preprocessor_path)


def load_model(model_path: str, preprocessor_path: str):
    """
    Loads serialized model and preprocessor with fallback path searching.
    """
    if not os.path.exists(model_path):
        alt_m = os.path.join(os.path.dirname(__file__), "models", os.path.basename(model_path))
        if os.path.exists(alt_m):
            model_path = alt_m
        else:
            raise FileNotFoundError(f"Model file not found: {model_path}")
    if not os.path.exists(preprocessor_path):
        alt_p = os.path.join(os.path.dirname(__file__), "models", os.path.basename(preprocessor_path))
        if os.path.exists(alt_p):
            preprocessor_path = alt_p
        else:
            raise FileNotFoundError(f"Preprocessor file not found: {preprocessor_path}")

    model = joblib.load(model_path)
    preprocessor = joblib.load(preprocessor_path)
    return model, preprocessor


def get_risk_level(prob: float, thresholds: dict = None) -> str:
    """
    Assigns risk level tier based on no-show probability.
    """
    if thresholds is None:
        thresholds = DEFAULT_RISK_THRESHOLDS

    if prob <= thresholds["low_max"]:
        return "Low"
    elif prob <= thresholds["medium_max"]:
        return "Medium"
    elif prob <= thresholds["high_max"]:
        return "High"
    else:
        return "Very High"


def predict_no_show_probability(
    input_data,
    model=None,
    preprocessor=None,
    model_path: str = None,
    preprocessor_path: str = None,
    thresholds: dict = None
) -> dict:
    """
    Predicts patient appointment no-show probability and risk category.
    Accepts single sample dictionary or DataFrame.
    """
    if model is None or preprocessor is None:
        if model_path is None:
            model_path = os.path.join("backend", "ml", "models", "no_show_model.pkl")
        if preprocessor_path is None:
            preprocessor_path = os.path.join("backend", "ml", "models", "no_show_preprocessor.pkl")
        model, preprocessor = load_model(model_path, preprocessor_path)

    if isinstance(input_data, dict):
        df_input = pd.DataFrame([input_data])
    elif isinstance(input_data, pd.DataFrame):
        df_input = input_data.copy()
    else:
        raise ValueError("input_data must be a dictionary or pandas DataFrame.")

    X_proc, _, _, _, _ = preprocess_data(df_input, is_training=False, preprocessor=preprocessor)

    prob = float(model.predict_proba(X_proc)[0, 1])
    prob_rounded = round(prob, 2)

    risk_level = get_risk_level(prob, thresholds)

    return {
        "model": "no_show_classifier",
        "no_show_probability": prob_rounded,
        "risk_level": risk_level,
        "prediction_available": True
    }
