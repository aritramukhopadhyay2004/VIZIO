#!/usr/bin/env python
"""Quick test to verify all modules import successfully"""

import sys

try:
    print("\n" + "="*60)
    print("IMPORT TEST - Attendance Management Dashboard")
    print("="*60 + "\n")
    
    print("Testing imports...")
    
    from app import app
    print("[OK] Flask app imported successfully")
    
    from database import db, Student, Attendance, AdminUser, AdminLog
    print("[OK] Database models imported successfully")
    
    from config import CONFIG
    print("[OK] Configuration imported successfully")
    
    from auth import login_required, get_current_admin
    print("[OK] Auth module imported successfully")
    
    from utils import get_period_from_time, get_all_periods
    print("[OK] Utils module imported successfully")
    
    from integration_helper import auto_log_attendance
    print("[OK] Integration helper imported successfully")
    
    print("\n" + "="*60)
    print("Configuration Details")
    print("="*60)
    print(f"Database: {app.config['SQLALCHEMY_DATABASE_URI']}")
    print(f"Debug Mode: {app.debug if hasattr(app, 'debug') else 'N/A'}")
    print(f"Session Lifetime: {app.config['PERMANENT_SESSION_LIFETIME']}")
    
    print("\n" + "="*60)
    print("Class Schedule")
    print("="*60)
    from config import Config
    for period, info in Config.CLASS_SCHEDULE.items():
        print(f"Period {period}: {info['start']} - {info['end']} ({info['name']})")
    print(f"Recess: {Config.RECESS_START} - {Config.RECESS_END}")
    
    print("\n" + "="*60)
    print("[OK] ALL IMPORTS SUCCESSFUL - READY TO RUN!")
    print("="*60 + "\n")
    
    print("Next steps:")
    print("  1. Run: python migrate_data.py")
    print("  2. Run: python app.py")
    print("  3. Open: http://localhost:5000\n")
    
except ImportError as e:
    print(f"[X] Import Error: {str(e)}")
    sys.exit(1)
except Exception as e:
    print(f"[X] Error: {str(e)}")
    sys.exit(1)
