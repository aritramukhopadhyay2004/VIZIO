"""
Automated 3-State Email & Sunday 6:00 PM Weekly HOD Report Dispatcher
Generates per-day multi-sheet Excel (.xlsx) and CSV weekly reports with routine subjects & timings.
"""

from datetime import date, datetime, timedelta
from email.message import EmailMessage
from io import BytesIO
import os
import smtplib
import threading
import time
import pandas as pd
from flask import render_template

from database import db, Student, Attendance, Holiday, ClassRoutine, HodEmail, EmailSettings
from tnu_routines import get_default_weekly_routine, DAYS
from utils import get_all_periods


DEFAULT_HOD_EMAIL = "redranger4004@gmail.com"


def get_or_create_email_settings():
    """Fetch EmailSettings row or seed from environment variables."""
    cfg = EmailSettings.query.first()
    if not cfg:
        cfg = EmailSettings(
            smtp_server=os.getenv("SMTP_SERVER", "smtp.gmail.com"),
            smtp_port=int(os.getenv("SMTP_PORT", 587)),
            smtp_username=os.getenv("SMTP_USERNAME", ""),
            smtp_password=os.getenv("SMTP_PASSWORD", ""),
            default_hod_email=DEFAULT_HOD_EMAIL,
            enable_alerts=(os.getenv("ENABLE_EMAIL_ALERTS", "False").lower() == "true"),
        )
        db.session.add(cfg)
        db.session.commit()
    return cfg


def _get_day_routine_map(school: str, department: str, class_name: str, day_name: str, semester: int = 3):
    rows = ClassRoutine.query.filter_by(
        school=school, department=department, class_name=class_name,
        semester=semester, day_of_week=day_name
    ).all()
    if rows:
        return {r.period_number: r.subject for r in rows}
    default_week = get_default_weekly_routine(school, department, class_name, semester)
    return {item["period"]: item["subject"] for item in default_week.get(day_name, [])}


def build_weekly_class_reports(app, school: str, department: str, class_name: str, week_start: date, week_end: date):
    """
    Build:
      1. Multi-sheet Excel (.xlsx) where each sheet is one date (YYYY-MM-DD),
         rows are students, columns are that day's 'Subject (HH:MM-HH:MM)',
         and cells are present / absent / leave / unknown.
      2. Consolidated weekly CSV (.csv) with Date, Day, UID, Student Name, and Period columns.
      3. Summary dict {students, present, late, absent}.
    """
    with app.app_context():
        students = (
            Student.query.filter_by(status="active")
            .filter(Student.school == school)
            .filter(Student.department == department)
            .filter(Student.class_name == class_name)
            .order_by(Student.name)
            .all()
        )
        periods = get_all_periods()
        student_ids = {s.id for s in students}
        holidays = {
            h.date: h.title
            for h in Holiday.query.filter(Holiday.date >= week_start, Holiday.date <= week_end).all()
        }

        records = Attendance.query.filter(
            Attendance.date >= week_start,
            Attendance.date <= week_end,
            Attendance.student_id.in_(student_ids) if student_ids else False,
        ).all()

        att_map = {}
        for r in records:
            att_map.setdefault((r.student_id, r.date), {})[r.period] = r.status

        today = date.today()
        last_sunday = today - timedelta(days=today.weekday() + 1)

        xlsx_buf = BytesIO()
        csv_rows = []
        total_present = 0
        total_late = 0
        total_absent = 0

        with pd.ExcelWriter(xlsx_buf, engine="openpyxl") as writer:
            cur = week_start
            while cur <= week_end:
                is_sun = (cur.weekday() == 6)
                day_name = "Sun" if is_sun else DAYS[cur.weekday()]
                subj_map = {} if is_sun else _get_day_routine_map(school, department, class_name, day_name)
                is_holiday = cur in holidays
                is_past_working = (cur <= last_sunday) and (not is_sun) and (not is_holiday)

                col_headers = []
                for idx, p in enumerate(periods, start=1):
                    subj = "Sunday / Holiday" if (is_sun or is_holiday) else subj_map.get(idx, f"Period {idx}")
                    col_headers.append(f"{subj} ({p['start']}-{p['end']})")

                sheet_rows = []
                for s in students:
                    row_dict = {"UID": s.uid, "Student Name": s.name}
                    csv_row = {
                        "Date": cur.isoformat(),
                        "Day": day_name,
                        "UID": s.uid,
                        "Student Name": s.name,
                    }
                    day_recs = att_map.get((s.id, cur), {})
                    for idx, p in enumerate(periods, start=1):
                        header = col_headers[idx - 1]
                        if is_sun:
                            st = "sunday"
                        elif is_holiday:
                            st = f"holiday ({holidays[cur]})"
                        else:
                            st = day_recs.get(p["number"], "absent" if is_past_working else "unknown")
                            if st == "unknown" and is_past_working:
                                st = "absent"
                            if st == "present":
                                total_present += 1
                            elif st == "late":
                                total_late += 1
                            elif st == "absent":
                                total_absent += 1

                        row_dict[header] = st
                        csv_row[f"P{idx} [{header}]"] = st

                    sheet_rows.append(row_dict)
                    csv_rows.append(csv_row)

                df_day = pd.DataFrame(sheet_rows if sheet_rows else [{"UID": "No students", "Student Name": ""}])
                sheet_name = f"{cur.isoformat()} {day_name}"[:31]
                df_day.to_excel(writer, sheet_name=sheet_name, index=False)
                cur += timedelta(days=1)

        xlsx_buf.seek(0)
        csv_buf = BytesIO()
        pd.DataFrame(csv_rows).to_csv(csv_buf, index=False)
        csv_buf.seek(0)

        summary = {
            "students": len(students),
            "present": total_present,
            "late": total_late,
            "absent": total_absent,
        }
        return xlsx_buf.getvalue(), csv_buf.getvalue(), summary


