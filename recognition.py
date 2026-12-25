"""
Deep Face Recognition & Identity HUD
Uses InsightFace (buffalo_l) SCRFD detector + ArcFace 512-D vector matcher
"""

import cv2
import numpy as np
import os
import sys

# Ensure project root is on PYTHONPATH
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from database import db, Student, StudentEmbedding
from src.face_engine import get_face_engine
from src.matcher import VectorMatcher

def run_recognition(image_path: str = 'fb2-team.jpeg', use_webcam: bool = True, threshold: float = 0.45):
    """
    Run Deep Face Detection + Vector Matching on image or webcam stream.
    
    Args:
        image_path: Optional path to crowd image file
        use_webcam: Whether to stream from live webcam
        threshold: Cosine similarity threshold for match verification
    """
    # 1. Initialize Deep Learning Engine & Vector Matcher
    engine = get_face_engine()
    matcher = VectorMatcher(default_threshold=threshold)
    
    # 2. Try loading student vectors from database
    try:
        from app import app
        with app.app_context():
            matcher.load_from_db(db.session, Student, StudentEmbedding)
    except Exception as e:
        print(f"[Recognition] DB load note: {e}")
        
    print("=" * 60)
    print("InsightFace Deep Face Recognition Engine Running")
    print(f"Model: buffalo_l | Threshold: {threshold}")
    print("=" * 60)
    
    if os.path.exists(image_path) and not use_webcam:
        frame = cv2.imread(image_path)
        if frame is not None:
            process_frame(frame, engine, matcher)
            cv2.imshow('InsightFace Deep Recognition', frame)
            cv2.waitKey(0)
            cv2.destroyAllWindows()
            return
            
    # Webcam stream mode
    cap = cv2.VideoCapture(0)
    if not cap.isOpened():
        print("Error: Could not open camera device 0.")
        return
        
    print("Streaming webcam. Press 'q' to quit.")
    
    while True:
        ret, frame = cap.read()
        if not ret:
            break
            
        process_frame(frame, engine, matcher)
        cv2.imshow('InsightFace Deep Recognition', frame)
        
        if cv2.waitKey(1) & 0xFF == ord('q'):
            break
            
    cap.release()
    cv2.destroyAllWindows()


def process_frame(frame: np.ndarray, engine, matcher) -> int:
    """
    Process frame: detect crowd faces, extract 512-D embeddings, match against DB identities,
    and render bounding box overlays.
    """
    faces = engine.detect_and_embed(frame, min_detection_score=0.45)
    
    for face in faces:
        bbox = face['bbox']
        x, y, w, h = bbox
        embedding = face['embedding']
        
        # Match embedding against DB student vectors
        res = matcher.match(embedding)
        
        if res['match']:
            color = (0, 255, 0)  # Green for known student
            label_main = f"{res['name']} ({int(res['confidence'])}%)"
            label_sub = f"ID: {res['uid']} | {res['department']}"
        else:
            color = (0, 0, 255)  # Red for unknown
            label_main = f"Unknown ({int(res['confidence'])}%)"
            label_sub = "Not Enrolled"
            
        # Draw bounding box
        cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)
        
        # Overlay background label tag
        cv2.rectangle(frame, (x, max(0, y - 40)), (x + w, y), color, -1)
        cv2.putText(frame, label_main, (x + 5, max(15, y - 22)), cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(frame, label_sub, (x + 5, max(30, y - 5)), cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)
        
    # Render overall header
    count_label = f"Faces Detected: {len(faces)}"
    cv2.putText(frame, count_label, (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 0), 2)
    return len(faces)


if __name__ == '__main__':
    run_recognition(use_webcam=True)
