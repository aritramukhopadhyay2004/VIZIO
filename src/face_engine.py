"""
InsightFace Deep Learning Engine
Provides face detection (SCRFD) and 512-D ArcFace feature extraction (buffalo_l)
"""

import numpy as np
import cv2
import os
from typing import List, Dict, Any, Optional, Tuple

class InsightFaceEngine:
    """
    Wrapper around InsightFace FaceAnalysis ('buffalo_l') model zoo.
    Performs face detection, 5-point facial alignment, and 512-D ArcFace embedding generation.
    """
    
    def __init__(self, model_name: str = 'buffalo_l', providers: Optional[List[str]] = None, ctx_id: int = 0, det_size: Tuple[int, int] = (640, 640)):
        """
        Initialize InsightFace FaceAnalysis.
        
        Args:
            model_name: Model zoo pack name (default 'buffalo_l')
            providers: Execution providers e.g. ['CUDAExecutionProvider', 'CPUExecutionProvider']
            ctx_id: GPU ID (-1 for CPU, 0 for first GPU)
            det_size: Detection image scale
        """
        self.model_name = model_name
        self.det_size = det_size
        self.app = None
        self._init_engine(providers, ctx_id)
        
    def _init_engine(self, providers: Optional[List[str]], ctx_id: int):
        """Lazy load and initialize InsightFace engine"""
        try:
            import insightface
            from insightface.app import FaceAnalysis
            
            if providers is None:
                providers = ['CPUExecutionProvider']
                
            self.app = FaceAnalysis(name=self.model_name, providers=providers)
            self.app.prepare(ctx_id=ctx_id, det_size=self.det_size)
            print(f"[InsightFaceEngine] Initialized '{self.model_name}' successfully.")
        except Exception as e:
            print(f"[InsightFaceEngine] Warning: Could not initialize InsightFace: {e}")
            self.app = None

    def is_available(self) -> bool:
        """Check if engine is ready for inference"""
        return self.app is not None

    def detect_and_embed(self, image_bgr: np.ndarray, min_detection_score: float = 0.5) -> List[Dict[str, Any]]:
        """
        Detect faces and extract 512-D ArcFace normalized embeddings.
        
        Args:
            image_bgr: Input BGR image frame (OpenCV format)
            min_detection_score: Minimum detection confidence threshold
            
        Returns:
            List of detected face dicts:
            {
                'bbox': (x, y, w, h),
                'bbox_raw': [x1, y1, x2, y2],
                'det_score': float,
                'embedding': np.ndarray (512,),
                'kps': np.ndarray (5, 2),
                'age': int (optional),
                'gender': int (optional)
            }
        """
        if self.app is None:
            raise RuntimeError("InsightFace engine is not initialized. Please ensure insightface and onnxruntime are installed.")
            
        if image_bgr is None or image_bgr.size == 0:
            return []
            
        faces = self.app.get(image_bgr)
        results = []
        
        for face in faces:
            score = float(getattr(face, 'det_score', 0.0))
            if score < min_detection_score:
                continue
                
            bbox_raw = face.bbox.astype(int)
            x1, y1, x2, y2 = bbox_raw
            w = max(0, x2 - x1)
            h = max(0, y2 - y1)
            
            # Ensure normalized 512-D embedding
            embedding = getattr(face, 'normed_embedding', None)
            if embedding is None and hasattr(face, 'embedding'):
                raw_emb = face.embedding
                norm = np.linalg.norm(raw_emb)
                embedding = raw_emb / norm if norm > 1e-6 else raw_emb
                
            if embedding is not None:
                embedding = np.array(embedding, dtype=np.float32)
                
            results.append({
                'bbox': (int(x1), int(y1), int(w), int(h)),
                'bbox_raw': [int(x1), int(y1), int(x2), int(y2)],
                'det_score': score,
                'embedding': embedding,
                'kps': getattr(face, 'kps', None),
                'age': getattr(face, 'age', None),
                'gender': getattr(face, 'gender', None)
            })
            
        return results

    def extract_single_face_embedding(self, image_bgr: np.ndarray) -> Optional[np.ndarray]:
        """
        Extract embedding for a single face (used during student photo enrollment).
        
        Returns:
            512-D numpy vector if face is found, else None.
        """
        faces = self.detect_and_embed(image_bgr, min_detection_score=0.5)
        if not faces:
            return None
            
        # Return face with highest detection score
        best_face = max(faces, key=lambda f: f['det_score'])
        return best_face['embedding']

# Singleton instance helper
_engine_instance = None

def get_face_engine(model_name: str = 'buffalo_l') -> InsightFaceEngine:
    """Get or create singleton instance of InsightFaceEngine"""
    global _engine_instance
    if _engine_instance is None:
        _engine_instance = InsightFaceEngine(model_name=model_name)
    return _engine_instance
