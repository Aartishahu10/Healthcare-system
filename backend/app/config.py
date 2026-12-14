import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


def normalize_database_url(value):
    if not value:
        return value
    return (
        value.replace("\\\\n", "")
        .replace("\\n", "")
        .replace("\\\\r", "")
        .replace("\\r", "")
        .replace("\r", "")
        .replace("\n", "")
        .strip()
    )


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "development-only-secret")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY", "development-only-jwt")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)
    SQLALCHEMY_DATABASE_URI = normalize_database_url(
        os.getenv("DATABASE_URL", "sqlite:///veterinary_healthcare.db")
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5173")
    MAX_CONTENT_LENGTH = int(os.getenv("MAX_CONTENT_LENGTH", 5_242_880))
    UPLOAD_FOLDER = os.getenv(
        "UPLOAD_FOLDER", os.path.join(os.path.dirname(__file__), "uploads")
    )
    ALLOWED_IMAGE_TYPES = {"image/jpeg", "image/png", "image/webp"}
    GENERATIVE_AI_API_KEY = os.getenv("GENERATIVE_AI_API_KEY", "")
    OVERPASS_URL = os.getenv(
        "OVERPASS_URL", "https://overpass-api.de/api/interpreter"
    )
    NOMINATIM_URL = os.getenv(
        "NOMINATIM_URL", "https://nominatim.openstreetmap.org"
    )
    OUTBOUND_API_TIMEOUT = int(os.getenv("OUTBOUND_API_TIMEOUT", "15"))


class ProductionConfig(Config):
    ENV = "production"
    DEBUG = False
    TESTING = False
    SECRET_KEY = os.getenv("SECRET_KEY")
    JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
    SQLALCHEMY_DATABASE_URI = normalize_database_url(
        os.getenv("DATABASE_URL", "sqlite:///veterinary_healthcare.db")
    )
    FRONTEND_URL = os.getenv("FRONTEND_URL", "http://localhost:5000")

    @classmethod
    def validate(cls):
        missing = [
            name for name, value in (
                ("SECRET_KEY", cls.SECRET_KEY),
                ("JWT_SECRET_KEY", cls.JWT_SECRET_KEY),
            )
            if not value or "replace-with" in value
        ]
        if missing:
            raise RuntimeError(
                "Missing production secrets: " + ", ".join(missing)
            )

