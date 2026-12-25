"""
VIZIO Attendance Scheduler
Configures APScheduler job to run absent worker detection at SESSION_END.
"""

from apscheduler.schedulers.background import BackgroundScheduler
from config.config import config
from src.attendance.attendance_engine import VizioAttendanceEngine

class VizioScheduler:
    """Manages scheduled background jobs for VIZIO session end processing"""

    def __init__(self, attendance_engine: VizioAttendanceEngine):
        self.engine = attendance_engine
        self.scheduler = BackgroundScheduler()
        self.setup_jobs()

    def setup_jobs(self):
        """Schedules absent check job at SESSION_END every day"""
        end_h, end_m = map(int, config.SESSION_END.split(":"))
        self.scheduler.add_job(
            func=self._on_session_end,
            trigger="cron",
            hour=end_h,
            minute=end_m,
            id="vizio_absent_job",
            replace_existing=True
        )

    def _on_session_end(self):
        """Triggered automatically at SESSION_END"""
        absent_count = self.engine.run_end_of_session_absent_job()
        print(f"[*] [APScheduler] Session end job completed: {absent_count} persons marked Absent.")

    def start(self):
        """Starts the scheduler in background thread"""
        if not self.scheduler.running:
            self.scheduler.start()

    def shutdown(self):
        """Stops the scheduler cleanly"""
        if self.scheduler.running:
            self.scheduler.shutdown()
