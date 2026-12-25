"""
VIZIO Database Layer - Hybrid Data Manager
Provides dynamic flexible profile storage (MongoDB/SQLite) and structured attendance audit logs (PostgreSQL/SQLite).
Supports dynamic real-time field CRUD without system restart.
"""

import os
import sqlite3
import json
from datetime import datetime, date
from typing import Dict, Any, List, Optional
import pandas as pd
from config.config import config

class VizioDatabaseManager:
    """Unified Database Interface for VIZIO Surveillance & Attendance System"""

    def __init__(self, db_path: Optional[str] = None):
        self.db_path = db_path or config.SQLITE_DB_PATH
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self._init_sqlite_db()

    def _init_sqlite_db(self):
        """Initializes SQLite tables for local persistence fallback"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Dynamic Profiles table (JSON fields blob)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS profiles (
                    person_id TEXT PRIMARY KEY,
                    name TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    dynamic_fields TEXT NOT NULL DEFAULT '{}'
                )
            """)
            
            # Attendance Logs table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS attendance_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    person_id TEXT NOT NULL,
                    name TEXT NOT NULL,
                    log_date DATE NOT NULL,
                    arrival_time TIMESTAMP NOT NULL,
                    status TEXT NOT NULL,  -- Present / Late / Absent / Outsider
                    late_time_gap_mins INTEGER DEFAULT 0,
                    email_sent BOOLEAN DEFAULT 0,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            
            # Audit Trail table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS audit_logs (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    action TEXT NOT NULL,
                    details TEXT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()

    # -------------------------------------------------------------------------
    # Profile Dynamic Field CRUD Operations
    # -------------------------------------------------------------------------
    def get_profile(self, person_id: str) -> Optional[Dict[str, Any]]:
        """Fetches complete identity profile for person_id"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT person_id, name, dynamic_fields FROM profiles WHERE person_id = ?", (person_id,))
            row = cursor.fetchone()
            if not row:
                return None
            
            pid, name, fields_json = row
            try:
                fields = json.loads(fields_json)
            except Exception:
                fields = {}
                
            fields["person_id"] = pid
            fields["name"] = name
            return fields

    def save_profile(self, person_id: str, name: str, dynamic_fields: Dict[str, Any]):
        """Creates or updates a profile with arbitrary dynamic key-value fields"""
        fields_json = json.dumps(dynamic_fields)
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO profiles (person_id, name, dynamic_fields)
                VALUES (?, ?, ?)
                ON CONFLICT(person_id) DO UPDATE SET
                    name = excluded.name,
                    dynamic_fields = excluded.dynamic_fields
            """, (person_id, name, fields_json))
            conn.commit()
            
        self.log_audit("PROFILE_SAVED", f"Saved profile for {name} ({person_id}) with fields: {list(dynamic_fields.keys())}")

    def update_profile_field(self, person_id: str, field_name: str, field_value: Any):
        """Live CRUD: Adds or updates a single profile field in real-time"""
        profile = self.get_profile(person_id) or {"person_id": person_id, "name": person_id}
        name = profile.get("name", person_id)
        
        # Remove primary keys from dynamic fields dict
        dynamic_fields = {k: v for k, v in profile.items() if k not in ("person_id", "name")}
        dynamic_fields[field_name] = field_value
        self.save_profile(person_id, name, dynamic_fields)

    def delete_profile_field(self, person_id: str, field_name: str):
        """Live CRUD: Removes a specific field from live profile card instantly"""
        profile = self.get_profile(person_id)
        if not profile:
            return
        
        name = profile.get("name", person_id)
        dynamic_fields = {k: v for k, v in profile.items() if k not in ("person_id", "name")}
        if field_name in dynamic_fields:
            del dynamic_fields[field_name]
            self.save_profile(person_id, name, dynamic_fields)

    def get_all_profiles(self) -> List[Dict[str, Any]]:
        """Returns all enrolled profiles"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT person_id FROM profiles")
            rows = cursor.fetchall()
            
        profiles = []
        for (pid,) in rows:
            prof = self.get_profile(pid)
            if prof:
                profiles.append(prof)
        return profiles

    # -------------------------------------------------------------------------
    # Attendance Engine Logs & Reports
    # -------------------------------------------------------------------------
    def log_attendance(self, person_id: str, name: str, status: str, late_gap: int = 0) -> bool:
        """Logs attendance record for person_id on today's date if not already logged"""
        today_str = date.today().isoformat()
        now_str = datetime.now().isoformat()
        
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            # Check if attendance already logged for today
            cursor.execute("""
                SELECT id FROM attendance_logs
                WHERE person_id = ? AND log_date = ?
            """, (person_id, today_str))
            
            if cursor.fetchone():
                return False  # Already logged today
                
            cursor.execute("""
                INSERT INTO attendance_logs (person_id, name, log_date, arrival_time, status, late_time_gap_mins, email_sent)
                VALUES (?, ?, ?, ?, ?, ?, 1)
            """, (person_id, name, today_str, now_str, status, late_gap))
            conn.commit()
            
        self.log_audit("ATTENDANCE_LOGGED", f"Logged {status} for {name} ({person_id}), gap: {late_gap} mins")
        return True

    def get_daily_attendance(self, log_date: Optional[str] = None) -> List[Dict[str, Any]]:
        """Retrieves all attendance logs for a given date (defaults to today)"""
        target_date = log_date or date.today().isoformat()
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT person_id, name, arrival_time, status, late_time_gap_mins, email_sent
                FROM attendance_logs
                WHERE log_date = ?
                ORDER BY arrival_time ASC
            """, (target_date,))
            rows = cursor.fetchall()
            
        logs = []
        for r in rows:
            logs.append({
                "person_id": r[0],
                "name": r[1],
                "arrival_time": r[2],
                "status": r[3],
                "late_time_gap_mins": r[4],
                "email_sent": bool(r[5])
            })
        return logs

    def export_csv_report(self, log_date: Optional[str] = None) -> str:
        """Exports daily attendance report to CSV and returns file path"""
        target_date = log_date or date.today().isoformat()
        logs = self.get_daily_attendance(target_date)
        
        df = pd.DataFrame(logs)
        if df.empty:
            df = pd.DataFrame(columns=["person_id", "name", "arrival_time", "status", "late_time_gap_mins", "email_sent"])
            
        os.makedirs(config.REPORTS_CSV_DIR, exist_ok=True)
        csv_filename = f"attendance_report_{target_date}.csv"
        csv_path = os.path.join(config.REPORTS_CSV_DIR, csv_filename)
        df.to_csv(csv_path, index=False)
        return csv_path

    def log_audit(self, action: str, details: str):
        """Records administrative actions to audit trail"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO audit_logs (action, details) VALUES (?, ?)", (action, details))
            conn.commit()
