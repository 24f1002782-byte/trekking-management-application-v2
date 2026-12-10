import json
import urllib.request
import smtplib
from email.mime.text import MIMEText

from config import Config




def send_email(to_email, subject, html_body):
    """
    Sends an HTML email through a real SMTP mail server (Gmail, Outlook, ...).
    The server details come from the MAIL_* settings in config.py.
    There is no fallback: if something is wrong an error is raised, so the Celery task fails
    and you can read the reason in the Celery worker terminal.
    """
    if not (Config.MAIL_SERVER and Config.MAIL_USERNAME and Config.MAIL_PASSWORD):
        raise RuntimeError("Email is not configured. Set MAIL_SERVER, MAIL_USERNAME and MAIL_PASSWORD.")

    msg = MIMEText(html_body, "html", "utf-8")
    msg["Subject"] = subject
    msg["From"] = Config.MAIL_FROM or Config.MAIL_USERNAME
    msg["To"] = to_email

    if Config.MAIL_PORT == 465:  # SSL from the start
        server = smtplib.SMTP_SSL(Config.MAIL_SERVER, Config.MAIL_PORT, timeout=30)
    else:  # normally port 587: connect, then switch to a secure connection (STARTTLS)
        server = smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT, timeout=30)
        server.ehlo()
        server.starttls()
        server.ehlo()
    try:
        server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
        server.send_message(msg)
    except smtplib.SMTPAuthenticationError:
        raise RuntimeError("Mail login failed. Check MAIL_USERNAME and MAIL_PASSWORD "
                           "(for Gmail you must use an App Password, not your normal password).")
    finally:
        try:
            server.quit()
        except Exception:
            pass
    return "sent"


def send_gchat(text):
    """Sends a message to a Google Chat webhook (only if GCHAT_WEBHOOK_URL is set)."""
    if not Config.GCHAT_WEBHOOK_URL:
        return False
    try:
        request = urllib.request.Request(
            Config.GCHAT_WEBHOOK_URL,
            data=json.dumps({"text": text}).encode("utf-8"),
            headers={"Content-Type": "application/json"},
        )
        urllib.request.urlopen(request, timeout=10)
        return True
    except Exception as error:
        print("Could not send Google Chat message:", error)
        return False
