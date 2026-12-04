
import os
from pathlib import Path
from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")


class Config:
    SECRET_KEY = os.getenv("SECRET_KEY")

    if not SECRET_KEY:
        raise RuntimeError(
            "SECRET_KEY is missing. Please add it to your .env file."
        )

    DATABASE = BASE_DIR / "instance" / "opps.db"

    JUDGE0_URL = os.getenv("JUDGE0_URL", "")
    JUDGE0_API_KEY = os.getenv("JUDGE0_API_KEY", "")

    # Session security
    SESSION_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = "Lax"

    # Keep False for local HTTP development.
    # Set to True when deploying with HTTPS.
    SESSION_COOKIE_SECURE = (
        os.getenv("SESSION_COOKIE_SECURE", "False").lower() == "true"
    )

    # Limit the maximum size of a request to 1 MB.
    MAX_CONTENT_LENGTH = 1 * 1024 * 1024
