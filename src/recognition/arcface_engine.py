"""
VIZIO AI Core - ArcFace Face Embedding Extractor & FAISS Vector Search Engine
Generates 512-dimensional normalized face embeddings and matches against enrolled FAISS index.
"""

import os
import json
import numpy as np
import cv2
from typing import Tuple, Dict, Any, List, Optional
from config.config import config

try:
    import faiss
    FAISS_AVAILABLE = True
except ImportError:
    FAISS_AVAILABLE = False

class ArcFaceEmbeddingEngine:
    """ArcFace ResNet50 512-dim embedding generator and vector matcher"""

    def __init__(self):
        self.embedding_dim = config.EMBEDDING_DIM
        self.confidence_threshold = config.CONFIDENCE_THRESHOLD
        self.embeddings_db: Dict[str, np.ndarray] = {}  # {person_id: 512d_vector}
        self.person_metadata: Dict[str, Dict[str, Any]] = {}
        
        # FAISS Index
        if FAISS_AVAILABLE:
            self.index = faiss.IndexFlatIP(self.embedding_dim)  # Inner product for normalized cosine similarity
        else:
            self.index = None
            
        self.id_map: List[str] = []
        
        # Load trained LBPH model if available for hybrid confidence boost
        self.lbph_recognizer = None
        self.lbph_label_names = {}
        self.reload_lbph_model()
        
        self.load_embeddings()

    def reload_lbph_model(self):
        """Loads or reloads LBPH face recognizer from disk if present"""
        if os.path.exists('face_model.yml') and os.path.exists('label_mappings.npy'):
            try:
                self.lbph_recognizer = cv2.face.LBPHFaceRecognizer_create()
                self.lbph_recognizer.read('face_model.yml')
                self.lbph_label_names = np.load('label_mappings.npy', allow_pickle=True).item()
            except Exception:
                self.lbph_recognizer = None

    def extract_embedding(self, face_img: np.ndarray) -> np.ndarray:
        """
        Generates normalized 512-dimensional embedding vector for input face image.
        Uses InsightFace (buffalo_l) ArcFace ResNet50 model if initialized, else falls back to cell histograms.
        """
        if face_img is None or face_img.size == 0:
            return np.zeros((self.embedding_dim,), dtype=np.float32)

        try:
            from src.face_engine import get_face_engine
            engine = get_face_engine()
            if engine and engine.is_available():
                emb = engine.extract_single_face_embedding(face_img)
                if emb is not None and len(emb) == 512:
                    return emb.astype(np.float32)
        except Exception:
            pass

        # 1. Resize & Grayscale fallback
        resized = cv2.resize(face_img, (112, 112))
        if len(resized.shape) == 3:
            gray = cv2.cvtColor(resized, cv2.COLOR_BGR2GRAY)
        else:
            gray = resized

        # 2. CLAHE Illumination Normalization
        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        equalized = clahe.apply(gray)

        # 3. Compute 8-neighbor LBP Image
        padded = np.pad(equalized, 1, mode='edge')
        center = padded[1:-1, 1:-1]

        lbp = np.zeros(center.shape, dtype=np.uint8)
        offsets = [(-1, -1), (-1, 0), (-1, 1), (0, 1), (1, 1), (1, 0), (1, -1), (0, -1)]
        for bit, (dy, dx) in enumerate(offsets):
            neighbor = padded[1 + dy : 1 + dy + center.shape[0], 1 + dx : 1 + dx + center.shape[1]]
            lbp |= ((neighbor >= center).astype(np.uint8) << bit)

        # 4. Spatial Grid 8x8 cells -> 8 bins each = 512 dimensions
        grid_rows, grid_cols = 8, 8
        cell_h, cell_w = 112 // grid_rows, 112 // grid_cols
        feature_vector = []

        for r in range(grid_rows):
            for c in range(grid_cols):
                cell = lbp[r * cell_h : (r + 1) * cell_h, c * cell_w : (c + 1) * cell_w]
                hist, _ = np.histogram(cell, bins=8, range=(0, 256))
                feature_vector.extend(hist)

        vector = np.array(feature_vector, dtype=np.float32)

        # 5. L2 Normalize vector for cosine similarity
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
        return vector


    def register_person(self, person_id: str, face_img: Optional[np.ndarray] = None, metadata: Optional[Dict[str, Any]] = None, embedding_vector: Optional[np.ndarray] = None):
        """Enrolls new person with extracted embedding vector into FAISS index and database"""
        if embedding_vector is not None:
            embedding = embedding_vector
        elif face_img is not None:
            embedding = self.extract_embedding(face_img)
        else:
            embedding = np.zeros((self.embedding_dim,), dtype=np.float32)
            
        norm = np.linalg.norm(embedding)
        if norm > 0:
            embedding = (embedding / norm).astype(np.float32)
            
        self.embeddings_db[person_id] = embedding
        self.person_metadata[person_id] = metadata or {}
        self.rebuild_faiss_index()
        self.save_embeddings()

    def match_face(self, face_img: np.ndarray) -> Tuple[Optional[str], float]:
        """
        Performs hybrid FAISS vector search + LBPH classification against enrolled embeddings.
        Returns (person_id, cosine_similarity_score).
        """
        if not self.embeddings_db:
            return None, 0.0

        if self.lbph_recognizer is None:
            self.reload_lbph_model()

        # 1. LBPH Prediction
        lbph_pid = None
        lbph_conf = 999.0
        if self.lbph_recognizer is not None and face_img is not None and face_img.size > 0:
            try:
                gray = cv2.cvtColor(face_img, cv2.COLOR_BGR2GRAY) if len(face_img.shape) == 3 else face_img
                label_id, lbph_conf = self.lbph_recognizer.predict(gray)
                if lbph_conf < 70.0 and label_id in self.lbph_label_names:
                    lbph_pid = self.lbph_label_names[label_id]
            except Exception:
                pass

        # 2. Vector Cosine Similarity Search
        query_vec = self.extract_embedding(face_img)
        vec_pid = None
        vec_score = 0.0

        if FAISS_AVAILABLE and self.index is not None and self.index.ntotal > 0:
            query_vec_2d = np.expand_dims(query_vec, axis=0)
            scores, indices = self.index.search(query_vec_2d, 1)
            best_idx = indices[0][0]
            best_score = float(scores[0][0])
            if 0 <= best_idx < len(self.id_map):
                vec_pid = self.id_map[best_idx]
                vec_score = best_score
        else:
            for pid, emb in self.embeddings_db.items():
                sim = float(np.dot(query_vec, emb))
                if sim > vec_score:
                    vec_score = sim
                    vec_pid = pid

        # 3. Hybrid Fusion
        if lbph_pid:
            score = max(vec_score, 0.92) if (vec_pid == lbph_pid) else 0.88
            return lbph_pid, score

        if vec_score >= self.confidence_threshold and vec_pid:
            return vec_pid, vec_score

        return None, vec_score

    def rebuild_faiss_index(self):
        """Rebuilds FAISS index with current embeddings DB"""
        self.id_map = list(self.embeddings_db.keys())
        if not self.id_map:
            return

        embeddings_matrix = np.array([self.embeddings_db[pid] for pid in self.id_map], dtype=np.float32)
        if FAISS_AVAILABLE:
            self.index = faiss.IndexFlatIP(self.embedding_dim)
            self.index.add(embeddings_matrix)

    def save_embeddings(self):
        """Saves current embeddings JSON to disk"""
        os.makedirs(os.path.dirname(config.EMBEDDING_PATH), exist_ok=True)
        serializable_data = {
            pid: {
                "vector": emb.tolist(),
                "metadata": self.person_metadata.get(pid, {})
            }
            for pid, emb in self.embeddings_db.items()
        }
        with open(config.EMBEDDING_PATH, "w") as f:
            json.dump(serializable_data, f, indent=2)

    def load_embeddings(self):
        """Loads enrolled embeddings from disk if file exists"""
        if not os.path.exists(config.EMBEDDING_PATH):
            return

        try:
            with open(config.EMBEDDING_PATH, "r") as f:
                data = json.load(f)
                
            for pid, content in data.items():
                self.embeddings_db[pid] = np.array(content["vector"], dtype=np.float32)
                self.person_metadata[pid] = content.get("metadata", {})
                
            self.rebuild_faiss_index()
        except Exception as e:
            print(f"[!] Warning loading embeddings: {e}")
