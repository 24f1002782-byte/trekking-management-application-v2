"""
Helper for demos: run the scheduled jobs right now instead of waiting for the schedule.
The Celery worker must be running.

    python run_jobs_now.py reminders
    python run_jobs_now.py report
"""
import sys
from tasks import send_daily_reminders, send_monthly_report

if len(sys.argv) < 2 or sys.argv[1] not in ("reminders", "report"):
    print("Usage: python run_jobs_now.py reminders|report")
    sys.exit()

task = send_daily_reminders if sys.argv[1] == "reminders" else send_monthly_report
try:
    result = task.apply_async(retry=False)
except Exception as error:
    print("Could not reach Redis:", error)
    sys.exit(1)

print("Job sent to the Celery worker. Job id:", result.id)
try:
    print("RESULT:", result.get(timeout=30))
    print("Done. Check backend/outbox/ for the email / report files.")
except Exception:
    print("No answer in 30 seconds -> the Celery worker is not running (or it crashed). Look at the worker window.")
