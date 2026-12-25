"""
Unit Tests for Student Enrollment & DB Model Embedding Serialization
"""

import unittest
import numpy as np
import os
import sys

# Ensure project root is on PYTHONPATH
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db, Student, StudentEmbedding
from flask import Flask

class TestEnrollmentDB(unittest.TestCase):

    def setUp(self):
        self.app = Flask(__name__)
        self.app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
        self.app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
        db.init_app(self.app)
        
        with self.app.app_context():
            db.create_all()

    def test_student_metadata_and_embedding_serialization(self):
        """Test Student metadata fields (department, class_name, section) and 512-D vector serialization"""
        with self.app.app_context():
            student = Student(
                uid='TNU2023053100029',
                name='Aritra Mukhopadhyay',
                department='CSE-AIML',
                class_name='3rd Year',
                section='A'
            )
            
            # Generate sample 512-D normalized vector
            dummy_vec = np.random.randn(512).astype(np.float32)
            dummy_vec /= np.linalg.norm(dummy_vec)
            
            student.set_embedding(dummy_vec)
            db.session.add(student)
            db.session.commit()
            
            # Retrieve from DB
            retrieved = Student.query.filter_by(uid='TNU2023053100029').first()
            self.assertIsNotNone(retrieved)
            self.assertEqual(retrieved.name, 'Aritra Mukhopadhyay')
            self.assertEqual(retrieved.department, 'CSE-AIML')
            self.assertEqual(retrieved.class_name, '3rd Year')
            self.assertEqual(retrieved.section, 'A')
            
            retrieved_vec = retrieved.get_embedding()
            self.assertIsNotNone(retrieved_vec)
            self.assertEqual(retrieved_vec.shape, (512,))
            np.testing.assert_allclose(retrieved_vec, dummy_vec, rtol=1e-5)

    def test_student_multi_embedding_relation(self):
        """Test StudentEmbedding child table for multi-angle samples"""
        with self.app.app_context():
            student = Student(uid='TNU002', name='John Student', department='ECE', class_name='2nd Year')
            db.session.add(student)
            db.session.commit()
            
            vec1 = np.random.randn(512).astype(np.float32)
            vec1 /= np.linalg.norm(vec1)
            
            vec2 = np.random.randn(512).astype(np.float32)
            vec2 /= np.linalg.norm(vec2)
            
            emb1 = StudentEmbedding(student_id=student.id, sample_tag='front')
            emb1.set_vector(vec1)
            
            emb2 = StudentEmbedding(student_id=student.id, sample_tag='side')
            emb2.set_vector(vec2)
            
            db.session.add_all([emb1, emb2])
            db.session.commit()
            
            retrieved_student = Student.query.filter_by(uid='TNU002').first()
            self.assertEqual(len(retrieved_student.face_embeddings), 2)
            
            tags = [e.sample_tag for e in retrieved_student.face_embeddings]
            self.assertIn('front', tags)
            self.assertIn('side', tags)

if __name__ == '__main__':
    unittest.main()
