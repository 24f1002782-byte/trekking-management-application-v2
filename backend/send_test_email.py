"""
Checks your mail settings by sending one real test email.

    python send_test_email.py your.email@gmail.com
"""
import sys
from mailer import send_email

if len(sys.argv) < 2:
    print("Usage: python send_test_email.py your.email@gmail.com")
else:
    try:
        send_email(sys.argv[1], "TMA test email", "<h3>It works!</h3><p>Your mail server settings are correct.</p>")
        print("SUCCESS - test email sent to", sys.argv[1], "(also check the Spam folder)")
    except Exception as error:
        print("FAILED -", error)
