"""
DUALOPS.AI — Configuration
===========================
All environment variables and app settings.
"""

from pydantic_settings import BaseSettings
from typing import List, Optional
import os


class Settings(BaseSettings):
    # ── APP ──
    APP_NAME: str = "DUALOPS.AI"
    VERSION: str = "1.0.0"
    DEBUG: bool = False
    PORT: int = 8000

    # ── DATABASE ──
    # For development: uses SQLite (zero setup)
    # For production: switch to PostgreSQL URL below
    DATABASE_URL: str = "sqlite+aiosqlite:///./dualops.db"
    # DATABASE_URL: str = "postgresql+asyncpg://user:password@localhost/dualops"

    # ── JWT SECURITY ──
    SECRET_KEY: str = "dualops-super-secret-key-change-in-production-2024"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24        # 24 hours
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30               # 30 days

    # ── OAUTH CREDENTIALS ──
    GOOGLE_CLIENT_ID: Optional[str] = None
    GOOGLE_CLIENT_SECRET: Optional[str] = None
    GITHUB_CLIENT_ID: Optional[str] = None
    GITHUB_CLIENT_SECRET: Optional[str] = None
    FRONTEND_URL: str = "http://localhost:8000"
    # Local development only: lets anyone sign in to a shared test account
    # when no real client ID is set. Never enable this on a public server.
    OAUTH_TEST_LOGIN: bool = False

    # ── SCAN ENGINE ──
    # Comma-separated IPv4 addresses or CIDR ranges that /api/scan/recon may scan.
    # Only add networks you own or have written permission to test.
    SCAN_ALLOWED_TARGETS: str = "127.0.0.1"

    # ── CORS ──
    ALLOWED_ORIGINS: List[str] = [
        "http://localhost:3000",    # React dev server
        "http://localhost:5173",    # Vite dev server
        "http://127.0.0.1:3000",
        "http://127.0.0.1:5173",
        "https://dualops.ai",       # Production domain
    ]

    # ── PASSWORD ──
    BCRYPT_ROUNDS: int = 12

    # ── RATE LIMITING ──
    MAX_LOGIN_ATTEMPTS: int = 5
    LOCKOUT_MINUTES: int = 15

    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

# Enforce security in production
if not settings.DEBUG and settings.SECRET_KEY == "dualops-super-secret-key-change-in-production-2024":
    raise ValueError("SECURITY RISK: SECRET_KEY must be changed to a strong unique value when DEBUG=False!")

