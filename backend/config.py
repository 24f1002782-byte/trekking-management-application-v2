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

    # ---------- Redis + Celery (background jobs) ----------

    # Daily reminder job: time of the day and how many days ahead to look

    # Email (optional). If MAIL_SERVER is empty, emails are saved in backend/outbox/
    # Google Chat webhook (optional)

    # ---------- Redis cache ----------
