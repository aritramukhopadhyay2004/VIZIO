"""
Face Recognition Trainer
This script trains the LBPH face recognizer using student images
stored in folders named as "UID_NAME"
"""

import cv2
import numpy as np
import os
from os.path import join

def train_face_recognizer(training_folder='face datas'):
    """
    Train the face recognizer using images from subfolders.
    Each subfolder should be named as "UID_NAME" (e.g., "TNU2023053100029_Aritra Mukhopadhyay")
    
    Args:
        training_folder: Path to the folder containing student images
    Returns:
        trained recognizer and label mappings
    """
    
    if not os.path.exists(training_folder):
        print(f"Error: Training folder '{training_folder}' not found!")
        return None
    
    if not os.path.exists(training_folder):
        print(f"Error: Training folder not found!")
        return
    
    # Initialize LBPH face recognizer
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    
    # Load Haar Cascade for face detection
    face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
    
    faces = []
    labels = []
    label_names = {}
    id_to_name = {}
    
    # Iterate through each student's folder
    for folder_name in os.listdir(training_folder):
        folder_path = join(training_folder, folder_name)
        
        if not os.path.isdir(folder_path):
            continue
        
        # Parse UID and Name from folder name
        # Format: "UID_NAME" e.g., "TNU2023053100029_Aritra Mukhopadhyay"
        parts = folder_name.split('_', 1)
        if len(parts) < 2:
            print(f"Skipping folder '{folder_name}': Incorrect format (should be UID_NAME)")
            continue
        
        uid = parts[0]
        student_name = parts[1]
        
        # Assign numeric label
        label_id = len(label_names)
        label_names[label_id] = uid
        id_to_name[uid] = student_name
        
        print(f"Processing images for: {student_name} (UID: {uid})")
        
        # Process each image in the folder
        for image_name in os.listdir(folder_path):
            image_path = join(folder_path, image_name)
            
            # Read the image
            image = cv2.imread(image_path)
            if image is None:
                continue
            
            # Convert to grayscale
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            
            # Detect faces in the image
            detected_faces = face_cascade.detectMultiScale(
                gray,
                scaleFactor=1.1,
                minNeighbors=5,
                minSize=(30, 30)
            )
            
            # Extract and store each detected face
            for (x, y, w, h) in detected_faces:
                face_region = gray[y:y+h, x:x+w]
                faces.append(face_region)
                labels.append(label_id)
        
        print(f"  -> Found {len([l for l in labels if l == label_id])} face samples")
    
    # Train the recognizer
    print(f"\nTraining recognizer with {len(faces)} total face samples...")
    recognizer.train(faces, np.array(labels))
    
    # Save the trained model
    recognizer.save('face_model.yml')
    
    # Save label mappings
    np.save('label_mappings.npy', label_names)
    np.save('id_to_name.npy', id_to_name)
    
    print("\nTraining complete!")
    print(f"Model saved as: face_model.yml")
    print(f"Total students trained: {len(label_names)}")
    
    return recognizer, label_names, id_to_name


if __name__ == "__main__":
    # Check if face datas folder exists
    if not os.path.exists('face datas'):
        print("Error: 'face datas' folder not found!")
        print("Please create a 'face datas' folder with subfolders named 'UID_NAME'")
        print("Example: 'TNU2023053100029_Aritra Mukhopadhyay'")
        exit(1)
    
    print("="*50)
    print("Face Recognition Training System")
    print("="*50)
    
    train_face_recognizer('face datas')
