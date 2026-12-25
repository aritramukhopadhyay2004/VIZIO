"""
VIZIO Attendance Engine Layer
Implements the 3-state attendance decision matrix and APScheduler absent session batch trigger.
"""

from datetime import datetime, time
from typing import Dict, Any, Tuple
from config.config import config
from src.database.database_manager import VizioDatabaseManager

class VizioAttendanceEngine:
    """Evaluates face recognition events against session schedules and rules"""

    def __init__(self, db_manager: VizioDatabaseManager):
        self.db = db_manager
        self.session_start = self._parse_time(config.SESSION_START)
        self.late_cutoff = self._parse_time(config.LATE_CUTOFF)
        self.session_end = self._parse_time(config.SESSION_END)

    def _parse_time(self, time_str: str) -> time:
        """Parses HH:MM time string into datetime.time object"""
        h, m = map(int, time_str.split(":"))
        return time(h, m)

    def process_recognition_event(self, person_id: str, is_live: bool = True) -> Tuple[str, int, bool]:
        """
        Processes a face recognition event for person_id.
        Returns (status, late_time_gap_mins, is_first_entry_logged).
        """
        # Rule: Liveness check fails -> Reject
        if not is_live:
            return "Rejected", 0, False

        # Rule: Unknown face detected
        if not person_id or person_id == "UNKNOWN":
            return "Outsider", 0, False

        profile = self.db.get_profile(person_id)
        name = profile.get("name", person_id) if profile else person_id

        now = datetime.now()
        current_time = now.time()

        # Determine Present vs Late status
        if current_time <= self.late_cutoff:
            status = "Present"
            late_gap = 0
        else:
            status = "Late"
            # Calculate time gap in minutes after late_cutoff
            cutoff_dt = datetime.combine(now.date(), self.late_cutoff)
            time_diff = now - cutoff_dt
            late_gap = max(0, int(time_diff.total_seconds() // 60))

        # Log attendance in database (returns False if already logged today)
        is_logged = self.db.log_attendance(person_id, name, status, late_gap)
        return status, late_gap, is_logged

    def run_end_of_session_absent_job(self) -> int:
        """
        Executed by APScheduler at SESSION_END (17:00).
        Checks all enrolled profiles and marks persons not detected today as Absent.
        Returns count of absent workers marked.
        """
        all_profiles = self.db.get_all_profiles()
        today_attendance = {r["person_id"]: r["status"] for r in self.db.get_daily_attendance()}
        
        absent_count = 0
        for prof in all_profiles:
            pid = prof["person_id"]
            name = prof.get("name", pid)
            
            if pid not in today_attendance:
                # Person was not detected all day -> mark Absent
                self.db.log_attendance(pid, name, "Absent", 0)
                absent_count += 1
                
        return absent_count
