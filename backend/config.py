import os
from datetime import timedelta

basedir = os.path.abspath(os.path.dirname(__file__))


class Config:
    # ---------- Database (SQLite file is created automatically) ----------
    SQLALCHEMY_DATABASE_URI = "sqlite:///" + os.path.join(basedir, "tma.db")
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # ---------- The one and only Admin (created automatically) ----------
    ADMIN_NAME = "Admin"
    ADMIN_EMAIL = "admin@tma.com"
    ADMIN_PASSWORD = "admin123"

    # ---------- Login tokens (JWT) ----------
    JWT_SECRET_KEY = os.environ.get("JWT_SECRET_KEY", "tma-v2-secret-key-change-me-1234567890")
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(hours=8)

    # ---------- Redis + Celery (background jobs) ----------
    CELERY_BROKER_URL = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
    CELERY_RESULT_BACKEND = os.environ.get("CELERY_RESULT_BACKEND", "redis://localhost:6379/1")
    EXPORT_FOLDER = os.path.join(basedir, "exports")
    OUTBOX_FOLDER = os.path.join(basedir, "outbox")

    # Daily reminder job: time of the day and how many days ahead to look
    REMINDER_HOUR = int(os.environ.get("REMINDER_HOUR", 8))
    REMINDER_MINUTE = int(os.environ.get("REMINDER_MINUTE", 0))
    REMINDER_DAYS_AHEAD = 7

    # Email (optional). If MAIL_SERVER is empty, emails are saved in backend/outbox/
    MAIL_SERVER = os.environ.get("MAIL_SERVER", "")
    MAIL_PORT = int(os.environ.get("MAIL_PORT", 587))
    MAIL_USERNAME = os.environ.get("MAIL_USERNAME", "")
    MAIL_PASSWORD = os.environ.get("MAIL_PASSWORD", "")
    MAIL_FROM = os.environ.get("MAIL_FROM", "tma@example.com")
    # Google Chat webhook (optional)
    GCHAT_WEBHOOK_URL = os.environ.get("GCHAT_WEBHOOK_URL", "")

    # ---------- Redis cache ----------
    CACHE_REDIS_URL = os.environ.get("CACHE_REDIS_URL", "redis://localhost:6379/2")
    CACHE_TTL_SECONDS = 60
