"""
Unit Tests for InsightFaceEngine
"""

import unittest
import numpy as np
import os
import sys

# Ensure project root is on PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.face_engine import InsightFaceEngine

class TestInsightFaceEngine(unittest.TestCase):

    def test_engine_initialization(self):
        """Test engine instance creation"""
        engine = InsightFaceEngine(model_name='buffalo_l')
        self.assertIsNotNone(engine)

    def test_empty_image_input(self):
        """Test engine handles empty/None frame without throwing errors"""
        engine = InsightFaceEngine(model_name='buffalo_l')
        if engine.is_available():
            empty_frame = np.zeros((100, 100, 3), dtype=np.uint8)
            faces = engine.detect_and_embed(empty_frame)
            self.assertIsInstance(faces, list)
            self.assertEqual(len(faces), 0)

if __name__ == '__main__':
    unittest.main()
