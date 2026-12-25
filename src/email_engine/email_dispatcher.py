"""
VIZIO Email Automation Engine
Renders Jinja2 HTML email templates and dispatches Present, Late, Absent, and Outsider security alerts via SMTP.
"""

import os
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime, date
from jinja2 import Environment, FileSystemLoader
from config.config import config

class VizioEmailDispatcher:
    """Automated Email Dispatcher supporting Present, Late, Absent, and Security Alert emails"""

    def __init__(self):
        template_dir = os.path.join(os.path.dirname(__file__), "templates")
        self.jinja_env = Environment(loader=FileSystemLoader(template_dir))
        self.enabled = config.ENABLE_EMAIL_ALERTS

    def _send_smtp_email(self, to_email: str, subject: str, html_content: str) -> bool:
        """Dispatches HTML email via SMTP server"""
        if not self.enabled or not config.SMTP_PASSWORD:
            print(f"[*] [Email Engine] Simulated dispatch to {to_email} | Subject: '{subject}' (Email alerts disabled or missing password)")
            return True

        try:
            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = config.SMTP_USERNAME
            msg["To"] = to_email
            msg.attach(MIMEText(html_content, "html"))

            with smtplib.SMTP(config.SMTP_SERVER, config.SMTP_PORT) as server:
                server.starttls()
                server.login(config.SMTP_USERNAME, config.SMTP_PASSWORD)
                server.sendmail(config.SMTP_USERNAME, to_email, msg.as_string())
            print(f"[✓] [Email Engine] Email sent successfully to {to_email}")
            return True
        except Exception as e:
            print(f"[!] [Email Engine] Failed to dispatch email to {to_email}: {e}")
            return False

    def send_present_email(self, to_email: str, person_id: str, name: str, arrival_time: str):
        """Fires present confirmation email"""
        template = self.jinja_env.get_template("present_email.html")
        html = template.render(
            person_id=person_id,
            name=name,
            arrival_time=arrival_time
        )
        subject = f"[VIZIO] Attendance Confirmed - Present ({name})"
        return self._send_smtp_email(to_email, subject, html)

    def send_late_email(self, to_email: str, person_id: str, name: str, arrival_time: str, late_gap_mins: int):
        """Fires late arrival notification email with exact time gap"""
        template = self.jinja_env.get_template("late_email.html")
        html = template.render(
            person_id=person_id,
            name=name,
            arrival_time=arrival_time,
            late_cutoff=config.LATE_CUTOFF,
            late_gap_mins=late_gap_mins
        )
        subject = f"[VIZIO] Late Arrival Notice - {late_gap_mins}m Delay ({name})"
        return self._send_smtp_email(to_email, subject, html)

    def send_absent_email(self, to_email: str, person_id: str, name: str):
        """Fires session end absent notification email"""
        template = self.jinja_env.get_template("absent_email.html")
        html = template.render(
            person_id=person_id,
            name=name,
            session_end=config.SESSION_END,
            date=date.today().isoformat()
        )
        subject = f"[VIZIO] Absence Notification - {date.today().isoformat()} ({name})"
        return self._send_smtp_email(to_email, subject, html)

    def send_outsider_alert(self, timestamp: str):
        """Fires immediate outsider intruder alert email to admin"""
        template = self.jinja_env.get_template("outsider_alert.html")
        html = template.render(
            timestamp=timestamp,
            camera_source=config.CAMERA_SOURCE
        )
        subject = f"🚨 [SECURITY ALERT] Unidentified Person Detected on VIZIO Camera"
        return self._send_smtp_email(config.ADMIN_EMAIL, subject, html)
