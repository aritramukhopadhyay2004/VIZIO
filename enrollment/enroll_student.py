"""
Student Enrollment Service
Extracts 512-D ArcFace embeddings for student images and registers identity metadata
(UID, Name, Department, Class, Section) into database without retraining models.
"""

import os
import sys
import cv2
import numpy as np
import argparse
from typing import List, Optional, Dict, Any

# Ensure project root is on PYTHONPATH
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from database import db, Student, StudentEmbedding
from src.face_engine import get_face_engine

def enroll_student(app, uid: str, name: str, department: str = "", class_name: str = "", 
                   batch: str = "", course_duration: str = "", section: str = "", 
                   email: Optional[str] = None, image_paths: Optional[List[str]] = None) -> Optional[Student]:
    """
    Enroll or update a student identity with 512-D face embeddings.
    
    Args:
        app: Flask application instance
        uid: Unique Student Identification Number (e.g., 'TNU2023053100029')
        name: Student Full Name
        department: Academic Department (e.g., 'CSE-AIML')
        class_name: Class Name / Year (e.g., 'B.TECH CSE 3rd Year')
        batch: Academic Batch (e.g., '2023-2027')
        course_duration: Duration of Course (e.g., '4 Years')
        section: Section (e.g., 'A')
        email: Optional email address
        image_paths: List of filepaths to student photo samples
        
    Returns:
        Updated or created Student model instance
    """
    engine = get_face_engine()
    
    embeddings = []
    valid_image_count = 0
    
    if image_paths:
        for img_path in image_paths:
            if not os.path.exists(img_path):
                print(f"[Enrollment] Warning: Image file not found: {img_path}")
                continue
                
            img = cv2.imread(img_path)
            if img is None:
                print(f"[Enrollment] Warning: Unable to read image: {img_path}")
                continue
                
            emb = engine.extract_single_face_embedding(img)
            if emb is not None:
                embeddings.append(emb)
                valid_image_count += 1
            else:
                print(f"[Enrollment] Warning: No face detected in {img_path}")

    if not embeddings:
        print(f"[Enrollment] Warning: No valid face embeddings extracted for student {name} ({uid}).")

    with app.app_context():
        # Query existing student or create new record
        student = Student.query.filter_by(uid=uid).first()
        if not student:
            student = Student(uid=uid, name=name)
            db.session.add(student)
            
        student.name = name
        if email:
            student.email = email
        student.department = department
        student.class_name = class_name
        student.batch = batch
        student.course_duration = course_duration
        student.section = section
        student.status = 'active'
        
        # Calculate primary average 512-D vector if embeddings present
        if embeddings:
            avg_emb = np.mean(embeddings, axis=0)
            norm = np.linalg.norm(avg_emb)
            if norm > 1e-6:
                avg_emb = avg_emb / norm
            student.set_embedding(avg_emb)
            
            # Clear old multi-sample embeddings and save new ones
            StudentEmbedding.query.filter_by(student_id=student.id).delete()
            
            tags = ['front', 'left', 'right', 'smiling', 'classroom']
            for i, emb in enumerate(embeddings):
                tag = tags[i] if i < len(tags) else f"sample_{i+1}"
                sub_emb = StudentEmbedding(student_id=student.id, sample_tag=tag)
                sub_emb.set_vector(emb)
                db.session.add(sub_emb)

        db.session.commit()
        print(f"[Enrollment] Successfully enrolled: {name} (UID: {uid}) | Dept: {department} | Samples: {valid_image_count}")
        return student


def enroll_from_directory(app, root_folder: str = 'face datas') -> int:
    """
    Bulk enroll students from folder structure.
    Supports folders named 'UID_NAME' (e.g. 'TNU2023053100029_Aritra Mukhopadhyay')
    or containing images.
    
    Args:
        app: Flask application instance
        root_folder: Path to directory containing student folders
        
    Returns:
        Number of enrolled students
    """
    if not os.path.exists(root_folder):
        print(f"[Enrollment] Directory '{root_folder}' not found.")
        return 0
        
    print(f"[Enrollment] Bulk enrolling students from directory: {root_folder}")
    enrolled_count = 0
    
    for folder_name in os.listdir(root_folder):
        folder_path = os.path.join(root_folder, folder_name)
        if not os.path.isdir(folder_path):
            continue
            
        parts = folder_name.split('_', 1)
        if len(parts) >= 2:
            uid = parts[0].strip()
            name = parts[1].strip()
        else:
            uid = f"STU_{folder_name}"
            name = folder_name
            
        image_paths = []
        for file in os.listdir(folder_path):
            if file.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.webp')):
                image_paths.append(os.path.join(folder_path, file))
                
        if image_paths:
            enroll_student(app=app, uid=uid, name=name, department="CSE-AIML", 
                           class_name="3rd Year", section="A", image_paths=image_paths)
            enrolled_count += 1
            
    print(f"[Enrollment] Bulk enrollment completed: {enrolled_count} total students enrolled.")
    return enrolled_count


if __name__ == '__main__':
    from app import app
    parser = argparse.ArgumentParser(description="InsightFace Student Identity Enrollment Service")
    parser.add_argument('--dir', type=str, default='face datas', help="Directory containing student folders named 'UID_NAME'")
    parser.add_argument('--uid', type=str, help="Single student UID")
    parser.add_argument('--name', type=str, help="Single student Name")
    parser.add_argument('--dept', type=str, default="CSE", help="Department")
    parser.add_argument('--class_name', type=str, default="3rd Year", help="Class Name")
    parser.add_argument('--images', nargs='+', help="Photo image filepaths for single student")
    
    args = parser.parse_args()
    
    if args.uid and args.name:
        enroll_student(app, uid=args.uid, name=args.name, department=args.dept, 
                       class_name=args.class_name, image_paths=args.images)
    else:
        enroll_from_directory(app, root_folder=args.dir)
