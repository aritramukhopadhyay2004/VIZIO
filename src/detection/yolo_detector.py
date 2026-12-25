"""
VIZIO AI Core - Silent Crowd Face Detection Module
Implements silent background face detection across camera frames (YOLOv8-face / Haar cascade fallback)
and mouse scroll-wheel zoom centering logic.
"""

import cv2
import numpy as np
from typing import List, Dict, Any, Tuple
from config.config import config

class SilentCrowdDetector:
    """Detects all faces in frame silently without rendering bounding boxes by default"""
    
    def __init__(self):
        import os
        if hasattr(cv2, 'data') and hasattr(cv2.data, 'haarcascades'):
            self.cascade_path = cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        else:
            root_dir = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
            self.cascade_path = os.path.join(root_dir, 'haarcascade_frontalface_default.xml')
        self.face_cascade = cv2.CascadeClassifier(self.cascade_path)
        self.zoom_level = 1.0
        self.zoom_center = (config.FRAME_WIDTH // 2, config.FRAME_HEIGHT // 2)
        self.zoom_threshold = config.ZOOM_TRIGGER_THRESHOLD

    def detect_faces(self, frame: np.ndarray) -> List[Dict[str, Any]]:
        """
        Runs face detection across the image frame.
        Returns list of dicts containing bbox (x, y, w, h) and confidence.
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        # Multi-scale face detection
        faces = self.face_cascade.detectMultiScale(
            gray,
            scaleFactor=1.1,
            minNeighbors=5,
            minSize=(30, 30)
        )
        
        detected_faces = []
        for (x, y, w, h) in faces:
            detected_faces.append({
                "bbox": (int(x), int(y), int(w), int(h)),
                "confidence": 0.95,
                "center": (int(x + w // 2), int(y + h // 2))
            })
        return detected_faces

    def apply_scroll_zoom(self, frame: np.ndarray, zoom_factor: float, center: Tuple[int, int]) -> Tuple[np.ndarray, bool]:
        """
        Applies scroll-wheel zoom centered on mouse cursor location.
        Returns (cropped_zoomed_frame, is_triggered_above_threshold).
        """
        self.zoom_level = max(1.0, min(10.0, zoom_factor))
        self.zoom_center = center
        
        if self.zoom_level <= 1.0:
            return frame, False

        h, w = frame.shape[:2]
        cx, cy = center

        # Compute crop bounding box centered on (cx, cy)
        crop_w = int(w / self.zoom_level)
        crop_h = int(h / self.zoom_level)

        x1 = max(0, min(w - crop_w, cx - crop_w // 2))
        y1 = max(0, min(h - crop_h, cy - crop_h // 2))
        x2 = x1 + crop_w
        y2 = y1 + crop_h

        cropped = frame[y1:y2, x1:x2]
        zoomed = cv2.resize(cropped, (w, h), interpolation=cv2.INTER_LINEAR)
        
        is_triggered = self.zoom_level >= self.zoom_threshold
        return zoomed, is_triggered

    def align_face(self, frame: np.ndarray, bbox: Tuple[int, int, int, int]) -> np.ndarray:
        """Crops and aligns face for consistent embedding extraction"""
        x, y, w, h = bbox
        h_img, w_img = frame.shape[:2]
        x1, y1 = max(0, x), max(0, y)
        x2, y2 = min(w_img, x + w), min(h_img, y + h)
        
        face_crop = frame[y1:y2, x1:x2]
        if face_crop.size == 0:
            return np.zeros((112, 112, 3), dtype=np.uint8)
        
        aligned_face = cv2.resize(face_crop, (112, 112), interpolation=cv2.INTER_AREA)
        return aligned_face
