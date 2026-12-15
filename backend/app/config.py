"""
SmartLine AI — Backend Configuration
backend/app/config.py
"""

import os
from datetime import timedelta
from dotenv import load_dotenv

# Load environment variables from backend/.env
dotenv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), ".env")
load_dotenv(dotenv_path)


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "smartline-ai-default-secret-key-2026")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "smartline-ai-default-jwt-secret-2026")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv("JWT_ACCESS_TOKEN_EXPIRES", 86400)))
    CANCELLATION_CUTOFF_MINUTES = int(os.getenv("CANCELLATION_CUTOFF_MINUTES", "30"))

    # PostgreSQL Database URL
    db_user = os.getenv("DB_USER", "postgres")
    db_password = os.getenv("DB_PASSWORD", "postgres")
    db_host = os.getenv("DB_HOST", "localhost")
    db_port = os.getenv("DB_PORT", "5432")
    db_name = os.getenv("DB_NAME", "smartline_ai_db")

    default_uri = f"postgresql://{db_user}:{db_password}@{db_host}:{db_port}/{db_name}"
    SQLALCHEMY_DATABASE_URI = os.getenv("SQLALCHEMY_DATABASE_URI", default_uri)
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # CORS Origins
    CORS_ORIGINS = [origin.strip() for origin in os.getenv("CORS_ORIGINS", "http://localhost:3000,http://localhost:5173").split(",")]


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = "sqlite:///:memory:"
    JWT_SECRET_KEY = "test-jwt-secret-key-32-characters-long-min"
