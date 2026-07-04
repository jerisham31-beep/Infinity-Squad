"""Application configuration."""
import os
from datetime import timedelta

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "placement_prediction_secret_key")
    DB_HOST = os.environ.get("DB_HOST", "localhost")
    DB_USER = os.environ.get("DB_USER", "root")
    DB_PASSWORD = os.environ.get("DB_PASSWORD", "Jerisha@123")
    DB_NAME = os.environ.get("DB_NAME", "placement_prediction")

    PERMANENT_SESSION_LIFETIME = timedelta(hours=3)
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16 MB
    UPLOAD_DATASET_FOLDER = os.path.join(BASE_DIR, "uploads", "datasets")
    UPLOAD_RESUME_FOLDER = os.path.join(BASE_DIR, "uploads", "resumes")
    MODEL_PATH = os.path.join(BASE_DIR, "model.pkl")

    ALLOWED_DATASET_EXTENSIONS = {"csv", "xlsx"}
    ALLOWED_RESUME_EXTENSIONS = {"pdf", "docx"}
