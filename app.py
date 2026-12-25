from flask import Flask, render_template, request, jsonify, session, redirect, url_for, send_file
from datetime import datetime, date, timedelta
import os
from config import CONFIG
from database import db, init_db, Student, StudentEmbedding, Attendance, AdminUser, AdminLog, RoutineSlot, Holiday, ClassRoutine, HodEmail, EmailSettings, KnowledgeDocument, KnowledgeChunk
from tnu_academics import TNU_ACADEMICS
from tnu_routines import get_default_weekly_routine, DAYS
from email_automation import (
    get_or_create_email_settings, build_weekly_class_reports,
    send_weekly_hod_reports, send_3state_alert_email, start_weekly_scheduler
)
from rag_ocr_engine import (
    validate_upload, extract_document_text, parse_and_update_routine,
    parse_and_update_holidays, index_knowledge_document, answer_admin_rag_query
)
from auth import login_required, get_current_admin, verify_admin_credentials, log_admin_action, create_admin_user
from utils import (
    get_period_from_time, get_all_periods, get_period_time_range, 
    parse_date, format_date, calculate_attendance_percentage, is_school_day
)
import json
from werkzeug.utils import secure_filename
import pandas as pd
from io import BytesIO

# Initialize Flask app
app = Flask(__name__)
app.config.from_object(CONFIG)

# Initialize database
init_db(app)
start_weekly_scheduler(app)

# ============================================================================
# PUBLIC ROUTES - Anyone can view attendance
# ============================================================================

@app.route('/')
def index():
    """Home page"""
    return redirect(url_for('attendance_viewer'))

@app.route('/dashboard')
def vizio_dashboard():
    """VIZIO Live AI Surveillance HUD Dashboard"""
    return render_template('vizio_dashboard.html')

from threading import Condition, Lock, Thread
import time
import cv2
import numpy as np
from flask import Response

