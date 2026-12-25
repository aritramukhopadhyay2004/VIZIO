"""
VIZIO System Verification & Setup Diagnostic Script
Ensures all required project directories exist, verifies configuration, and validates system dependencies.
"""

import os
import sys
from pathlib import Path

# Add project root to sys.path
BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from config.config import config

REQUIRED_DIRS = [
    BASE_DIR / "config",
    BASE_DIR / "data" / "raw",
    BASE_DIR / "data" / "augmented",
    BASE_DIR / "data" / "embeddings",
    BASE_DIR / "data" / "test",
    BASE_DIR / "models" / "arcface",
    BASE_DIR / "models" / "yolov8",
    BASE_DIR / "models" / "liveness",
    BASE_DIR / "models" / "esrgan",
    BASE_DIR / "src" / "detection",
    BASE_DIR / "src" / "recognition",
    BASE_DIR / "src" / "attendance",
    BASE_DIR / "src" / "email_engine",
    BASE_DIR / "src" / "database",
    BASE_DIR / "src" / "ui",
    BASE_DIR / "src" / "api",
    BASE_DIR / "mlflow_runs",
    BASE_DIR / "logs",
    BASE_DIR / "reports" / "csv",
    BASE_DIR / "notebooks",
    BASE_DIR / "tests",
    BASE_DIR / "docker",
]

def verify_directories():
    print("[*] Verifying VIZIO Directory Structure...")
    created_count = 0
    for directory in REQUIRED_DIRS:
        if not directory.exists():
            directory.mkdir(parents=True, exist_ok=True)
            print(f"  [+] Created directory: {directory.relative_to(BASE_DIR)}")
            created_count += 1
        else:
            print(f"  [OK] Verified: {directory.relative_to(BASE_DIR)}")
    print(f"[*] Directory structure ready ({created_count} new directories initialized).\n")

def verify_config():
    print("[*] Verifying Configuration Parameters...")
    print(f"  * Project Name:           {config.PROJECT_NAME}")
    print(f"  * Camera Source:          {config.CAMERA_SOURCE}")
    print(f"  * Zoom Trigger Threshold: {config.ZOOM_TRIGGER_THRESHOLD}x")
    print(f"  * Confidence Threshold:   {config.CONFIDENCE_THRESHOLD}")
    print(f"  * Session Start:          {config.SESSION_START}")
    print(f"  * Late Cutoff:            {config.LATE_CUTOFF}")
    print(f"  * Session End:            {config.SESSION_END}")
    print(f"  * Embedding Dimension:    {config.EMBEDDING_DIM}")
    print(f"  * Local SQLite Path:      {config.SQLITE_DB_PATH}")
    print("[OK] Configuration loaded successfully.\n")

def verify_python_packages():
    print("[*] Checking Key Python Dependencies...")
    packages = [
        "numpy",
        "cv2",
        "fastapi",
        "uvicorn",
        "pandas",
        "jinja2",
        "apscheduler",
    ]
    for pkg in packages:
        try:
            __import__(pkg)
            print(f"  [OK] {pkg} is installed")
        except ImportError:
            print(f"  [!] Warning: {pkg} is missing. Please run 'pip install -r requirements.txt'")
    print()

if __name__ == "__main__":
    print("=" * 65)
    print(f"          VIZIO SYSTEM ENVIRONMENT DIAGNOSTIC")
    print("=" * 65)
    verify_directories()
    verify_config()
    verify_python_packages()
    print("=" * 65)
    print("      VIZIO ENVIRONMENT VERIFICATION COMPLETE")
    print("=" * 65)
