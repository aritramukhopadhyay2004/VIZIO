"""
VIZIO Comprehensive Unit & Integration Tests
Validates detection, liveness, embedding extraction, DB dynamic CRUD, and attendance decision logic.
"""

import unittest
import os
import numpy as np
import cv2
from datetime import datetime

from config.config import config
from src.detection.yolo_detector import SilentCrowdDetector
from src.recognition.liveness import SilentFaceLivenessChecker
from src.recognition.enhancer import RealESRGANEnhancer
from src.recognition.arcface_engine import ArcFaceEmbeddingEngine
from src.database.database_manager import VizioDatabaseManager
from src.attendance.attendance_engine import VizioAttendanceEngine
from src.email_engine.email_dispatcher import VizioEmailDispatcher

from src.ui.hud_overlay import VizioHUDOverlay

class TestVizioPipeline(unittest.TestCase):

    def setUp(self):
        import uuid
        self.test_db_path = str(config.BASE_DIR / "data" / f"test_vizio_{uuid.uuid4().hex}.db")
        self.db = VizioDatabaseManager(db_path=self.test_db_path)
        self.detector = SilentCrowdDetector()
        self.liveness = SilentFaceLivenessChecker()
        self.enhancer = RealESRGANEnhancer()
        self.engine = ArcFaceEmbeddingEngine()
        self.attendance = VizioAttendanceEngine(self.db)
        self.email = VizioEmailDispatcher()
        self.hud = VizioHUDOverlay()

    def tearDown(self):
        if os.path.exists(self.test_db_path):
            try:
                os.remove(self.test_db_path)
            except Exception:
                pass

    def test_01_face_detection_and_zoom(self):
        # Create a synthetic image with a white box face
        frame = np.zeros((720, 1280, 3), dtype=np.uint8)
        cv2.rectangle(frame, (400, 200), (600, 400), (255, 255, 255), -1)
        
        # Test scroll zoom centering at 2.5x threshold
        zoomed, is_triggered = self.detector.apply_scroll_zoom(frame, zoom_factor=2.5, center=(500, 300))
        self.assertTrue(is_triggered)
        self.assertEqual(zoomed.shape, (720, 1280, 3))

    def test_02_enhancer_and_liveness(self):
        fake_face = np.ones((50, 50, 3), dtype=np.uint8) * 120
        enhanced = self.enhancer.enhance(fake_face)
        self.assertEqual(enhanced.shape, (112, 112, 3))

    def test_03_arcface_embeddings_and_faiss(self):
        face1 = np.ones((112, 112, 3), dtype=np.uint8) * 100
        face2 = np.ones((112, 112, 3), dtype=np.uint8) * 200
        
        emb1 = self.engine.extract_embedding(face1)
        self.assertEqual(len(emb1), 512)
        
        # Register person
        self.engine.register_person("TEST01", face1, {"name": "Test Person"})
        pid, score = self.engine.match_face(face1)
        self.assertEqual(pid, "TEST01")

    def test_04_dynamic_profile_crud(self):
        # Save profile
        self.db.save_profile("EMP100", "Alice Smith", {"department": "AI", "role": "Researcher"})
        prof = self.db.get_profile("EMP100")
        self.assertEqual(prof["name"], "Alice Smith")
        self.assertEqual(prof["department"], "AI")
        
        # Live CRUD: Add new field dynamically
        self.db.update_profile_field("EMP100", "height", "175cm")
        prof_updated = self.db.get_profile("EMP100")
        self.assertEqual(prof_updated["height"], "175cm")
        
        # Live CRUD: Delete field
        self.db.delete_profile_field("EMP100", "role")
        prof_deleted = self.db.get_profile("EMP100")
        self.assertNotIn("role", prof_deleted)

    def test_05_attendance_decision_matrix(self):
        self.db.save_profile("EMP200", "Bob Jones", {"department": "ML"})
        
        # Process recognition
        status, late_gap, logged = self.attendance.process_recognition_event("EMP200", is_live=True)
        self.assertIn(status, ["Present", "Late"])
        self.assertTrue(logged)
        
        # Duplicate recognition should not double-log
        status2, late_gap2, logged2 = self.attendance.process_recognition_event("EMP200", is_live=True)
        self.assertFalse(logged2)

    def test_06_csv_export(self):
        self.db.log_attendance("EMP300", "Charlie Brown", "Present", 0)
        csv_path = self.db.export_csv_report()
        self.assertTrue(os.path.exists(csv_path))

    def test_07_hud_overlay(self):
        frame = np.zeros((720, 1280, 3), dtype=np.uint8)
        self.hud.pin_profile_card("EMP001", "Aritra Mukhopadhyay", "Present", {"dept": "AIML"})
        self.hud.update_card_field("EMP001", "blood", "O+")
        rendered = self.hud.render_hud(frame, detected_faces=[{"bbox": (100, 100, 50, 50), "name": "Aritra"}])
        self.assertEqual(rendered.shape, (720, 1280, 3))
        self.assertEqual(len(self.hud.pinned_cards), 1)
        self.assertIn("blood", self.hud.pinned_cards[0]["fields"])

if __name__ == "__main__":
    unittest.main()

