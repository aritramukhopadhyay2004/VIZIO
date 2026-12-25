"""
Real-time Face Recognition Test (InsightFace Deep AI)
Tests the InsightFace buffalo_l ArcFace vector matcher with live webcam feed or frame input.
"""

import cv2
import numpy as np
import os
import sys

from src.face_engine import get_face_engine
from src.matcher import VectorMatcher

def test_face_recognition(use_webcam: bool = True):
    """Test face recognition with InsightFace + 512-D ArcFace Cosine Matcher"""
    
    print("="*50)
    print("Real-time Deep Face Recognition Test (InsightFace)")
    print("="*50)
    
    engine = get_face_engine()
    matcher = VectorMatcher(default_threshold=0.45)
    
    try:
        from app import app
        from database import db, Student, StudentEmbedding
        with app.app_context():
            matcher.load_from_db(db.session, Student, StudentEmbedding)
    except Exception as e:
        print(f"[TestRecognition] DB load note: {e}")

    if not use_webcam:
        print("Webcam disabled for testing.")
        return

    video_capture = cv2.VideoCapture(0)
    if not video_capture.isOpened():
        print("Error: Could not open camera device 0.")
        return

    print("\nStarting live recognition...")
    print("Press 'Q' to quit")
    print("-" * 50)
    
    while True:
        ret, frame = video_capture.read()
        if not ret or frame is None:
            continue
            
        faces = engine.detect_and_embed(frame, min_detection_score=0.45)
        
        for face in faces:
            x, y, w, h = face['bbox']
            embedding = face['embedding']
            res = matcher.match(embedding)
            
            if res['match']:
                color = (0, 255, 0)
                label_main = f"{res['name']} ({int(res['confidence'])}%)"
                label_sub = f"UID: {res['uid']} | {res['department']}"
            else:
                color = (0, 0, 255)
                label_main = f"Unknown ({int(res['confidence'])}%)"
                label_sub = "Not Enrolled"
                
            cv2.rectangle(frame, (x, y), (x+w, y+h), color, 2)
            cv2.rectangle(frame, (x, max(0, y-40)), (x+w, y), color, -1)
            cv2.putText(frame, label_main, (x+5, max(15, y-22)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
            cv2.putText(frame, label_sub, (x+5, max(30, y-5)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
            
        cv2.imshow('Face Recognition Test', frame)
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    video_capture.release()
    cv2.destroyAllWindows()
    print("\nTest complete!")


if __name__ == "__main__":
    test_face_recognition(use_webcam=False)