def send_email_with_attachments(smtp_cfg: EmailSettings, to_email: str, subject: str, html_body: str, attachments=None):
    """Send an HTML email with optional [(filename, bytes, maintype, subtype)] attachments."""
    if not smtp_cfg.smtp_username or not smtp_cfg.smtp_password:
        return False, "SMTP username/password not configured in Admin Panel → HOD Emails & Reports."

    msg = EmailMessage()
    msg["Subject"] = subject
    msg["From"] = smtp_cfg.smtp_username
    msg["To"] = to_email
    msg.set_content("Please view this email in an HTML-capable client.")
    msg.add_alternative(html_body, subtype="html")

    for fname, data_bytes, maintype, subtype in (attachments or []):
        msg.add_attachment(data_bytes, maintype=maintype, subtype=subtype, filename=fname)

    try:
        with smtplib.SMTP(smtp_cfg.smtp_server, int(smtp_cfg.smtp_port), timeout=20) as server:
            server.ehlo()
            server.starttls()
            server.ehlo()
            server.login(smtp_cfg.smtp_username, smtp_cfg.smtp_password)
            server.send_message(msg)
        return True, f"Sent to {to_email}"
    except Exception as e:
        return False, str(e)


def send_weekly_hod_reports(app, week_end: date = None):
    """Generate and email weekly attendance reports to each class's assigned HOD (default redranger4004@gmail.com)."""
    with app.app_context():
        if week_end is None:
            today = date.today()
            week_start = today - timedelta(days=today.weekday())
            week_end = week_start + timedelta(days=6)
        else:
            week_start = week_end - timedelta(days=6)

        smtp_cfg = get_or_create_email_settings()
        active_students = Student.query.filter_by(status="active").all()
        class_groups = sorted({
            (s.school or "School of Technology", s.department or "Computer Science & Engineering", s.class_name or "General")
            for s in active_students
        })

        results = []
        for sch, dept, cls in class_groups:
            hod = HodEmail.query.filter_by(school=sch, department=dept, class_name=cls).first()
            to_email = hod.hod_email if (hod and hod.hod_email) else (smtp_cfg.default_hod_email or DEFAULT_HOD_EMAIL)
            hod_name = hod.hod_name if hod else "HOD"

            xlsx_bytes, _csv_bytes, summary = build_weekly_class_reports(app, sch, dept, cls, week_start, week_end)
            html_body = render_template(
                "email_weekly_report.html",
                hod_name=hod_name,
                school=sch,
                department=dept,
                class_name=cls,
                week_start=week_start.isoformat(),
                week_end=week_end.isoformat(),
                summary=summary,
            )

            safe_cls = "".join(c if c.isalnum() else "_" for c in cls)[:30]
            attachments = [
                (f"weekly_attendance_{safe_cls}_{week_end.isoformat()}.xlsx", xlsx_bytes, "application", "vnd.openxmlformats-officedocument.spreadsheetml.sheet"),
            ]
            ok, msg = send_email_with_attachments(
                smtp_cfg,
                to_email,
                f"[VIZIO] Weekly Attendance Report ({week_start} to {week_end}) - {cls}",
                html_body,
                attachments=attachments,
            )
            results.append({"class": cls, "to": to_email, "success": ok, "message": msg})

        if any(r["success"] for r in results):
            smtp_cfg.last_weekly_sent_date = week_end
            db.session.commit()

        return results


def send_3state_alert_email(app, alert_type: str, student_name: str, uid: str, confidence: float, minute_gap: int = 0, to_email: str = None):
    """Send automated 3-state (present/late/absent) or outsider alert email via Jinja2 template."""
    with app.app_context():
        smtp_cfg = get_or_create_email_settings()
        if not smtp_cfg.enable_alerts:
            return False, "Email alerts disabled"
        recipient = to_email or smtp_cfg.default_hod_email or DEFAULT_HOD_EMAIL
        html_body = render_template(
            "email_status_alert.html",
            alert_type=alert_type,
            student_name=student_name,
            uid=uid,
            confidence=round(float(confidence), 1),
            minute_gap=minute_gap,
            timestamp=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        )
        return send_email_with_attachments(
            smtp_cfg,
            recipient,
            f"[VIZIO {alert_type.upper()}] {student_name} ({uid})",
            html_body,
        )


_scheduler_started = False


def start_weekly_scheduler(app):
    """Start background thread that sends weekly HOD reports every Sunday at 6:00 PM (18:00)."""
    global _scheduler_started
    if _scheduler_started:
        return
    _scheduler_started = True

    def _loop():
        while True:
            try:
                now = datetime.now()
                if now.weekday() == 6 and now.hour >= 18:
                    with app.app_context():
                        cfg = get_or_create_email_settings()
                        if cfg.last_weekly_sent_date != now.date():
                            print(f"[WeeklyScheduler] Sunday 6 PM reached ({now.date()}); dispatching weekly HOD reports...", flush=True)
                            send_weekly_hod_reports(app, week_end=now.date())
            except Exception as e:
                print(f"[WeeklyScheduler] Note: {e}", flush=True)
            time.sleep(30)

    threading.Thread(target=_loop, daemon=True).start()
