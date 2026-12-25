"""
Integration Helper for Facial Recognition System

This module provides integration functions to connect your existing
automated_attendance.py facial recognition system with the Flask
attendance management dashboard.

Usage in automated_attendance.py:
    from integration_helper import auto_log_attendance
    
    # After recognizing faces...
    recognized_faces = [(name, uid, confidence), ...]
    auto_log_attendance(recognized_faces, period=None)
"""

import os
import sys
from datetime import datetime, date
from typing import List, Tuple, Optional

# Add current directory to path to import app modules
sys.path.insert(0, os.path.dirname(__file__))

from app import app
from database import db, Student, Attendance
from utils import get_closest_period, get_period_from_time


def auto_log_attendance(
    recognized_faces: List[Tuple[str, str, float]],
    period: Optional[int] = None,
    record_by: str = 'system'
) -> dict:
    """
    Automatically log recognized faces to the attendance database.
    
    Args:
        recognized_faces: List of tuples (name, uid, confidence)
        period: Period number (1-6). If None, auto-detected from current time
        record_by: Who recorded this (default: 'system' for facial recognition)
    
    Returns:
        Dictionary with statistics: {
            'total_recognized': int,
            'recorded': int,
            'failed': int,
            'period': int,
            'timestamp': datetime,
            'errors': List[str]
        }
    
    Example:
        >>> faces = [
        ...     ('John Doe', 'TNU2023053100002', 45.2),
        ...     ('Jane Smith', 'TNU2023053100024', 38.5)
        ... ]
        >>> result = auto_log_attendance(faces)
        >>> print(f"Recorded {result['recorded']} out of {result['total_recognized']}")
    """
    
    stats = {
        'total_recognized': len(recognized_faces),
        'recorded': 0,
        'failed': 0,
        'period': period,
        'timestamp': datetime.now(),
        'errors': []
    }
    
    # Auto-detect period if not provided
    if period is None:
        current_time = datetime.now().time()
        period = get_period_from_time(current_time)
        stats['period'] = period
        
        if period is None:
            stats['errors'].append("Current time is outside class schedule (during recess or break)")
            return stats
    
    # Get current date
    current_date = date.today()
    
    # Process each recognized face within app context
    with app.app_context():
        for name, uid, confidence in recognized_faces:
            try:
                # Find student by UID
                student = Student.query.filter_by(uid=uid).first()
                
                if not student:
                    stats['errors'].append(f"Student {uid} ({name}) not found in database")
                    stats['failed'] += 1
                    continue
                
                status_calc = student.calculate_status(current_date)
                if status_calc in ['graduated', 'passed out']:
                    stats['errors'].append(f"🎓 Passed-Out Alumnus detected: {student.name} ({student.uid}) - Batch: {student.batch or 'N/A'}")
                    stats['recorded'] += 1
                    continue

                # Check if attendance already recorded for this period/date
                existing_record = Attendance.query.filter_by(
                    student_id=student.id,
                    date=current_date,
                    period=period
                ).first()
                
                if existing_record:
                    # Update existing record with better confidence score if applicable
                    if confidence < (existing_record.confidence or 100):
                        existing_record.confidence = confidence
                        existing_record.status = 'present'
                else:
                    # Create new attendance record
                    record = Attendance(
                        student_id=student.id,
                        date=current_date,
                        period=period,
                        status='present',
                        confidence=confidence,
                        recorded_by=record_by,
                        notes=f"Auto-recorded via facial recognition"
                    )
                    db.session.add(record)
                
                stats['recorded'] += 1
            
            except Exception as e:
                stats['failed'] += 1
                stats['errors'].append(f"Error recording {uid}: {str(e)}")
        
        # Commit all changes
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
            stats['errors'].append(f"Database commit error: {str(e)}")
            stats['recorded'] = 0
    
    return stats


def print_attendance_log(stats: dict) -> None:
    """
    Pretty print attendance logging statistics.
    
    Args:
        stats: Dictionary returned from auto_log_attendance()
    
    Example:
        >>> result = auto_log_attendance(faces)
        >>> print_attendance_log(result)
    """
    
    print("\n" + "="*60)
    print("ATTENDANCE LOG - AUTO RECORDED")
    print("="*60)
    print(f"Timestamp:        {stats['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"Period:           {stats['period']}")
    print(f"Total Recognized: {stats['total_recognized']}")
    print(f"Successfully Recorded: {stats['recorded']}")
    print(f"Failed:           {stats['failed']}")
    
    if stats['errors']:
        print("\nErrors/Warnings:")
        for error in stats['errors']:
            print(f"  - {error}")
    
    print("="*60 + "\n")


# ============================================================================
# EXAMPLE INTEGRATION CODE
# ============================================================================

def example_integration():
    """
    Example of how to integrate with automated_attendance.py
    
    Add this to your automated_attendance.py after face recognition:
    
    ```python
    # After detection and recognition
    recognized_faces = detect_and_recognize_faces(frame, cascade, recognizer, ...)
    
    # Log to attendance database
    from integration_helper import auto_log_attendance, print_attendance_log
    stats = auto_log_attendance(recognized_faces, record_by='automated_system')
    print_attendance_log(stats)
    ```
    """
    pass


if __name__ == '__main__':
    print("Integration Helper Module")
    print("\nThis module is meant to be imported, not run directly.")
    print("\nUsage in automated_attendance.py:")
    print("  from integration_helper import auto_log_attendance")
    print("  stats = auto_log_attendance(recognized_faces)")
