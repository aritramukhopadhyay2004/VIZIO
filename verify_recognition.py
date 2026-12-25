"""
Verification & Accuracy Benchmark Script for Refitted Face Recognition Engines
"""

import os
import sys
import cv2
import numpy as np
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
sys.path.insert(0, str(BASE_DIR))

from src.recognition.arcface_engine import ArcFaceEmbeddingEngine
from src.database.database_manager import VizioDatabaseManager
from refit_dataset import discover_student_folders

def verify_refitted_models(training_folder='face datas'):
    print("=" * 70)
    print("      VERIFYING REFITTED FACE RECOGNITION MODELS & EMBEDDINGS")
    print("=" * 70)

    # 1. Test ArcFace FAISS Embedding Engine
    arcface_engine = ArcFaceEmbeddingEngine()
    db_manager = VizioDatabaseManager()

    print(f"[*] Enrolled ArcFace Embeddings: {len(arcface_engine.embeddings_db)} persons")
    print(f"[*] Enrolled Database Profiles: {len(db_manager.get_all_profiles())} profiles\n")

    # 2. Test LBPH Recognizer
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read('face_model.yml')
    label_names = np.load('label_mappings.npy', allow_pickle=True).item()
    id_to_name = np.load('id_to_name.npy', allow_pickle=True).item()

    cascade_path = 'haarcascade_frontalface_default.xml'
    if not os.path.exists(cascade_path):
        cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    face_cascade = cv2.CascadeClassifier(cascade_path)

    student_records = discover_student_folders(training_folder)

    total_tested = 0
    correct_arcface = 0
    correct_lbph = 0

    for record in student_records:
        true_uid = record["uid"]
        true_name = record["name"]
        folder_path = record["folder_path"]

        print(f"Testing identity: {true_name} ({true_uid}) [Class: {record['class']} | Dept: {record['department']}]")
        images = [f for f in os.listdir(folder_path) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
        
        test_images = images[:5]

        for img_name in test_images:
            img_path = os.path.join(folder_path, img_name)
            img = cv2.imread(img_path)
            if img is None:
                continue

            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            detected = face_cascade.detectMultiScale(gray, scaleFactor=1.1, minNeighbors=4, minSize=(30, 30))

            if len(detected) == 0:
                h, w = gray.shape
                c_x, c_y = w // 2, h // 2
                crop_size = min(w, h)
                x1, y1 = max(0, c_x - crop_size // 2), max(0, c_y - crop_size // 2)
                face_crop_gray = gray[y1:y1+crop_size, x1:x1+crop_size]
                face_crop_color = img[y1:y1+crop_size, x1:x1+crop_size]
            else:
                x, y, w, h = detected[0]
                face_crop_gray = gray[y:y+h, x:x+w]
                face_crop_color = img[y:y+h, x:x+w]

            total_tested += 1

            # Test ArcFace Engine
            pred_pid, score = arcface_engine.match_face(face_crop_color)
            if pred_pid == true_uid:
                correct_arcface += 1

            # Test LBPH Recognizer
            try:
                label_id, conf = recognizer.predict(face_crop_gray)
                pred_lbph_uid = label_names.get(label_id, None)
                if pred_lbph_uid == true_uid:
                    correct_lbph += 1
            except Exception as e:
                conf = 999.0

            print(f"  Img: {img_name[:20]}.. | ArcFace Match: {pred_pid} (sim: {score:.3f}) | LBPH Conf: {conf:.1f}")

    print("\n" + "=" * 70)
    print(f"VERIFICATION RESULTS (Total Test Samples: {total_tested}):")
    print(f" - ArcFace Cosine Similarity Match Accuracy: {correct_arcface}/{total_tested} ({100.0 * correct_arcface / max(1, total_tested):.1f}%)")
    print(f" - LBPH Predict Match Accuracy:              {correct_lbph}/{total_tested} ({100.0 * correct_lbph / max(1, total_tested):.1f}%)")
    print("=" * 70)

if __name__ == '__main__':
    verify_refitted_models()
