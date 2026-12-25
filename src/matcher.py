"""
Vector Matcher Engine
Performs 512-D ArcFace Cosine Similarity Search & Identity Lookup
"""

import numpy as np
import pickle
from typing import List, Dict, Any, Optional, Tuple

class VectorMatcher:
    """
    Vector similarity search engine for 512-D ArcFace normalized face embeddings.
    Performs fast batch cosine similarity matrix dot products against enrolled students.
    """
    
    def __init__(self, default_threshold: float = 0.45):
        """
        Args:
            default_threshold: Cosine similarity score threshold (0.0 to 1.0).
                              ArcFace default recommended threshold ~0.40 - 0.45.
        """
        self.default_threshold = default_threshold
        self.embeddings_matrix: Optional[np.ndarray] = None  # Shape: (N, 512)
        self.metadata_list: List[Dict[str, Any]] = []        # Length N matching rows

    def clear(self):
        """Reset enrolled memory index"""
        self.embeddings_matrix = None
        self.metadata_list = []

    def set_index(self, embeddings: np.ndarray, metadata: List[Dict[str, Any]]):
        """
        Directly populate vector index matrix.
        
        Args:
            embeddings: 2D numpy array of shape (N, 512)
            metadata: List of dicts containing identity metadata for each row
        """
        if embeddings is None or len(embeddings) == 0:
            self.clear()
            return
            
        embeddings = np.array(embeddings, dtype=np.float32)
        
        # Ensure L2 normalization
        norms = np.linalg.norm(embeddings, axis=1, keepdims=True)
        norms[norms == 0] = 1e-6
        self.embeddings_matrix = embeddings / norms
        self.metadata_list = list(metadata)

    def load_from_db(self, db_session, StudentModel, StudentEmbeddingModel=None):
        """
        Query enrolled active and passed-out students from database and build vector matrix.
        
        Args:
            db_session: SQLAlchemy session or db handle
            StudentModel: Student model class
            StudentEmbeddingModel: Optional StudentEmbedding model class
        """
        students = StudentModel.query.filter(StudentModel.status != 'inactive').all()
        
        vectors = []
        meta = []
        
        for student in students:
            calc_status = student.calculate_status() if hasattr(student, 'calculate_status') else getattr(student, 'status', 'active')
            is_passed = calc_status in ['graduated', 'passed out']
            
            student_meta = {
                'student_id': student.id,
                'uid': student.uid,
                'name': student.name,
                'department': getattr(student, 'department', '') or '',
                'class_name': getattr(student, 'class_name', '') or '',
                'section': getattr(student, 'section', '') or '',
                'batch': getattr(student, 'batch', '') or '',
                'course_duration': getattr(student, 'course_duration', '') or '',
                'status': calc_status,
                'is_passed_out': is_passed
            }

            # 1. Primary embedding on student
            primary_emb = student.get_embedding()
            if primary_emb is not None and len(primary_emb) == 512:
                vectors.append(primary_emb)
                meta_item = dict(student_meta)
                meta_item['sample_tag'] = 'primary'
                meta.append(meta_item)
                
            # 2. Additional multi-angle embeddings if present
            if hasattr(student, 'face_embeddings') and student.face_embeddings:
                for emb_record in student.face_embeddings:
                    vector = emb_record.get_vector()
                    if vector is not None and len(vector) == 512:
                        vectors.append(vector)
                        meta_item = dict(student_meta)
                        meta_item['sample_tag'] = getattr(emb_record, 'sample_tag', 'sample')
                        meta.append(meta_item)
                        
        if vectors:
            self.set_index(np.array(vectors, dtype=np.float32), meta)
            print(f"[VectorMatcher] Enrolled {len(meta)} vector samples across {len(students)} student identities.")
        else:
            self.clear()
            print("[VectorMatcher] No student embeddings found in database.")

    def match(self, query_embedding: np.ndarray, similarity_threshold: Optional[float] = None) -> Dict[str, Any]:
        """
        Match a single 512-D target face embedding against enrolled student vectors.
        
        Args:
            query_embedding: 1D normalized float32 array of shape (512,)
            similarity_threshold: Optional override threshold
            
        Returns:
            Dict containing match result, student metadata, cosine similarity score, and confidence percentage.
        """
        threshold = similarity_threshold if similarity_threshold is not None else self.default_threshold
        
        if self.embeddings_matrix is None or len(self.embeddings_matrix) == 0:
            return {
                'match': False,
                'uid': 'Unknown',
                'name': 'Unknown',
                'department': '',
                'class_name': '',
                'section': '',
                'batch': '',
                'course_duration': '',
                'status': 'unknown',
                'is_passed_out': False,
                'similarity': 0.0,
                'confidence': 0.0
            }
            
        query_emb = np.array(query_embedding, dtype=np.float32).flatten()
        norm = np.linalg.norm(query_emb)
        if norm > 1e-6:
            query_emb = query_emb / norm
            
        # Cosine similarity matrix dot product: (N, 512) . (512,) -> (N,)
        similarities = np.dot(self.embeddings_matrix, query_emb)
        best_idx = int(np.argmax(similarities))
        best_similarity = float(similarities[best_idx])
        
        if best_similarity >= threshold:
            best_meta = self.metadata_list[best_idx]
            confidence_pct = round(best_similarity * 100, 1)
            return {
                'match': True,
                'student_id': best_meta['student_id'],
                'uid': best_meta['uid'],
                'name': best_meta['name'],
                'department': best_meta['department'],
                'class_name': best_meta['class_name'],
                'section': best_meta['section'],
                'batch': best_meta.get('batch', ''),
                'course_duration': best_meta.get('course_duration', ''),
                'status': best_meta.get('status', 'active'),
                'is_passed_out': best_meta.get('is_passed_out', False),
                'similarity': best_similarity,
                'confidence': confidence_pct,
                'sample_tag': best_meta['sample_tag']
            }
        else:
            return {
                'match': False,
                'uid': 'Unknown',
                'name': 'Unknown',
                'section': '',
                'batch': '',
                'course_duration': '',
                'status': 'unknown',
                'is_passed_out': False,
                'similarity': best_similarity,
                'confidence': round(best_similarity * 100, 1)
            }
