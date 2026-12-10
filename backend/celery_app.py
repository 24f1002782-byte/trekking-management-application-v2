import os
import sys

from celery import Celery, Task
from celery.schedules import crontab

from config import Config

# Make sure Python can always find app.py, models, etc. (needed by the Celery worker)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))


class ContextTask(Task):
    """Runs every task inside the Flask app context (so the database can be used)."""

    def __call__(self, *args, **kwargs):
        from app import app  # imported here to avoid a circular import

        with app.app_context():
            return self.run(*args, **kwargs)


celery = Celery(
    "tma",
    broker=Config.CELERY_BROKER_URL,
    backend=Config.CELERY_RESULT_BACKEND,
    task_cls=ContextTask,
    include=["tasks"],
)

# Celery's default "prefork" pool does NOT work on Windows (tasks fail with
# "not enough values to unpack"). "solo" works everywhere, so use it on Windows.
celery.conf.worker_pool = os.environ.get("CELERY_POOL", "solo" if os.name == "nt" else "prefork")
celery.conf.broker_connection_retry_on_startup = True

# ---- Celery Beat: scheduled jobs ----
celery.conf.timezone = "Asia/Kolkata"
celery.conf.beat_schedule = {
    # Daily reminder for upcoming treks
    "daily-trek-reminders": {
        "task": "tasks.send_daily_reminders",
        "schedule": crontab(hour=Config.REMINDER_HOUR, minute=Config.REMINDER_MINUTE),
    },
    # Monthly report for the Admin: 1st day of every month at 07:00
    "monthly-admin-report": {
        "task": "tasks.send_monthly_report",
        "schedule": crontab(day_of_month=1, hour=7, minute=0),
    },
}
