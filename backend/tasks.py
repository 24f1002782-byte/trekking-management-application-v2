import csv
import os
from datetime import date, datetime, timedelta

from sqlalchemy import func

from celery_app import celery
from config import Config
from mailer import send_email, send_gchat
from models import db, User, Trek, Booking, Notification


# ----------------------------------------------------------------------------
# 1) Scheduled job: daily reminders for upcoming treks
# ----------------------------------------------------------------------------
@celery.task
def send_daily_reminders():
    today = date.today()
    last_day = today + timedelta(days=Config.REMINDER_DAYS_AHEAD)
    bookings = Booking.query.join(Trek).filter(
        Booking.status == "Booked",
        Trek.start_date >= today,
        Trek.start_date <= last_day,
    ).all()

    sent = 0
    failed = []
    for b in bookings:
        trek = b.trek
        days_left = (trek.start_date - today).days
        text = ("Hi %s, reminder: your trek '%s' (%s) starts on %s (in %d day(s)). "
                "Instructions: carry a photo ID, a water bottle, warm clothes and reach the meeting point on time."
                % (b.user.name, trek.name, trek.location, trek.start_date.strftime("%d %b %Y"), days_left))
        try:
            send_email(b.user.email, "Trek reminder: " + trek.name, "<p>%s</p>" % text)
            sent += 1
        except Exception as error:  # one wrong email must not stop the other reminders
            failed.append("%s (%s)" % (b.user.email, error))
        send_gchat(text)
    if not bookings:
        return "Reminders sent: 0 (no booked trek starts in the next %d days)" % Config.REMINDER_DAYS_AHEAD
    if failed:
        raise RuntimeError("Reminders sent: %d, failed: %d -> %s" % (sent, len(failed), "; ".join(failed)))
    return "Reminders sent: %d" % sent


# ----------------------------------------------------------------------------
# 2) Scheduled job: monthly activity report for the Admin
# ----------------------------------------------------------------------------
@celery.task
def send_monthly_report(year=None, month=None):
    if year is None or month is None:  # default = the previous month
        last_month_end = date.today().replace(day=1) - timedelta(days=1)
        year, month = last_month_end.year, last_month_end.month

    start = date(year, month, 1)
    end = date(year + 1, 1, 1) if month == 12 else date(year, month + 1, 1)

    treks = Trek.query.filter(Trek.start_date >= start, Trek.start_date < end,
                              Trek.progress.in_(["Started", "Ongoing", "Completed"])).all()
    participants = sum(t.registered_count() for t in treks)

    rows = db.session.query(Trek.name, func.count(Booking.id)).join(Booking, Booking.trek_id == Trek.id) \
        .filter(Booking.status != "Cancelled",
                Booking.booking_date >= datetime.combine(start, datetime.min.time()),
                Booking.booking_date < datetime.combine(end, datetime.min.time())) \
        .group_by(Trek.id).order_by(func.count(Booking.id).desc()).limit(5).all()
    popular = "".join("<tr><td>%s</td><td>%d</td></tr>" % (name, count) for name, count in rows)
    if not popular:
        popular = "<tr><td colspan='2'>No bookings this month</td></tr>"

    title = start.strftime("%B %Y")
    html = """
    <h2>Trekking Activity Report - %s</h2>
    <table border="1" cellpadding="8" cellspacing="0">
      <tr><td>Number of treks conducted</td><td><b>%d</b></td></tr>
      <tr><td>Number of users participated</td><td><b>%d</b></td></tr>
    </table>
    <h3>Popular treks</h3>
    <table border="1" cellpadding="8" cellspacing="0">
      <tr><th>Trek</th><th>Bookings</th></tr>%s
    </table>
    """ % (title, len(treks), participants, popular)


    admin = User.query.filter_by(role="admin").first()
    send_email(admin.email, "Monthly trekking report - " + title, html)
    return "Monthly report emailed to %s for %s" % (admin.email, title)


# ----------------------------------------------------------------------------
# 3) User triggered job: export trekking history as CSV
# ----------------------------------------------------------------------------
@celery.task
def export_history_csv(user_id):
    bookings = Booking.query.filter_by(user_id=user_id).order_by(Booking.booking_date.desc()).all()

    os.makedirs(Config.EXPORT_FOLDER, exist_ok=True)
    filename = "trekking_history_user%d_%s.csv" % (user_id, datetime.now().strftime("%Y%m%d_%H%M%S"))
    with open(os.path.join(Config.EXPORT_FOLDER, filename), "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["User ID", "Trek Name", "Location", "Booking Status",
                         "Booking Date", "Trek Start Date", "Trek End Date"])
        for b in bookings:
            writer.writerow([b.user_id, b.trek.name, b.trek.location, b.status,
                             b.booking_date.strftime("%Y-%m-%d"), b.trek.start_date, b.trek.end_date])

    # The alert that the user will see on the dashboard
    db.session.add(Notification(user_id=user_id, message="Your trekking history export is ready.", link=filename))
    db.session.commit()
    return filename
