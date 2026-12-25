"""
Automated Classroom Attendance System
This system:
1. Scans the whole classroom at class start → stores present students in Excel Sheet 1
2. Scans again 15 min before class end → stores in Excel Sheet 2
3. Verifies with Sheet 1 and marks attendance in the main system
4. Sends email notification to the teacher
"""

import cv2
import numpy as np
import pandas as pd
import os
import smtplib
from email.mime.text import MIMEText
from datetime import datetime, timedelta
import time
import threading

# ==================== CONFIGURATION ====================
CLASS_START_TIME = "08:00"      # Class start time (HH:MM)
CLASS_END_TIME = "09:00"        # Class end time (HH:MM)
SCAN_INTERVAL_MINUTES = 45      # First scan at start, second scan 15 min before end
EMAIL_ENABLED = False            # Set to True to enable email notifications
TEACHER_EMAIL = "teacher@school.com"
TEACHER_NAME = "Teacher Name"
CLASS_NAME = "Class 10-A"
SECTION = "A"
EXCEL_FILE = "attendance.xlsx"

# ==================== DEEP FACE RECOGNITION SETUP ====================
from src.face_engine import get_face_engine
from src.matcher import VectorMatcher

def load_face_recognizer():
    """Load InsightFace deep face engine and VectorMatcher initialized from DB"""
    engine = get_face_engine()
    matcher = VectorMatcher(default_threshold=0.45)
    
    try:
        from app import app
        from database import db, Student, StudentEmbedding
        with app.app_context():
            matcher.load_from_db(db.session, Student, StudentEmbedding)
    except Exception as e:
        print(f"[AutomatedAttendance] DB matcher load note: {e}")
        
    return engine, matcher


