import json
import os
import smtplib
import urllib.request
from datetime import datetime
from email.mime.text import MIMEText

from config import Config


def send_email(to_email, subject, html_body):
    """
    Sends an HTML email.
    If no MAIL_SERVER is configured (the normal case on a student laptop),
    the email is saved as an .html file in backend/outbox/ so you can open it.
    """
    if Config.MAIL_SERVER:
        try:
            msg = MIMEText(html_body, "html")
            msg["Subject"] = subject
            msg["From"] = Config.MAIL_FROM
            msg["To"] = to_email
            with smtplib.SMTP(Config.MAIL_SERVER, Config.MAIL_PORT) as server:
                server.starttls()
                if Config.MAIL_USERNAME:
                    server.login(Config.MAIL_USERNAME, Config.MAIL_PASSWORD)
                server.send_message(msg)
            return "sent"
        except Exception as error:
            print("Could not send email:", error)

    os.makedirs(Config.OUTBOX_FOLDER, exist_ok=True)
    stamp = datetime.now().strftime("%Y%m%d_%H%M%S_%f")
    filename = "email_%s_%s.html" % (stamp, to_email.replace("@", "_at_"))
    path = os.path.join(Config.OUTBOX_FOLDER, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write("<p><b>To:</b> %s<br><b>Subject:</b> %s</p><hr>%s" % (to_email, subject, html_body))
    print("Email saved to", path)
    return "saved"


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
