import logging
import os
import smtplib
from email.message import EmailMessage


def notify(company, identifier):
    if not os.getenv("SMTP_HOST"):
        return
    try:
        mail = EmailMessage()
        mail["From"] = os.environ["SMTP_USER"]
        mail["To"] = os.environ["SPONSOR_TO"]
        mail["Subject"] = "Pravaah sponsor inquiry"
        mail.set_content(
            f"{company} submitted inquiry {identifier}. Review in the admin API."
        )
        with smtplib.SMTP_SSL(os.environ["SMTP_HOST"], 465, timeout=10) as smtp:
            smtp.login(os.environ["SMTP_USER"], os.environ["SMTP_PASSWORD"])
            smtp.send_message(mail)
    except Exception:
        logging.exception("Sponsor mail failed for %s", identifier)