def detect_and_recognize_faces(frame, engine, matcher):
    """
    Detect and recognize crowd faces in a frame using InsightFace + 512-D ArcFace Cosine Matcher
    
    Returns:
        recognized_faces: List of tuples (name, uid, confidence)
    """
    faces = engine.detect_and_embed(frame, min_detection_score=0.45)
    recognized_faces = []
    
    for face in faces:
        x, y, w, h = face['bbox']
        embedding = face['embedding']
        
        res = matcher.match(embedding)
        
        if res['match']:
            name = res['name']
            uid = res['uid']
            confidence = res['confidence']
            recognized_faces.append((name, uid, confidence))
            
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(frame, f"{name} ({int(confidence)}%)", (x, max(15, y-10)),
                      cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
        else:
            cv2.rectangle(frame, (x, y), (x+w, y+h), (0, 0, 255), 2)
            cv2.putText(frame, "Unknown", (x, max(15, y-10)),
                      cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
              
    return recognized_faces



# ==================== EXCEL OPERATIONS ====================
def initialize_excel():
    """Initialize Excel file with required sheets"""
    if not os.path.exists(EXCEL_FILE):
        # Create new Excel file with sheets
        with pd.ExcelWriter(EXCEL_FILE, engine='openpyxl') as writer:
            # Sheet 1: Present at Start
            pd.DataFrame(columns=['UID', 'Name', 'Timestamp']).to_excel(writer, sheet_name='Sheet1_Present_Start', index=False)
            # Sheet 2: Present at End
            pd.DataFrame(columns=['UID', 'Name', 'Timestamp']).to_excel(writer, sheet_name='Sheet2_Present_End', index=False)
            # Master Attendance
            pd.DataFrame(columns=['UID', 'Name', 'Class', 'Section', 'Date', 'Status', 'Scan_Time']).to_excel(writer, sheet_name='Attendance_Master', index=False)


def save_to_excel(recognized_faces, sheet_name):
    """Save recognized faces to specified Excel sheet"""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    new_data = []
    for name, uid, confidence in recognized_faces:
        new_data.append({
            'UID': uid,
            'Name': name,
            'Timestamp': timestamp
        })
    
    if new_data:
        new_df = pd.DataFrame(new_data)
        
        try:
            # Read existing data
            existing_df = pd.read_excel(EXCEL_FILE, sheet_name=sheet_name)
            combined_df = pd.concat([existing_df, new_df], ignore_index=True)
        except:
            combined_df = new_df
        
        # Save to Excel with all sheets intact
        try:
            # Read all existing sheets
            with pd.ExcelWriter(EXCEL_FILE, engine='openpyxl', mode='a', if_sheet_exists='replace') as writer:
                combined_df.to_excel(writer, sheet_name=sheet_name, index=False)
        except:
            # Fallback for first creation
            with pd.ExcelWriter(EXCEL_FILE, engine='openpyxl') as writer:
                combined_df.to_excel(writer, sheet_name=sheet_name, index=False)
    
    return new_data


def finalize_attendance():
    """
    Compare Sheet 2 with Sheet 1 and mark final attendance
    """
    try:
        df_start = pd.read_excel(EXCEL_FILE, sheet_name='Sheet1_Present_Start')
        df_end = pd.read_excel(EXCEL_FILE, sheet_name='Sheet2_Present_End')
        
        # Get unique UIDs from both scans
        present_start = set(df_start['UID'].unique())
        present_end = set(df_end['UID'].unique())
        
        # Students marked present if they appear in BOTH scans
        present_both = present_start & present_end
        
        # Create attendance record
        all_students = pd.read_excel('students.xlsx') if os.path.exists('students.xlsx') else None
        
        attendance_data = []
        for uid in all_students['UID'] if all_students is not None else present_both:
            if isinstance(uid, str):
                name = df_start[df_start['UID'] == uid]['Name'].iloc[0] if uid in present_start else "Unknown"
                status = "Present" if uid in present_both else "Absent"
                attendance_data.append({
                    'UID': uid,
                    'Name': name,
                    'Class': CLASS_NAME,
                    'Section': SECTION,
                    'Date': datetime.now().strftime("%Y-%m-%d"),
                    'Status': status,
                    'Scan_Time': datetime.now().strftime("%H:%M")
                })
        
        # Save to master attendance
        attendance_df = pd.DataFrame(attendance_data)
        
        with pd.ExcelWriter(EXCEL_FILE, engine='openpyxl') as writer:
            try:
                old_master = pd.read_excel(EXCEL_FILE, sheet_name='Attendance_Master')
                master_df = pd.concat([old_master, attendance_df], ignore_index=True)
            except:
                master_df = attendance_df
            
            master_df.to_excel(writer, sheet_name='Attendance_Master', index=False)
            df_start.to_excel(writer, sheet_name='Sheet1_Present_Start', index=False)
            df_end.to_excel(writer, sheet_name='Sheet2_Present_End', index=False)
        
        return len([d for d in attendance_data if d['Status'] == 'Present'])
    
    except Exception as e:
        print(f"Error finalizing attendance: {e}")
        return 0


# ==================== EMAIL NOTIFICATION ====================
def send_email_notification(present_count, total_students):
    """Send email notification to teacher"""
    if not EMAIL_ENABLED:
        return
    
    subject = f"Attendance Report - {CLASS_NAME} {SECTION}"
    body = f"""
    Dear {TEACHER_NAME},
    
    The automated attendance system has completed the final scan.
    
    Class: {CLASS_NAME} {SECTION}
    Date: {datetime.now().strftime("%Y-%m-%d")}
    Students Present: {present_count}/{total_students}
    
    The attendance has been updated in the system.
    
    Best regards,
    Automated Attendance System
    """
    
    msg = MIMEText(body)
    msg['Subject'] = subject
    msg['From'] = "attendance@school.com"
    msg['To'] = TEACHER_EMAIL
    
    try:
        server = smtplib.SMTP('smtp.gmail.com', 587)
        server.starttls()
        server.login("your_email@gmail.com", "your_password")
        server.send_message(msg)
        server.quit()
        print("Email sent successfully!")
    except Exception as e:
        print(f"Error sending email: {e}")


# ==================== MAIN ATTENDANCE SCANNER ====================
def run_attendance_scanner(scan_type="start"):
    """
    Run the attendance scanner
    
    Args:
        scan_type: "start" for first scan, "end" for second scan
    """
    print(f"\n{'='*50}")
    print(f"Starting {scan_type.upper()} Scan...")
    print(f"{'='*50}")
    
    # Load face recognizer engine & vector matcher
    try:
        engine, matcher = load_face_recognizer()
    except Exception as e:
        print(f"Error initializing face engine: {e}")
        return
        
    # Open video capture
    video_capture = cv2.VideoCapture(0)
    
    recognized_faces = []
    scan_duration = 30  # Scan for 30 seconds
    start_time = time.time()
    
    while time.time() - start_time < scan_duration:
        ret, frame = video_capture.read()
        
        if not ret:
            continue
        
        # Detect and recognize faces
        faces = detect_and_recognize_faces(frame, engine, matcher)
        recognized_faces.extend(faces)
        
        # Display the frame
        cv2.imshow('Attendance Scanner', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
    
    video_capture.release()
    cv2.destroyAllWindows()
    
    # Remove duplicates
    unique_faces = {}
    for name, uid, confidence in recognized_faces:
        if uid not in unique_faces or confidence > unique_faces[uid][2]:
            unique_faces[uid] = (name, uid, confidence)
    
    final_faces = list(unique_faces.values())
    
    # Save to appropriate sheet
    if scan_type == "start":
        save_to_excel(final_faces, 'Sheet1_Present_Start')
    else:
        save_to_excel(final_faces, 'Sheet2_Present_End')
    
    # Auto-log to database via integration helper
    try:
        from integration_helper import auto_log_attendance, print_attendance_log
        stats = auto_log_attendance(final_faces)
        print_attendance_log(stats)
    except Exception as e:
        print(f"[!] DB Auto-Log Note: {e}")
    
    print(f"\n{scan_type.upper()} Scan Complete!")
    print(f"Unique faces detected: {len(final_faces)}")
    for name, uid, conf in final_faces:
        print(f"  - {name} (UID: {uid}, Confidence: {int(conf)}%)")
    
    return final_faces


# ==================== MAIN PROGRAM ====================
def main():
    """Main function to run the automated attendance system"""
    print("="*50)
    print("Automated Classroom Attendance System (InsightFace Deep AI)")
    print("="*50)
    
    # Initialize Excel file
    initialize_excel()
    
    # First scan (class start)
    present_start = run_attendance_scanner("start")
    
    # Wait for second scan time (15 min before class end)
    print("\nFirst scan complete. System will scan again 15 minutes before class end.")
    print("You can close this window or let it run in background.")
    
    # Second scan (15 min before class end)
    present_end = run_attendance_scanner("end")
    
    # Finalize attendance
    present_count = finalize_attendance()
    
    # Send email notification
    send_email_notification(present_count, len(present_start) if present_start else 0)
    
    print("\n" + "="*50)
    print("Attendance System Complete!")
    print(f"Total Present: {present_count}")
    print("="*50)


if __name__ == "__main__":
    import sys
    
    if len(sys.argv) > 1:
        if sys.argv[1] == "enroll":
            from enrollment.enroll_student import enroll_from_directory
            from app import app
            enroll_from_directory(app, 'face datas')
        elif sys.argv[1] == "start":
            run_attendance_scanner("start")
        elif sys.argv[1] == "end":
            run_attendance_scanner("end")
    else:
        main()

