"""
Helper for demos: run the scheduled jobs right now instead of waiting for the schedule.

    python run_jobs_now.py reminders
    python run_jobs_now.py report
"""
import sys
from tasks import send_daily_reminders, send_monthly_report

if len(sys.argv) < 2 or sys.argv[1] not in ("reminders", "report"):
    print("Usage: python run_jobs_now.py reminders|report")
elif sys.argv[1] == "reminders":
    print("Job sent to Celery worker:", send_daily_reminders.delay().id)
else:
    print("Job sent to Celery worker:", send_monthly_report.delay().id)
