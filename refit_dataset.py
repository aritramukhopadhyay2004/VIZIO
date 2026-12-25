"""
Refit Face Datas & Train Recognition Models Script
Scans 'face datas' folder, extracts 512-D InsightFace ArcFace vectors,
and populates the SQL database.
"""

import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, BASE_DIR)

from enrollment.enroll_student import enroll_from_directory
from app import app

def refit_face_dataset(training_folder='face datas'):
    print("=" * 70)
    print("        INSIGHTFACE 512-D DATASET REFITTING & ENROLLMENT")
    print("=" * 70)

    if not os.path.exists(training_folder):
        print(f"[!] Error: Training folder '{training_folder}' not found!")
        return False

    count = enroll_from_directory(app, root_folder=training_folder)

    print("\n" + "=" * 70)
    print(" [OK] REFITTING & DEEP VECTOR ENROLLMENT COMPLETE!")
    print(f" - Total Enrolled Students in DB: {count}")
    print("=" * 70)
    return True

if __name__ == '__main__':
    refit_face_dataset()