class CameraService:
    def __init__(self):
        self.cap = None
        self.frame_lock = Lock()
        self.state_lock = Lock()
        self.frame_cond = Condition(self.frame_lock)
        self.engine = None
        self.matcher = None
        self.latest_frame = None
        self.latest_jpeg = None
        self.frame_seq = 0
        self.latest_boxes = []
        self.detected_cards = []
        self.activity_logs = []
        self._last_logged_at = {}
        self._started = False
        cascade_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'haarcascade_frontalface_default.xml')
        self.fast_cascade = cv2.CascadeClassifier(cascade_path) if os.path.exists(cascade_path) else None

    def start(self):
        """Start background camera capture and AI inference threads once."""
        if self._started:
            return
        with self.state_lock:
            if self._started:
                return
            self._started = True
            Thread(target=self._capture_loop, daemon=True).start()
            Thread(target=self._inference_loop, daemon=True).start()

    def _ensure_engine(self):
        if self.engine is None:
            try:
                from src.face_engine import get_face_engine
                from src.matcher import VectorMatcher
                engine = get_face_engine()
                matcher = VectorMatcher(default_threshold=0.45)
                with app.app_context():
                    matcher.load_from_db(db.session, Student, StudentEmbedding)
                self.engine = engine
                self.matcher = matcher
            except Exception as e:
                print(f"[CameraService] Engine init note: {e}")

    def _open_camera(self):
        cap = cv2.VideoCapture(0, cv2.CAP_DSHOW)
        if not cap.isOpened():
            cap.release()
            cap = cv2.VideoCapture(0)
        if cap.isOpened():
            cap.set(cv2.CAP_PROP_FOURCC, cv2.VideoWriter_fourcc(*'MJPG'))
            cap.set(cv2.CAP_PROP_BUFFERSIZE, 1)
            cap.set(cv2.CAP_PROP_FRAME_WIDTH, 1280)
            cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 720)
            cap.set(cv2.CAP_PROP_FPS, 30)
        return cap

    @staticmethod
    def _fit_text(text: str, font: int, start_scale: float, min_scale: float, max_width: int, thickness: int = 1):
        """Scale font size flexibly between min_scale and start_scale to fit within max_width."""
        scale = start_scale
        while scale > min_scale:
            (tw, th), _ = cv2.getTextSize(text, font, scale, thickness)
            if tw <= max_width:
                return text, scale, tw, th
            scale = round(scale - 0.02, 2)

        scale = min_scale
        trimmed = text
        while len(trimmed) > 3:
            (tw, th), _ = cv2.getTextSize(trimmed + "..", font, scale, thickness)
            if tw <= max_width:
                return trimmed + "..", scale, tw, th
            trimmed = trimmed[:-1]
        (tw, th), _ = cv2.getTextSize(text, font, scale, thickness)
        return text, scale, tw, th

    def _draw_face_annotation(self, frame, x: int, y: int, w: int, h: int, color, label_main: str, label_sub: str):
        """Draw face bounding box with a matching-width two-line label box (Name, ID) and flexible font sizing."""
        fh, fw = frame.shape[:2]
        font = cv2.FONT_HERSHEY_SIMPLEX
        pad_x = 6
        pad_y = 5
        gap = 4

        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

        box_w = max(40, w)
        avail_w = max(20, box_w - 2 * pad_x)
        main_txt, main_scale, _, main_th = self._fit_text(label_main, font, 0.55, 0.24, avail_w, 1)
        sub_txt, sub_scale, _, sub_th = self._fit_text(label_sub, font, 0.45, 0.22, avail_w, 1)

        header_h = pad_y + main_th + gap + sub_th + pad_y
        box_x = max(0, min(x, fw - box_w))
        if y - header_h >= 2:
            box_y = y - header_h
        elif y + h + header_h <= fh - 2:
            box_y = y + h
        else:
            box_y = max(2, y)

        cv2.rectangle(frame, (box_x, box_y), (box_x + box_w, box_y + header_h), color, -1)
        main_y = box_y + pad_y + main_th
        sub_y = main_y + gap + sub_th
        cv2.putText(frame, main_txt, (box_x + pad_x, main_y), font, main_scale, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.putText(frame, sub_txt, (box_x + pad_x, sub_y), font, sub_scale, (255, 255, 255), 1, cv2.LINE_AA)
        return (int(box_x), int(box_y), int(box_w), int(header_h))

    def _track_boxes_fast(self, frame, ai_boxes):
        """Snap AI identity boxes to live Haar face detections for zero-lag tracking."""
        if not ai_boxes or self.fast_cascade is None or self.fast_cascade.empty():
            return ai_boxes

        small = cv2.resize(frame, (320, 240))
        gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
        sx = frame.shape[1] / 320.0
        sy = frame.shape[0] / 240.0
        detected = self.fast_cascade.detectMultiScale(gray, scaleFactor=1.2, minNeighbors=4, minSize=(30, 30))
        if len(detected) == 0:
            return ai_boxes

        live_rects = [(int(fx * sx), int(fy * sy), int(fw * sx), int(fh * sy)) for (fx, fy, fw, fh) in detected]
        tracked = []
        used = set()
        for (ax, ay, aw, ah, color, label_main, label_sub) in ai_boxes:
            acx, acy = ax + aw * 0.5, ay + ah * 0.5
            best_idx = -1
            best_dist = float('inf')
            for i, (lx, ly, lw, lh) in enumerate(live_rects):
                if i in used:
                    continue
                lcx, lcy = lx + lw * 0.5, ly + lh * 0.5
                dist = ((acx - lcx) ** 2 + (acy - lcy) ** 2) ** 0.5
                if dist < max(aw, ah) * 1.4 and dist < best_dist:
                    best_dist = dist
                    best_idx = i
            if best_idx != -1:
                used.add(best_idx)
                lx, ly, lw, lh = live_rects[best_idx]
                tracked.append((lx, ly, lw, lh, color, label_main, label_sub))
            else:
                tracked.append((ax, ay, aw, ah, color, label_main, label_sub))
        return tracked

    def _capture_loop(self):
        while True:
            if self.cap is None or not self.cap.isOpened():
                self.cap = self._open_camera()
                if not self.cap.isOpened():
                    time.sleep(1.0)
                    continue

            ret, frame = self.cap.read()
            if not ret or frame is None:
                self.cap.release()
                self.cap = None
                time.sleep(0.1)
                continue

            with self.state_lock:
                boxes = list(self.latest_boxes)

            boxes = self._track_boxes_fast(frame, boxes)

            annotated = frame.copy()
            fh, fw = annotated.shape[:2]
            live_rects = []
            for x, y, w, h, color, label_main, label_sub in boxes:
                rect = self._draw_face_annotation(annotated, x, y, w, h, color, label_main, label_sub)
                live_rects.append(rect)

            if live_rects:
                with self.state_lock:
                    for idx, rect in enumerate(live_rects):
                        if idx < len(self.detected_cards):
                            self.detected_cards[idx]['label_box'] = list(rect)
                            self.detected_cards[idx]['frame_size'] = [int(fw), int(fh)]

            ok, buffer = cv2.imencode('.jpg', annotated, [cv2.IMWRITE_JPEG_QUALITY, 75])
            jpeg_bytes = buffer.tobytes() if ok else None

            with self.frame_cond:
                self.latest_frame = frame
                if jpeg_bytes:
                    self.latest_jpeg = jpeg_bytes
                    self.frame_seq += 1
                self.frame_cond.notify_all()

    def _inference_loop(self):
        self._ensure_engine()
        while True:
            if not (self.engine and self.matcher):
                time.sleep(0.5)
                self._ensure_engine()
                continue

            with self.frame_lock:
                frame = None if self.latest_frame is None else self.latest_frame.copy()

            if frame is None:
                time.sleep(0.05)
                continue

            try:
                faces = self.engine.detect_and_embed(frame, min_detection_score=0.45)
                boxes = []
                cards = []
                for face in faces:
                    x, y, w, h = face['bbox']
                    res = self.matcher.match(face['embedding'])

                    if res['match']:
                        is_passed = res.get('is_passed_out', False)
                        status_str = res.get('status', 'active')
                        if is_passed or status_str in ['graduated', 'passed out']:
                            color = (0, 165, 255)
                            label_main = res['name']
                            label_sub = res['uid']
                            card_status = 'PASSED OUT'
                        else:
                            color = (0, 255, 0)
                            label_main = res['name']
                            label_sub = res['uid']
                            card_status = 'VERIFIED'

                        now_ts = time.time()
                        uid_key = res['uid']
                        if now_ts - self._last_logged_at.get(uid_key, 0) > 60:
                            self._last_logged_at[uid_key] = now_ts
                            self._record_live_attendance(res['student_id'], res['name'], res['uid'], res['confidence'], card_status)

                        cards.append({
                            'person_id': res['uid'],
                            'uid': res['uid'],
                            'name': res['name'],
                            'dept': res['department'] or 'CSE',
                            'class': res['class_name'] or '3rd Year',
                            'batch': res.get('batch', '') or 'N/A',
                            'course_duration': res.get('course_duration', '') or 'N/A',
                            'status': card_status,
                            'is_passed_out': is_passed,
                            'time': time.strftime("%H:%M:%S")
                        })
                    else:
                        color = (0, 0, 255)
                        label_main = "Unknown"
                        label_sub = "Unenrolled"
                        cards.append({
                            'person_id': 'UNKNOWN',
                            'uid': 'UNENROLLED',
                            'name': 'Unknown Subject',
                            'dept': 'N/A',
                            'class': 'N/A',
                            'batch': 'N/A',
                            'course_duration': 'N/A',
                            'status': 'UNREGISTERED',
                            'is_passed_out': False,
                            'time': time.strftime("%H:%M:%S")
                        })

                    boxes.append((x, y, w, h, color, label_main, label_sub))

                with self.state_lock:
                    self.latest_boxes = boxes
                    if cards:
                        self.detected_cards = cards
                time.sleep(0.2)
            except Exception as e:
                print(f"[CameraService] Inference note: {e}")
                time.sleep(0.2)

    def _record_live_attendance(self, student_id: int, name: str, uid: str, confidence: float, card_status: str):
        """Record recognized student attendance for today's active period and append to live activity log."""
        try:
            period = get_period_from_time(datetime.now().time()) or 1
            today = date.today()
            with app.app_context():
                existing = Attendance.query.filter_by(student_id=student_id, date=today, period=period).first()
                if existing is None:
                    rec = Attendance(
                        student_id=student_id,
                        date=today,
                        period=period,
                        status='present',
                        confidence=round(float(confidence), 1),
                        recorded_by='vizio_cam',
                        notes=f'Auto-recognized ({card_status})'
                    )
                    db.session.add(rec)
                    db.session.commit()
                elif existing.status in ('unknown', 'absent'):
                    existing.status = 'present'
                    existing.confidence = round(float(confidence), 1)
                    existing.recorded_by = 'vizio_cam'
                    db.session.commit()
        except Exception as e:
            print(f"[CameraService] Attendance record note: {e}", flush=True)

        with self.state_lock:
            self.activity_logs.insert(0, {
                'name': name,
                'uid': uid,
                'status': 'present',
                'detail': f"Present • {int(confidence)}% match",
                'time': time.strftime("%I:%M %p")
            })
            self.activity_logs = self.activity_logs[:20]

    def wait_for_frame(self, last_seq: int, timeout: float = 0.5):
        self.start()
        with self.frame_cond:
            if self.frame_seq == last_seq:
                self.frame_cond.wait(timeout=timeout)
            return self.frame_seq, self.latest_jpeg

    def get_frame(self):
        self.start()
        with self.frame_lock:
            if self.latest_jpeg is not None:
                return self.latest_jpeg

        frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(frame, "CAM 0: INITIALIZING...", (150, 240),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
        ret, buffer = cv2.imencode('.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, 75])
        return buffer.tobytes() if ret else b''

camera_service = CameraService()


@app.route('/video_feed')
def video_feed():
    """Live MJPEG video stream for surveillance dashboard"""
    def generate():
        last_seq = -1
        while True:
            seq, frame_bytes = camera_service.wait_for_frame(last_seq, timeout=0.5)
            if frame_bytes and seq != last_seq:
                last_seq = seq
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
    return Response(generate(), mimetype='multipart/x-mixed-replace; boundary=frame')


@app.route('/api/camera/frame')
def camera_frame():
    """Single JPEG camera frame for surveillance dashboard"""
    frame_bytes = camera_service.get_frame()
    if frame_bytes:
        return Response(frame_bytes, mimetype='image/jpeg', headers={"Cache-Control": "no-cache, no-store, must-revalidate"})
    return Response(b'', status=503)


@app.route('/api/camera/detected_cards')
def detected_cards():
    """Return JSON list of live detected student cards for VIZIO surveillance dashboard"""
    return jsonify(camera_service.detected_cards)


@app.route('/api/profiles/<uid>/photo')
def student_profile_photo(uid):
    """Serve the reference enrollment photo for a recognized student UID."""
    safe_uid = os.path.basename(uid).strip()
    if not safe_uid or safe_uid.upper() in ('UNKNOWN', 'UNENROLLED'):
        return Response(b'', status=404)

    face_root = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'face datas')
    if os.path.isdir(face_root):
        for root, dirs, _ in os.walk(face_root):
            for d in dirs:
                if d == safe_uid or d.startswith(f"{safe_uid}_"):
                    student_dir = os.path.join(root, d)
                    for fname in sorted(os.listdir(student_dir)):
                        if fname.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.webp')):
                            return send_file(os.path.join(student_dir, fname))
    return Response(b'', status=404)


@app.route('/api/attendance')
def api_attendance():
    """Return real-time attendance metrics and today's activity logs from the database."""
    today = date.today()
    students = Student.query.filter(Student.status != 'inactive').all()
    total_enrolled = len(students)

    records = Attendance.query.filter_by(date=today).order_by(Attendance.updated_at.desc()).all()
    present_ids = {r.student_id for r in records if r.status == 'present'}
    late_ids = {r.student_id for r in records if r.status == 'late' and r.student_id not in present_ids}
    absent_count = max(0, total_enrolled - len(present_ids) - len(late_ids))

    student_map = {s.id: s for s in students}
    logs = []
    seen_students = set()
    for r in records:
        if r.student_id in seen_students:
            continue
        seen_students.add(r.student_id)
        stu = student_map.get(r.student_id)
        if not stu:
            continue
        ts = (r.updated_at or r.created_at)
        time_str = ts.strftime("%I:%M %p") if ts else "--:--"
        conf_str = f" • {int(r.confidence)}% match" if r.confidence else ""
        logs.append({
            'name': stu.name,
            'uid': stu.uid,
            'status': r.status,
            'detail': f"{r.status.title()} (Period {r.period}){conf_str}",
            'time': time_str
        })

    return jsonify({
        'summary': {
            'total_enrolled': total_enrolled,
            'present': len(present_ids),
            'late': len(late_ids),
            'absent': absent_count
        },
        'logs': logs[:20]
    })


@app.route('/api/reports/csv')
def api_reports_csv():
    """Download today's real attendance records as a CSV file."""
    today = date.today()
    students = Student.query.filter(Student.status != 'inactive').all()
    records = Attendance.query.filter_by(date=today).all()
    rec_map = {}
    for r in records:
        rec_map.setdefault(r.student_id, []).append(r)

    rows = []
    for s in students:
        s_recs = rec_map.get(s.id, [])
        status = 'present' if any(r.status == 'present' for r in s_recs) else (s_recs[0].status if s_recs else 'absent')
        rows.append({
            'Date': today.isoformat(),
            'UID': s.uid,
            'Name': s.name,
            'Department': s.department or '',
            'Class': s.class_name or '',
            'Status': status
        })

    df = pd.DataFrame(rows)
    buf = BytesIO()
    df.to_csv(buf, index=False)
    buf.seek(0)
    return send_file(buf, mimetype='text/csv', as_attachment=True, download_name=f'attendance_{today.isoformat()}.csv')





def get_last_completed_sunday(ref_date=None):
    """Return the Sunday date of the most recently completed week (Mon-Sun)."""
    ref = ref_date or date.today()
    return ref - timedelta(days=ref.weekday() + 1)


def finalize_past_weeks_attendance():
    """Convert any 'unknown' attendance records from completed weeks (on/before last Sunday) to 'absent'."""
    try:
        last_sunday = get_last_completed_sunday()
        updated = (
            Attendance.query.filter(
                Attendance.date <= last_sunday,
                Attendance.status == 'unknown'
            ).all()
        )
        if updated:
            for rec in updated:
                rec.status = 'absent'
                rec.recorded_by = 'system_weekly_close'
            db.session.commit()
    except Exception as e:
        db.session.rollback()
        print(f"[WeeklyClose] Note: {e}")


def is_past_week_working_day(target_date):
    """True if target_date is in a completed week (<= last Sunday) and is not a Sunday or Admin Holiday."""
    if target_date > get_last_completed_sunday():
        return False
    if target_date.weekday() == 6:
        return False
    if Holiday.query.filter_by(date=target_date).first() is not None:
        return False
    return True


def get_class_day_subjects(school, department, class_name, target_date, semester=3):
    """Return {period_number: {'subject': ..., 'is_practical': ...}} for a class on target_date."""
    if not (school and department and class_name) or target_date.weekday() == 6:
        return {}
    day_name = DAYS[target_date.weekday()]
    rows = ClassRoutine.query.filter_by(
        school=school,
        department=department,
        class_name=class_name,
        semester=semester,
        day_of_week=day_name
    ).all()
    if rows:
        return {r.period_number: {'subject': r.subject, 'is_practical': r.is_practical} for r in rows}

    default_week = get_default_weekly_routine(school, department, class_name, semester)
    return {item['period']: {'subject': item['subject'], 'is_practical': item['is_practical']} for item in default_week.get(day_name, [])}


@app.route('/attendance', methods=['GET'])
def attendance_viewer():
    """Public attendance viewer - view daily attendance by date"""
    finalize_past_weeks_attendance()
    
    # Get date from query parameter or use today
    date_str = request.args.get('date', format_date(date.today()))
    attendance_date = parse_date(date_str)
    
    if not attendance_date:
        attendance_date = date.today()
    
    # Get filter parameters
    selected_school = request.args.get('school', '').strip()
    selected_department = request.args.get('department', '').strip()
    selected_class = request.args.get('class_name', '').strip()
    filters_complete = bool(selected_school and selected_department and selected_class)

    periods = get_all_periods()
    grid_data = []
    summary = {'present': 0, 'absent': 0, 'leave': 0, 'unknown': 0, 'total_students': 0}

    if filters_complete:
        # Query active students matching all selected academic filters
        student_query = Student.query.filter_by(status='active')
        student_query = student_query.filter(Student.school == selected_school)
        student_query = student_query.filter(Student.department == selected_department)
        student_query = student_query.filter(Student.class_name == selected_class)
        students = student_query.order_by(Student.name).all()
        student_ids = {s.id for s in students}

        # Get attendance records for this date (scoped to filtered students)
        attendance_records = [
            r for r in Attendance.query.filter_by(date=attendance_date).all()
            if r.student_id in student_ids
        ]

        # Create a dictionary for quick lookup: {student_id: {period: status}}
        attendance_map = {}
        for record in attendance_records:
            if record.student_id not in attendance_map:
                attendance_map[record.student_id] = {}
            attendance_map[record.student_id][record.period] = record.status

        default_period_status = 'absent' if is_past_week_working_day(attendance_date) else 'unknown'

        # Build grid data
        for student in students:
            row = {
                'student_id': student.id,
                'uid': student.uid,
                'name': student.name,
                'school': getattr(student, 'school', '') or '',
                'department': student.department or '',
                'class_name': student.class_name or '',
                'periods': []
            }

            for period in periods:
                status = attendance_map.get(student.id, {}).get(period['number'], default_period_status)
                if status == 'unknown' and default_period_status == 'absent':
                    status = 'absent'
                row['periods'].append({
                    'period': period['number'],
                    'status': status,
                    'color': get_status_color(status)
                })

            grid_data.append(row)

        summary = calculate_daily_summary(attendance_records, len(students))
        if default_period_status == 'absent' and students:
            present_s = sum(1 for r in grid_data if any(p['status'] == 'present' for p in r['periods']))
            leave_s = sum(1 for r in grid_data if not any(p['status'] == 'present' for p in r['periods']) and any(p['status'] == 'leave' for p in r['periods']))
            absent_s = len(grid_data) - present_s - leave_s
            summary = {
                'present': present_s,
                'absent': absent_s,
                'leave': leave_s,
                'unknown': 0,
                'total_students': len(grid_data)
            }

    day_subjects = get_class_day_subjects(selected_school, selected_department, selected_class, attendance_date) if filters_complete else {}

    return render_template(
        'attendance_viewer.html',
        date=attendance_date,
        grid_data=grid_data,
        periods=periods,
        summary=summary,
        tnu_academics=TNU_ACADEMICS,
        selected_school=selected_school,
        selected_department=selected_department,
        selected_class=selected_class,
        filters_complete=filters_complete,
        day_subjects=day_subjects
    )


@app.route('/student/<uid>/attendance', methods=['GET'])
def student_attendance(uid):
    """View specific student's attendance history"""
    
    student = Student.query.filter_by(uid=uid).first()
    if not student:
        return render_template('error.html', message='Student not found'), 404
    
    # Get date range from query parameters
    days = request.args.get('days', '30', type=int)
    end_date = date.today()
    start_date = end_date - pd.Timedelta(days=days)
    
    # Get attendance records
    records = Attendance.query.filter(
        Attendance.student_id == student.id,
        Attendance.date >= start_date,
        Attendance.date <= end_date
    ).all()
    
    # Calculate statistics
    total_records = len(records)
    present_count = len([r for r in records if r.status == 'present'])
    absent_count = len([r for r in records if r.status == 'absent'])
    leave_count = len([r for r in records if r.status == 'leave'])
    unknown_count = len([r for r in records if r.status == 'unknown'])
    
    attendance_percentage = calculate_attendance_percentage(present_count, total_records)
    
    return render_template(
        'student_attendance.html',
        student=student,
        records=records,
        stats={
            'total': total_records,
            'present': present_count,
            'absent': absent_count,
            'leave': leave_count,
            'unknown': unknown_count,
            'percentage': attendance_percentage
        },
        days=days
    )


# ============================================================================
# ADMIN ROUTES - Secured routes for authenticated admins
# ============================================================================

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Admin login page"""
    
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        admin = verify_admin_credentials(username, password)
        
        if admin:
            session['admin_id'] = admin.id
            session['username'] = admin.username
            session.permanent = True
            app.permanent_session_lifetime = app.config['PERMANENT_SESSION_LIFETIME']
            return redirect(url_for('admin_dashboard'))
        else:
            return render_template('admin_login.html', error='Invalid username or password')
    
    return render_template('admin_login.html')


@app.route('/admin/logout', methods=['GET'])
def admin_logout():
    """Admin logout"""
    session.clear()
    return redirect(url_for('index'))


@app.route('/admin/dashboard', methods=['GET', 'POST'])
@login_required
def admin_dashboard():
    """Admin dashboard - edit attendance"""
    
    # Get date from query parameter or use today
    date_str = request.args.get('date', format_date(date.today()))
    attendance_date = parse_date(date_str)
    
    if not attendance_date:
        attendance_date = date.today()
    
    admin = get_current_admin()
    
    # Handle POST request (save attendance changes)
    if request.method == 'POST':
        try:
            data = request.get_json()
            changes = data.get('changes', [])
            
            for change in changes:
                student_id = change.get('student_id')
                period = change.get('period')
                new_status = change.get('status')
                
                # Validate
                if not all([student_id, period, new_status]):
                    continue
                
                if new_status not in app.config['ATTENDANCE_STATUS']:
                    continue
                
                # Get or create attendance record
                record = Attendance.query.filter_by(
                    student_id=student_id,
                    date=attendance_date,
                    period=period
                ).first()
                
                old_status = record.status if record else 'unknown'
                
                if not record:
                    record = Attendance(
                        student_id=student_id,
                        date=attendance_date,
                        period=period
                    )
                    db.session.add(record)
                
                record.status = new_status
                record.recorded_by = admin.username
                
                # Log the change
                log_admin_action(
                    admin_id=admin.id,
                    action='edit_attendance',
                    entity_type='attendance',
                    entity_id=record.id,
                    old_value=old_status,
                    new_value=new_status,
                    details=f"Date: {attendance_date}, Period: {period}"
                )
            
            db.session.commit()
            return jsonify({'success': True, 'message': 'Attendance updated successfully'})
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500
    
    # GET request - display attendance grid only when all academic filters are chosen
    finalize_past_weeks_attendance()
    selected_school = request.args.get('school', '').strip()
    selected_department = request.args.get('department', '').strip()
    selected_class = request.args.get('class_name', '').strip()
    filters_complete = bool(selected_school and selected_department and selected_class)

    periods = get_all_periods()
    grid_data = []

    if filters_complete:
        students = (
            Student.query.filter_by(status='active')
            .filter(Student.school == selected_school)
            .filter(Student.department == selected_department)
            .filter(Student.class_name == selected_class)
            .order_by(Student.name)
            .all()
        )
        student_ids = {s.id for s in students}
        attendance_records = [
            r for r in Attendance.query.filter_by(date=attendance_date).all()
            if r.student_id in student_ids
        ]

        attendance_map = {}
        for record in attendance_records:
            if record.student_id not in attendance_map:
                attendance_map[record.student_id] = {}
            attendance_map[record.student_id][record.period] = {
                'status': record.status,
                'recorded_by': record.recorded_by,
                'updated_at': record.updated_at.isoformat()
            }

        default_period_status = 'absent' if is_past_week_working_day(attendance_date) else 'unknown'
        for student in students:
            row = {
                'student_id': student.id,
                'uid': student.uid,
                'name': student.name,
                'periods': []
            }

            for period in periods:
                record_info = attendance_map.get(student.id, {}).get(period['number'], {})
                status = record_info.get('status', default_period_status)
                if status == 'unknown' and default_period_status == 'absent':
                    status = 'absent'
                row['periods'].append({
                    'period': period['number'],
                    'status': status,
                    'editable': True
                })

            grid_data.append(row)

    day_subjects = get_class_day_subjects(selected_school, selected_department, selected_class, attendance_date) if filters_complete else {}

    return render_template(
        'admin_dashboard.html',
        date=attendance_date,
        grid_data=grid_data,
        periods=periods,
        admin=admin,
        status_options=app.config['ATTENDANCE_STATUS'],
        tnu_academics=TNU_ACADEMICS,
        selected_school=selected_school,
        selected_department=selected_department,
        selected_class=selected_class,
        filters_complete=filters_complete,
        day_subjects=day_subjects
    )


@app.route('/admin/reports', methods=['GET'])
@login_required
def admin_reports():
    """Admin reports - view and generate reports"""
    
    report_type = request.args.get('type', 'daily')
    date_str = request.args.get('date', format_date(date.today()))
    report_date = parse_date(date_str)
    
    if not report_date:
        report_date = date.today()
    
    admin = get_current_admin()
    
    if report_type == 'daily':
        # Daily summary report
        attendance_records = Attendance.query.filter_by(date=report_date).all()
        periods = get_all_periods()
        
        report_data = []
        for period in periods:
            period_records = [r for r in attendance_records if r.period == period['number']]
            report_data.append({
                'period': period['name'],
                'total_students': Student.query.filter_by(status='active').count(),
                'present': len([r for r in period_records if r.status == 'present']),
                'absent': len([r for r in period_records if r.status == 'absent']),
                'leave': len([r for r in period_records if r.status == 'leave']),
                'unknown': len([r for r in period_records if r.status == 'unknown'])
            })
        
        return render_template(
            'admin_reports.html',
            report_type='daily',
            report_date=report_date,
            report_data=report_data,
            admin=admin
        )
    
    elif report_type == 'student':
        # Student attendance summary
        uid = request.args.get('uid')
        student = Student.query.filter_by(uid=uid).first() if uid else None
        
        if not student and uid:
            return render_template('error.html', message='Student not found'), 404
        
        students = Student.query.filter_by(status='active').all() if not uid else [student]
        
        report_data = []
        for stud in students:
            records = Attendance.query.filter_by(student_id=stud.id).all()
            present = len([r for r in records if r.status == 'present'])
            total = len(records)
            percentage = calculate_attendance_percentage(present, total)
            
            report_data.append({
                'uid': stud.uid,
                'name': stud.name,
                'total': total,
                'present': present,
                'absent': len([r for r in records if r.status == 'absent']),
                'leave': len([r for r in records if r.status == 'leave']),
                'percentage': percentage
            })
        
        return render_template(
            'admin_reports.html',
            report_type='student',
            report_data=report_data,
            admin=admin
        )
    
    return render_template('error.html', message='Invalid report type'), 400


@app.route('/admin/import', methods=['GET', 'POST'])
@login_required
def bulk_import():
    """Bulk import attendance from Excel"""
    
    admin = get_current_admin()
    
    if request.method == 'POST':
        try:
            if 'file' not in request.files:
                return jsonify({'success': False, 'message': 'No file provided'}), 400
            
            file = request.files['file']
            
            if file.filename == '':
                return jsonify({'success': False, 'message': 'No file selected'}), 400
            
            if not file.filename.endswith(('.xlsx', '.xls', '.csv')):
                return jsonify({'success': False, 'message': 'Invalid file format'}), 400
            
            # Parse file
            try:
                if file.filename.endswith('.csv'):
                    df = pd.read_csv(file)
                else:
                    df = pd.read_excel(file)
            except Exception as e:
                return jsonify({'success': False, 'message': f'Error reading file: {str(e)}'}), 400
            
            # Validate and process
            required_columns = ['UID', 'Date']
            if not all(col in df.columns for col in required_columns):
                return jsonify({'success': False, 'message': f'Missing required columns: {required_columns}'}), 400
            
            imported_count = 0
            errors = []
            
            for idx, row in df.iterrows():
                try:
                    uid = str(row['UID']).strip()
                    import_date = parse_date(str(row['Date']).strip())
                    
                    if not import_date:
                        errors.append(f"Row {idx + 1}: Invalid date")
                        continue
                    
                    student = Student.query.filter_by(uid=uid).first()
                    if not student:
                        errors.append(f"Row {idx + 1}: Student UID {uid} not found")
                        continue
                    
                    # Import periods 1-6
                    for period in range(1, 7):
                        col_name = f'Period{period}'
                        if col_name in df.columns:
                            status = str(row.get(col_name, 'unknown')).lower().strip()
                            
                            if status not in app.config['ATTENDANCE_STATUS']:
                                status = 'unknown'
                            
                            record = Attendance.query.filter_by(
                                student_id=student.id,
                                date=import_date,
                                period=period
                            ).first()
                            
                            if not record:
                                record = Attendance(
                                    student_id=student.id,
                                    date=import_date,
                                    period=period,
                                    status=status,
                                    recorded_by=admin.username
                                )
                                db.session.add(record)
                            else:
                                old_status = record.status
                                record.status = status
                                record.recorded_by = admin.username
                                
                                log_admin_action(
                                    admin_id=admin.id,
                                    action='bulk_import_update',
                                    entity_type='attendance',
                                    entity_id=record.id,
                                    old_value=old_status,
                                    new_value=status
                                )
                    
                    imported_count += 1
                
                except Exception as e:
                    errors.append(f"Row {idx + 1}: {str(e)}")
            
            db.session.commit()
            
            log_admin_action(
                admin_id=admin.id,
                action='bulk_import',
                entity_type='attendance',
                details=f"Imported {imported_count} records"
            )
            
            return jsonify({
                'success': True,
                'message': f'Imported {imported_count} records',
                'errors': errors
            })
        
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500
    
    return render_template('admin_import.html', admin=admin)


@app.route('/admin/students', methods=['GET', 'POST'])
@login_required
def admin_students():
    """Admin Student Management & Multi-Photo Face Embedding Enrollment"""
    admin = get_current_admin()
    
    if request.method == 'POST':
        uid = request.form.get('uid', '').strip()
        name = request.form.get('name', '').strip()
        department = request.form.get('department', '').strip()
        class_name = request.form.get('class_name', '').strip()
        batch = request.form.get('batch', '').strip()
        course_duration = request.form.get('course_duration', '').strip()
        section = request.form.get('section', 'A').strip()
        email = request.form.get('email', '').strip() or None
        
        # Get uploaded face photos (1 to 5 photos: front, left, right, smiling, etc.)
        photos = request.files.getlist('photos')
        
        if not uid or not name:
            return jsonify({'success': False, 'message': 'Student UID and Name are required.'}), 400
            
        saved_paths = []
        upload_dir = os.path.join(app.root_path, 'static', 'uploads', secure_filename(uid))
        os.makedirs(upload_dir, exist_ok=True)
        
        for file in photos:
            if file and file.filename:
                fname = secure_filename(file.filename)
                fpath = os.path.join(upload_dir, fname)
                file.save(fpath)
                saved_paths.append(fpath)
                
        try:
            from enrollment.enroll_student import enroll_student
            student = enroll_student(
                app=app,
                uid=uid,
                name=name,
                department=department,
                class_name=class_name,
                batch=batch,
                course_duration=course_duration,
                section=section,
                email=email,
                image_paths=saved_paths if saved_paths else None
            )

            school = request.form.get('school', '').strip()
            portal_password = request.form.get('portal_password', '').strip()
            if student:
                if school:
                    student.school = school
                if portal_password:
                    student.set_password(portal_password)
                db.session.commit()
            
            log_admin_action(admin.id, 'register_student', 'student', student.id, new_value=f"{student.uid} - {student.name}")
            emb_count = len(student.face_embeddings) if student and hasattr(student, 'face_embeddings') and student.face_embeddings else (1 if student and student.embedding else 0)
            return jsonify({
                'success': True,
                'message': f'Student {name} ({uid}) registered successfully with {emb_count} face vector sample(s)!',
                'student': {
                    'uid': student.uid,
                    'name': student.name,
                    'department': student.department,
                    'class_name': student.class_name,
                    'batch': student.batch,
                    'course_duration': student.course_duration,
                    'section': student.section,
                    'embeddings_count': emb_count
                }
            })
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'Enrollment error: {str(e)}'}), 500
            
    # GET request - list all registered students (active & passed out)
    students = Student.query.order_by(Student.name).all()
    student_list = []
    for s in students:
        calc_status = s.calculate_status()
        student_list.append({
            'id': s.id,
            'uid': s.uid,
            'name': s.name,
            'school': getattr(s, 'school', '') or '',
            'department': getattr(s, 'department', '') or 'N/A',
            'class_name': getattr(s, 'class_name', '') or 'N/A',
            'batch': getattr(s, 'batch', '') or 'N/A',
            'course_duration': getattr(s, 'course_duration', '') or 'N/A',
            'section': getattr(s, 'section', '') or 'N/A',
            'email': s.email or 'N/A',
            'status': s.status,
            'calculated_status': calc_status,
            'is_passed_out': calc_status in ['graduated', 'passed out'],
            'has_embedding': s.embedding is not None,
            'embeddings_count': len(s.face_embeddings) if hasattr(s, 'face_embeddings') and s.face_embeddings else (1 if s.embedding else 0)
        })
        
    return render_template('admin_students.html', admin=admin, students=student_list, tnu_academics=TNU_ACADEMICS)


@app.route('/admin/students/delete/<int:student_id>', methods=['POST'])
@login_required
def delete_student(student_id):
    """Remove student record and face embeddings"""
    admin = get_current_admin()
    student = Student.query.get_or_404(student_id)
    
    try:
        uid = student.uid
        name = student.name
        db.session.delete(student)
        db.session.commit()
        
        log_admin_action(admin.id, 'delete_student', 'student', student_id, old_value=f"{uid} - {name}")
        return jsonify({'success': True, 'message': f'Student {name} ({uid}) has been removed.'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Delete error: {str(e)}'}), 500


@app.route('/admin/students/set-password/<int:student_id>', methods=['POST'])
@login_required
def set_student_password(student_id):
    """Set or reset a student's portal password."""
    admin = get_current_admin()
    student = Student.query.get_or_404(student_id)
    data = request.get_json(silent=True) or request.form
    password = (data.get('password') or '').strip()
    if len(password) < 4:
        return jsonify({'success': False, 'message': 'Password must be at least 4 characters.'}), 400
    student.set_password(password)
    db.session.commit()
    log_admin_action(admin.id, 'set_student_password', 'student', student.id, new_value=student.uid)
    return jsonify({'success': True, 'message': f'Portal password updated for {student.name} ({student.uid}).'})


@app.route('/admin/holidays', methods=['GET', 'POST'])
@login_required
def admin_holidays():
    """Admin Academic Holiday List Management"""
    admin = get_current_admin()
    if request.method == 'POST':
        date_str = request.form.get('date', '').strip()
        title = request.form.get('title', '').strip()
        holiday_date = parse_date(date_str)
        if not holiday_date or not title:
            return jsonify({'success': False, 'message': 'Valid date and holiday title are required.'}), 400

        existing = Holiday.query.filter_by(date=holiday_date).first()
        if existing:
            existing.title = title
        else:
            db.session.add(Holiday(date=holiday_date, title=title))
        db.session.commit()
        log_admin_action(admin.id, 'save_holiday', 'holiday', None, new_value=f"{holiday_date} - {title}")
        return jsonify({'success': True, 'message': f'Holiday "{title}" ({holiday_date}) saved.'})

    year = request.args.get('year', type=int) or date.today().year
    holidays = Holiday.query.filter(
        db.extract('year', Holiday.date) == year
    ).order_by(Holiday.date.asc()).all()
    return render_template('admin_holidays.html', admin=admin, holidays=holidays, selected_year=year)


@app.route('/admin/holidays/delete/<int:holiday_id>', methods=['POST'])
@login_required
def delete_holiday(holiday_id):
    """Delete an academic holiday"""
    admin = get_current_admin()
    holiday = Holiday.query.get_or_404(holiday_id)
    title = holiday.title
    db.session.delete(holiday)
    db.session.commit()
    log_admin_action(admin.id, 'delete_holiday', 'holiday', holiday_id, old_value=title)
    return jsonify({'success': True, 'message': f'Holiday "{title}" deleted.'})


@app.route('/api/student/lookup/<uid>')
def student_lookup(uid):
    """Lookup student name by UID for Student Portal auto-fill"""
    student = Student.query.filter_by(uid=uid.strip()).first()
    if not student:
        return jsonify({'found': False})
    return jsonify({
        'found': True,
        'uid': student.uid,
        'name': student.name,
        'has_password': bool(student.password_hash)
    })


@app.route('/student/login', methods=['GET', 'POST'])
def student_login():
    """Student Portal login using UID and admin-assigned password"""
    if session.get('student_id'):
        return redirect(url_for('student_portal'))

    error = None
    uid_val = ''
    if request.method == 'POST':
        uid_val = request.form.get('uid', '').strip()
        password = request.form.get('password', '')
        student = Student.query.filter_by(uid=uid_val).first()
        if not student:
            error = 'Student ID not found in database.'
        elif not student.password_hash:
            error = 'No portal password set for this student yet. Please contact Admin.'
        elif not student.check_password(password):
            error = 'Incorrect password.'
        else:
            session['student_id'] = student.id
            session['student_uid'] = student.uid
            return redirect(url_for('student_portal'))

    return render_template('student_login.html', error=error, uid_val=uid_val)


@app.route('/student/logout')
def student_logout():
    """Logout from Student Portal"""
    session.pop('student_id', None)
    session.pop('student_uid', None)
    return redirect(url_for('student_login'))


@app.route('/student/portal')
def student_portal():
    """Student Portal: Attendance Percentage, 12-Month Academic Calendar, and Holiday List"""
    student_id = session.get('student_id')
    if not student_id:
        return redirect(url_for('student_login'))

    student = Student.query.get(student_id)
    if not student:
        session.pop('student_id', None)
        return redirect(url_for('student_login'))

    import calendar as pycal
    finalize_past_weeks_attendance()
    year = request.args.get('year', type=int) or date.today().year

    # Fetch holidays for the selected year
    holidays = Holiday.query.filter(
        db.extract('year', Holiday.date) == year
    ).order_by(Holiday.date.asc()).all()
    holiday_map = {h.date: h.title for h in holidays}

    # Fetch student's attendance for the selected year
    records = Attendance.query.filter(
        Attendance.student_id == student.id,
        db.extract('year', Attendance.date) == year
    ).all()

    day_status = {}
    for r in records:
        cur = day_status.get(r.date)
        if r.status == 'present':
            day_status[r.date] = 'present'
        elif r.status == 'late' and cur != 'present':
            day_status[r.date] = 'present'
        elif r.status == 'absent' and cur is None:
            day_status[r.date] = 'absent'

    # Convert past completed weeks' unrecorded working days (after Sunday end) to absent
    last_sunday = get_last_completed_sunday()
    enrolled_start = student.created_at.date() if student.created_at else date(year, 1, 1)
    scan_start = max(date(year, 1, 1), enrolled_start)
    scan_end = min(date(year, 12, 31), last_sunday)
    cur_d = scan_start
    while cur_d <= scan_end:
        if cur_d.weekday() != 6 and cur_d not in holiday_map and cur_d not in day_status:
            day_status[cur_d] = 'absent'
        cur_d += timedelta(days=1)

    present_days = sum(1 for v in day_status.values() if v == 'present')
    absent_days = sum(1 for v in day_status.values() if v == 'absent')
    total_marked = present_days + absent_days
    attendance_pct = round((present_days / total_marked) * 100, 1) if total_marked > 0 else 0.0

    # Build 12-month calendar data (Sunday-first like reference calendar)
    cal_obj = pycal.Calendar(firstweekday=6)  # 6 = Sunday
    months = []
    holidays_by_month = {}
    for h in holidays:
        holidays_by_month.setdefault(h.date.month, []).append(h)

    for m in range(1, 13):
        weeks = []
        for week in cal_obj.monthdatescalendar(year, m):
            w_cells = []
            for d in week:
                if d.month != m:
                    w_cells.append({'day': None})
                else:
                    is_sun = (d.weekday() == 6)
                    hol_title = holiday_map.get(d)
                    st = day_status.get(d)  # 'present', 'absent', or None
                    w_cells.append({
                        'day': d.day,
                        'date_str': d.isoformat(),
                        'status': st,
                        'is_sunday': is_sun,
                        'holiday': hol_title,
                        'is_today': (d == date.today())
                    })
            weeks.append(w_cells)
        months.append({
            'num': f"{m:02d}",
            'month_idx': m,
            'name': pycal.month_name[m].upper(),
            'weeks': weeks,
            'holidays': holidays_by_month.get(m, [])
        })

    return render_template(
        'student_portal.html',
        student=student,
        year=year,
        present_days=present_days,
        absent_days=absent_days,
        total_marked=total_marked,
        attendance_pct=attendance_pct,
        months=months,
        holidays=holidays
    )


@app.route('/admin/routine', methods=['GET', 'POST'])
@login_required
def admin_routine():
    """Admin Routine / Class Schedule Slot Management"""
    admin = get_current_admin()
    
    if request.method == 'POST':
        try:
            slot_id = request.form.get('slot_id')
            period_number = int(request.form.get('period_number'))
            name = request.form.get('name', '').strip()
            start_time = request.form.get('start_time', '').strip()
            end_time = request.form.get('end_time', '').strip()
            is_recess = request.form.get('is_recess') == 'true' or request.form.get('is_recess') == '1' or request.form.get('is_recess') == 'on'
            
            if not name or not start_time or not end_time:
                return jsonify({'success': False, 'message': 'Slot name, start time, and end time are required.'}), 400
                
            if slot_id:
                slot = RoutineSlot.query.get(int(slot_id))
                if slot:
                    slot.period_number = period_number
                    slot.name = name
                    slot.start_time = start_time
                    slot.end_time = end_time
                    slot.is_recess = is_recess
                    msg = f"Routine slot '{name}' updated successfully."
            else:
                existing = RoutineSlot.query.filter_by(period_number=period_number).first()
                if existing:
                    return jsonify({'success': False, 'message': f'Period number {period_number} already exists.'}), 400
                slot = RoutineSlot(
                    period_number=period_number,
                    name=name,
                    start_time=start_time,
                    end_time=end_time,
                    is_recess=is_recess
                )
                db.session.add(slot)
                msg = f"Routine slot '{name}' created successfully."
                
            db.session.commit()
            log_admin_action(admin.id, 'update_routine', 'routine_slot', slot.id if slot else None, new_value=f"Period {period_number}: {name} ({start_time}-{end_time})")
            return jsonify({'success': True, 'message': msg})
        except Exception as e:
            db.session.rollback()
            return jsonify({'success': False, 'message': f'Routine update error: {str(e)}'}), 500

    slots = RoutineSlot.query.order_by(RoutineSlot.period_number).all()
    slot_list = [{
        'id': s.id,
        'period_number': s.period_number,
        'name': s.name,
        'start_time': s.start_time,
        'end_time': s.end_time,
        'is_recess': s.is_recess
    } for s in slots]
    
    return render_template('admin_routine.html', admin=admin, slots=slot_list, tnu_academics=TNU_ACADEMICS)


@app.route('/api/routines', methods=['GET'])
def api_get_routines():
    """Return weekly Mon-Sat routine for a given TNU school, department, class, and semester."""
    school = request.args.get('school', '').strip()
    department = request.args.get('department', '').strip()
    class_name = request.args.get('class_name', '').strip()
    semester = request.args.get('semester', type=int) or 1
    if not (school and department and class_name):
        return jsonify({'success': False, 'message': 'school, department, and class_name are required.'}), 400

    rows = ClassRoutine.query.filter_by(
        school=school,
        department=department,
        class_name=class_name,
        semester=semester
    ).all()

    if rows:
        grid = {d: [{'period': p, 'subject': '-', 'is_practical': False} for p in range(1, 7)] for d in DAYS}
        for r in rows:
            if r.day_of_week in grid and 1 <= r.period_number <= 6:
                grid[r.day_of_week][r.period_number - 1] = {
                    'period': r.period_number,
                    'subject': r.subject,
                    'is_practical': r.is_practical
                }
        return jsonify({'success': True, 'source': 'database', 'semester': semester, 'session': 'June-December', 'routine': grid})

    default_grid = get_default_weekly_routine(school, department, class_name, semester)
    return jsonify({'success': True, 'source': 'default', 'semester': semester, 'session': 'June-December', 'routine': default_grid})


@app.route('/admin/routines/save', methods=['POST'])
@login_required
def save_class_routine():
    """Save or update weekly class routine for a TNU school/department/class/semester."""
    admin = get_current_admin()
    data = request.get_json(silent=True) or {}
    school = (data.get('school') or '').strip()
    department = (data.get('department') or '').strip()
    class_name = (data.get('class_name') or '').strip()
    semester = int(data.get('semester') or 1)
    session_name = (data.get('session') or 'June-December').strip()
    routine = data.get('routine') or {}

    if not (school and department and class_name and routine):
        return jsonify({'success': False, 'message': 'Missing required routine fields.'}), 400

    try:
        for day, slots in routine.items():
            if day not in DAYS:
                continue
            for item in slots:
                p_num = int(item.get('period'))
                subj = (item.get('subject') or '-').strip() or '-'
                is_prac = bool(item.get('is_practical', False))
                rec = ClassRoutine.query.filter_by(
                    school=school, department=department, class_name=class_name,
                    semester=semester, day_of_week=day, period_number=p_num
                ).first()
                if rec:
                    rec.subject = subj
                    rec.is_practical = is_prac
                    rec.session = session_name
                else:
                    db.session.add(ClassRoutine(
                        school=school, department=department, class_name=class_name,
                        semester=semester, session=session_name,
                        day_of_week=day, period_number=p_num,
                        subject=subj, is_practical=is_prac
                    ))
        db.session.commit()
        log_admin_action(admin.id, 'save_class_routine', 'class_routine', None, new_value=f"{school} | {class_name} | Sem {semester}")
        return jsonify({'success': True, 'message': f'Saved {session_name} Sem {semester} routine for {class_name}!'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500


@app.route('/admin/routine/delete/<int:slot_id>', methods=['POST'])
@login_required
def delete_routine_slot(slot_id):
    """Delete a routine slot"""
    admin = get_current_admin()
    slot = RoutineSlot.query.get_or_404(slot_id)
    try:
        name = slot.name
        period = slot.period_number
        db.session.delete(slot)
        db.session.commit()
        log_admin_action(admin.id, 'delete_routine_slot', 'routine_slot', slot_id, old_value=f"Period {period}: {name}")
        return jsonify({'success': True, 'message': f'Routine slot {name} deleted.'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'Error deleting slot: {str(e)}'}), 500



@app.route('/admin/export', methods=['GET'])
@login_required
def bulk_export():
    """Bulk export attendance to Excel"""
    
    try:
        start_date_str = request.args.get('start_date')
        end_date_str = request.args.get('end_date')
        uid = request.args.get('uid')
        
        # Parse dates
        start_date = parse_date(start_date_str) if start_date_str else date.today() - pd.Timedelta(days=30)
        end_date = parse_date(end_date_str) if end_date_str else date.today()
        
        # Build query
        query = Attendance.query.filter(
            Attendance.date >= start_date,
            Attendance.date <= end_date
        )
        
        if uid:
            student = Student.query.filter_by(uid=uid).first()
            if student:
                query = query.filter(Attendance.student_id == student.id)
        
        records = query.all()
        
        # Prepare data for export
        export_data = []
        for record in records:
            export_data.append({
                'Date': record.date,
                'UID': record.student.uid,
                'Name': record.student.name,
                'Period': record.period,
                'Status': record.status,
                'Recorded By': record.recorded_by,
                'Updated At': record.updated_at
            })
        
        df = pd.DataFrame(export_data)
        
        # Create Excel file in memory
        output = BytesIO()
        with pd.ExcelWriter(output, engine='openpyxl') as writer:
            df.to_excel(writer, sheet_name='Attendance', index=False)
        
        output.seek(0)
        
        return send_file(
            output,
            mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
            as_attachment=True,
            download_name=f'attendance_export_{date.today()}.xlsx'
        )
    
    except Exception as e:
        return jsonify({'success': False, 'message': f'Error: {str(e)}'}), 500


# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def get_status_color(status):
    """Get color for status"""
    colors = {
        'present': '#28a745',   # Green
        'absent': '#dc3545',    # Red
        'leave': '#ffc107',     # Yellow
        'unknown': '#6c757d'    # Gray
    }
    return colors.get(status, '#6c757d')


def calculate_daily_summary(records, total_students):
    """Calculate daily attendance summary"""
    return {
        'total_students': total_students,
        'present': len([r for r in records if r.status == 'present']),
        'absent': len([r for r in records if r.status == 'absent']),
        'leave': len([r for r in records if r.status == 'leave']),
        'unknown': len([r for r in records if r.status == 'unknown'])
    }


# ============================================================================
# ERROR HANDLERS
# ============================================================================

@app.errorhandler(404)
def not_found(error):
    return render_template('error.html', message='Page not found'), 404


@app.errorhandler(500)
def internal_error(error):
    db.session.rollback()
    return render_template('error.html', message='Internal server error'), 500


# ============================================================================
# CLI COMMANDS
# ============================================================================

@app.cli.command()
def create_admin():
    """Create an admin user from command line"""
    import getpass
    
    username = input("Enter admin username: ").strip()
    email = input("Enter admin email (optional): ").strip() or None
    password = getpass.getpass("Enter admin password: ")
    password_confirm = getpass.getpass("Confirm password: ")
    
    if password != password_confirm:
        print("Passwords do not match!")
        return
    
    admin, message = create_admin_user(username, password, email)
    print(message)


@app.cli.command()
def init_students():
    """Initialize & enroll students from face datas directory using InsightFace deep vectors"""
    from enrollment.enroll_student import enroll_from_directory
    try:
        count = enroll_from_directory(app, 'face datas')
        print(f"[App] Initialized & enrolled {count} students into database.")
    except Exception as e:
        db.session.rollback()
        print(f"Error initializing students: {str(e)}")


@app.route('/admin/hod-emails', methods=['GET', 'POST'])
@login_required
def admin_hod_emails():
    """Admin HOD Email Assignment & Weekly Report Center"""
    admin = get_current_admin()
    if request.method == 'POST':
        sch = request.form.get('school', '').strip()
        dept = request.form.get('department', '').strip()
        cls = request.form.get('class_name', '').strip()
        hod_name = request.form.get('hod_name', '').strip()
        hod_email = request.form.get('hod_email', '').strip()
        if not (sch and dept and cls and hod_email):
            return jsonify({'success': False, 'message': 'School, Department, Class, and HOD Email are required.'}), 400

        existing = HodEmail.query.filter_by(school=sch, department=dept, class_name=cls).first()
        if existing:
            existing.hod_name = hod_name
            existing.hod_email = hod_email
        else:
            db.session.add(HodEmail(school=sch, department=dept, class_name=cls, hod_name=hod_name, hod_email=hod_email))
        db.session.commit()
        log_admin_action(admin.id, 'save_hod_email', 'hod_email', None, new_value=f"{cls} -> {hod_email}")
        return jsonify({'success': True, 'message': f'HOD email ({hod_email}) saved for {cls}.'})

    settings = get_or_create_email_settings()
    hod_list = HodEmail.query.order_by(HodEmail.school, HodEmail.department, HodEmail.class_name).all()
    return render_template('admin_hod_emails.html', admin=admin, settings=settings, hod_list=hod_list, tnu_academics=TNU_ACADEMICS)


@app.route('/admin/hod-emails/delete/<int:hod_id>', methods=['POST'])
@login_required
def delete_hod_email(hod_id):
    admin = get_current_admin()
    rec = HodEmail.query.get_or_404(hod_id)
    db.session.delete(rec)
    db.session.commit()
    log_admin_action(admin.id, 'delete_hod_email', 'hod_email', hod_id)
    return jsonify({'success': True, 'message': 'HOD email removed.'})


@app.route('/admin/email-settings', methods=['POST'])
@login_required
def save_email_settings():
    admin = get_current_admin()
    cfg = get_or_create_email_settings()
    cfg.smtp_server = request.form.get('smtp_server', 'smtp.gmail.com').strip()
    cfg.smtp_port = int(request.form.get('smtp_port', 587))
    cfg.smtp_username = request.form.get('smtp_username', '').strip()
    pwd = request.form.get('smtp_password', '')
    if pwd:
        cfg.smtp_password = pwd
    cfg.default_hod_email = request.form.get('default_hod_email', 'redranger4004@gmail.com').strip() or 'redranger4004@gmail.com'
    cfg.enable_alerts = request.form.get('enable_alerts') == 'on'
    db.session.commit()
    log_admin_action(admin.id, 'save_email_settings', 'email_settings', cfg.id)
    return jsonify({'success': True, 'message': 'SMTP & automation settings saved!'})


@app.route('/admin/reports/send-weekly', methods=['POST'])
@login_required
def trigger_weekly_reports():
    results = send_weekly_hod_reports(app)
    if not results:
        return jsonify({'success': False, 'message': 'No active student classes found.'})
    ok_count = sum(1 for r in results if r['success'])
    if ok_count == len(results):
        return jsonify({'success': True, 'message': f'Successfully sent {ok_count} weekly report(s)!'})
    errs = "; ".join(f"{r['class']}: {r['message']}" for r in results if not r['success'])
    return jsonify({'success': False, 'message': f'Sent {ok_count}/{len(results)}. Note: {errs}'})


@app.route('/admin/reports/weekly-download')
@login_required
def download_weekly_report():
    fmt = request.args.get('fmt', 'xlsx')
    today = date.today()
    week_end = today if today.weekday() == 6 else (today + timedelta(days=(6 - today.weekday())))
    week_start = week_end - timedelta(days=6)

    stu = Student.query.filter_by(status='active').first()
    sch = (stu.school if stu else None) or 'School of Technology'
    dept = (stu.department if stu else None) or 'Computer Science & Engineering'
    cls = (stu.class_name if stu else None) or 'B.Tech in CSE (Artificial Intelligence and Machine Learning)'

    xlsx_bytes, csv_bytes, _ = build_weekly_class_reports(app, sch, dept, cls, week_start, week_end)
    if fmt == 'csv':
        return send_file(BytesIO(csv_bytes), mimetype='text/csv', as_attachment=True, download_name=f'weekly_report_{week_end.isoformat()}.csv')
    return send_file(
        BytesIO(xlsx_bytes),
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=f'weekly_report_{week_end.isoformat()}.xlsx'
    )


@app.route('/admin/rag', methods=['GET'])
@login_required
def admin_rag():
    """Admin-only OCR Document Ingestion & Security-Hardened RAG Assistant"""
    admin = get_current_admin()
    docs = KnowledgeDocument.query.order_by(KnowledgeDocument.created_at.desc()).all()
    return render_template('admin_rag.html', admin=admin, docs=docs, tnu_academics=TNU_ACADEMICS)


@app.route('/admin/rag/chat', methods=['GET'])
@login_required
def admin_rag_chat():
    """Dedicated Admin-only RAG Chat Page"""
    admin = get_current_admin()
    return render_template('admin_rag_chat.html', admin=admin)


@app.route('/admin/rag/upload', methods=['POST'])
@login_required
def admin_rag_upload():
    """Upload Policy, Holiday List, User Guide, or Class Routine (OCR/CSV/PDF) and auto-update DB."""
    admin = get_current_admin()
    category = (request.form.get('category') or '').strip()
    if category not in ('policy', 'holiday', 'user_guide', 'routine'):
        return jsonify({'success': False, 'message': 'Invalid document category.'}), 400

    file = request.files.get('file')
    if not file:
        return jsonify({'success': False, 'message': 'No file uploaded.'}), 400

    raw_bytes = file.read()
    ok, safe_name, ext_or_err = validate_upload(file.filename, raw_bytes)
    if not ok:
        return jsonify({'success': False, 'message': ext_or_err}), 400

    try:
        text, df, ocr_boxes = extract_document_text(ext_or_err, raw_bytes)
        if not (text or '').strip():
            return jsonify({'success': False, 'message': 'No readable text could be extracted from this file.'}), 400

        school = (request.form.get('school') or '').strip() or None
        department = (request.form.get('department') or '').strip() or None
        class_name = (request.form.get('class_name') or '').strip() or None
        semester = request.form.get('semester', type=int)
        title = (request.form.get('title') or '').strip() or f"{category.title()}: {safe_name}"

        extra_msg = ""
        if category == 'routine':
            if not (school and department and class_name and semester):
                return jsonify({'success': False, 'message': 'Select School, Department, Class, and Semester for routine upload.'}), 400
            title = f"Routine - {class_name} (Sem {semester})"
            updated_cells = parse_and_update_routine(school, department, class_name, semester, ext_or_err, text, df, ocr_boxes)
            extra_msg = f" Updated {updated_cells} routine period slot(s) in database."
        elif category == 'holiday':
            hol_count = parse_and_update_holidays(text, df)
            extra_msg = f" Upserted {hol_count} holiday(s) into Academic Calendar."

        doc = index_knowledge_document(
            category=category,
            title=title,
            filename=safe_name,
            content_text=text,
            uploaded_by=admin.username,
            school=school,
            department=department,
            class_name=class_name,
            semester=semester,
        )
        log_admin_action(admin.id, 'rag_upload', 'knowledge_document', doc.id, new_value=f"{category}: {safe_name}")
        return jsonify({'success': True, 'message': f'Indexed "{title}" ({len(doc.chunks)} chunks).{extra_msg}'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': f'OCR/Extraction error: {str(e)}'}), 500


@app.route('/admin/rag/ask', methods=['POST'])
@login_required
def admin_rag_ask():
    """Admin-only grounded RAG Q&A endpoint with prompt-injection & exfiltration blocking."""
    admin = get_current_admin()
    data = request.get_json(silent=True) or {}
    query = (data.get('query') or '').strip()
    category = (data.get('category') or 'all').strip()

    result = answer_admin_rag_query(query, category=category)
    log_admin_action(
        admin.id,
        'rag_query_blocked' if result.get('blocked') else 'rag_query',
        'knowledge_base',
        None,
        new_value=query[:180],
    )
    return jsonify(result)


@app.route('/admin/rag/delete/<int:doc_id>', methods=['POST'])
@login_required
def admin_rag_delete(doc_id):
    admin = get_current_admin()
    doc = KnowledgeDocument.query.get_or_404(doc_id)
    title = doc.title
    db.session.delete(doc)
    db.session.commit()
    log_admin_action(admin.id, 'rag_delete', 'knowledge_document', doc_id, old_value=title)
    return jsonify({'success': True, 'message': f'Deleted "{title}".'})



if __name__ == '__main__':
    app.run(debug=True, use_reloader=False)
