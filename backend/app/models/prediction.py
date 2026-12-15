"""
PredictionLog Model — backend/app/models/prediction.py
"""

from datetime import datetime
from app.extensions import db


class PredictionLog(db.Model):
    __tablename__ = "prediction_logs"

    id = db.Column(db.Integer, primary_key=True)
    appointment_id = db.Column(db.Integer, db.ForeignKey("appointments.id"), nullable=False, index=True)
    xgboost_prediction = db.Column(db.Float, nullable=False)
    prophet_prediction = db.Column(db.Float, nullable=False)
    lstm_prediction = db.Column(db.Float, nullable=False)
    context_adjustment = db.Column(db.Float, nullable=False)
    final_prediction = db.Column(db.Float, nullable=False)
    lower_bound = db.Column(db.Float, nullable=False)
    upper_bound = db.Column(db.Float, nullable=False)
    confidence_score = db.Column(db.Float, nullable=False)
    scenario = db.Column(db.String(50), nullable=False, default="NORMAL_STABLE")
    xgboost_weight = db.Column(db.Float, nullable=False, default=0.45)
    prophet_weight = db.Column(db.Float, nullable=False, default=0.20)
    lstm_weight = db.Column(db.Float, nullable=False, default=0.25)
    context_weight = db.Column(db.Float, nullable=False, default=0.10)
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)

    def to_dict(self):
        return {
            "id": self.id,
            "appointment_id": self.appointment_id,
            "xgboost_prediction": self.xgboost_prediction,
            "prophet_prediction": self.prophet_prediction,
            "lstm_prediction": self.lstm_prediction,
            "context_adjustment": self.context_adjustment,
            "final_prediction": self.final_prediction,
            "lower_bound": self.lower_bound,
            "upper_bound": self.upper_bound,
            "confidence_score": self.confidence_score,
            "scenario": self.scenario,
            "weights": {
                "xgboost": self.xgboost_weight,
                "prophet": self.prophet_weight,
                "lstm": self.lstm_weight,
                "context": self.context_weight
            },
            "created_at": self.created_at.isoformat() if self.created_at else None
        }
