"""
Unit Tests for VectorMatcher 512-D ArcFace Cosine Similarity Search Engine
"""

import unittest
import numpy as np
import os
import sys

# Ensure project root is on PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.matcher import VectorMatcher

class TestVectorMatcher(unittest.TestCase):

    def setUp(self):
        self.matcher = VectorMatcher(default_threshold=0.45)

    def test_empty_matcher(self):
        """Test matcher behavior when index is empty"""
        dummy_vec = np.random.randn(512).astype(np.float32)
        res = self.matcher.match(dummy_vec)
        self.assertFalse(res['match'])
        self.assertEqual(res['uid'], 'Unknown')
        self.assertEqual(res['similarity'], 0.0)

    def test_exact_vector_match(self):
        """Test exact match with identical vector returns high confidence"""
        vec1 = np.random.randn(512).astype(np.float32)
        vec1 = vec1 / np.linalg.norm(vec1)
        
        vec2 = np.random.randn(512).astype(np.float32)
        vec2 = vec2 / np.linalg.norm(vec2)
        
        matrix = np.vstack([vec1, vec2])
        metadata = [
            {'student_id': 1, 'uid': 'TNU001', 'name': 'Aritra Mukhopadhyay', 'department': 'CSE-AIML', 'class_name': '3rd Year', 'section': 'A', 'sample_tag': 'primary'},
            {'student_id': 2, 'uid': 'TNU002', 'name': 'John Doe', 'department': 'CSE', 'class_name': '3rd Year', 'section': 'B', 'sample_tag': 'primary'}
        ]
        
        self.matcher.set_index(matrix, metadata)
        
        # Match vec1
        res1 = self.matcher.match(vec1)
        self.assertTrue(res1['match'])
        self.assertEqual(res1['uid'], 'TNU001')
        self.assertEqual(res1['name'], 'Aritra Mukhopadhyay')
        self.assertEqual(res1['department'], 'CSE-AIML')
        self.assertAlmostEqual(res1['similarity'], 1.0, places=4)
        self.assertAlmostEqual(res1['confidence'], 100.0, places=1)
        
        # Match vec2
        res2 = self.matcher.match(vec2)
        self.assertTrue(res2['match'])
        self.assertEqual(res2['uid'], 'TNU002')
        self.assertEqual(res2['name'], 'John Doe')
        self.assertAlmostEqual(res2['similarity'], 1.0, places=4)

    def test_orthogonal_vector_unknown(self):
        """Test orthogonal or distant vector resolves as Unknown when below threshold"""
        vec1 = np.zeros(512, dtype=np.float32)
        vec1[0] = 1.0  # Unit vector along axis 0
        
        vec2 = np.zeros(512, dtype=np.float32)
        vec2[1] = 1.0  # Orthogonal vector along axis 1
        
        metadata = [
            {'student_id': 1, 'uid': 'TNU001', 'name': 'Aritra Mukhopadhyay', 'department': 'CSE-AIML', 'class_name': '3rd Year', 'section': 'A', 'sample_tag': 'primary'}
        ]
        
        self.matcher.set_index(vec1.reshape(1, -1), metadata)
        
        res = self.matcher.match(vec2, similarity_threshold=0.45)
        self.assertFalse(res['match'])
        self.assertEqual(res['uid'], 'Unknown')
        self.assertAlmostEqual(res['similarity'], 0.0, places=4)

if __name__ == '__main__':
    unittest.main()
