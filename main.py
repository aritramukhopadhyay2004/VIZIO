"""
VIZIO System Entry Point (main.py)
AI-Powered Real-Time CCTV Monitoring & Automated Attendance Intelligence System
Team MAVERICKS • Lead: Aritra Mukhopadhyay
"""

import os
import sys
import uvicorn
from pathlib import Path

# Add workspace directory to python path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from config.config import config
from src.database.database_manager import VizioDatabaseManager
from src.attendance.attendance_engine import VizioAttendanceEngine
from src.attendance.scheduler import VizioScheduler

def seed_sample_data(db: VizioDatabaseManager):
    """Populates initial student profiles if database is fresh"""
    profiles = db.get_all_profiles()
    if not profiles:
        print("[*] Seeding initial student profiles from face datas...")
        db.save_profile("TNU2023053100029", "Aritra Mukhopadhyay", {
            "uid": "TNU2023053100029",
            "department": "AIML",
            "class": "B.TECH CSE",
            "role": "Student"
        })
        db.save_profile("TNU2023053100002", "Arpan Pramanik", {
            "uid": "TNU2023053100002",
            "department": "AIML",
            "class": "B.TECH CSE",
            "role": "Student"
        })
        db.save_profile("TNU2023053100024", "Hiranmoy Das", {
            "uid": "TNU2023053100024",
            "department": "AIML",
            "class": "B.TECH CSE",
            "role": "Student"
        })
        db.save_profile("TNU2023053100028", "Shankha Shubhra Maiti", {
            "uid": "TNU2023053100028",
            "department": "AIML",
            "class": "B.TECH CSE",
            "role": "Student"
        })
        print("[OK] Seeded student profiles for enrolled identities.")

def main():
    print("=" * 70)
    print(f"               VIZIO SURVEILLANCE & ATTENDANCE SYSTEM")
    print(f"      See Everyone. Track Anyone. Know Everything. | Team MAVERICKS")
    print("=" * 70)
    
    # Initialize DB & Seed Data
    db_manager = VizioDatabaseManager()
    seed_sample_data(db_manager)
    
    # Start APScheduler for End-of-Session Absent Check (17:00)
    attendance_engine = VizioAttendanceEngine(db_manager)
    scheduler = VizioScheduler(attendance_engine)
    scheduler.start()
    print(f"[*] APScheduler running background session-end job for {config.SESSION_END}")
    
    print("\n[*] Starting VIZIO REST API backend on http://127.0.0.1:8000 ...")
    print("[*] Access API Documentation at http://127.0.0.1:8000/docs\n")
    
    # Launch FastAPI Server
    uvicorn.run("src.api.api:app", host="127.0.0.1", port=8000, reload=False)

if __name__ == "__main__":
    main()
