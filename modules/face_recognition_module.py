"""
Face Recognition Module
Handles face detection, encoding, and recognition using OpenCV
(Alternative implementation without dlib/face_recognition library)
"""
import os
import pickle
import cv2
import numpy as np
from typing import List, Tuple, Optional, Dict
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import (
    STUDENTS_DIR, ENCODINGS_FILE, 
    FACE_RECOGNITION_TOLERANCE, FACE_DETECTION_MODEL
)


class FaceRecognitionModule:
    """
    Face Recognition using OpenCV's LBPH (Local Binary Patterns Histograms)
    This is a simpler alternative that doesn't require dlib
    """
    
    def __init__(self):
        self.known_names: List[str] = []
        self.known_ids: List[str] = []
        
        # Face detector using Haar Cascade
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        
        # LBPH Face Recognizer
        self.recognizer = cv2.face.LBPHFaceRecognizer_create()
        self.is_trained = False
        
        # Load existing data
        self.load_encodings()
    
    def load_encodings(self) -> bool:
        """Load saved face data from pickle file"""
        if os.path.exists(ENCODINGS_FILE):
            try:
                with open(ENCODINGS_FILE, 'rb') as f:
                    data = pickle.load(f)
                    self.known_names = data.get('names', [])
                    self.known_ids = data.get('ids', [])
                
                # Load trained recognizer if exists
                recognizer_path = ENCODINGS_FILE.replace('.pkl', '_model.yml')
                if os.path.exists(recognizer_path) and len(self.known_ids) > 0:
                    self.recognizer.read(recognizer_path)
                    self.is_trained = True
                
                return True
            except Exception as e:
                print(f"Error loading encodings: {e}")
                return False
        return False
    
    def save_encodings(self) -> bool:
        """Save face data to pickle file"""
        try:
            data = {
                'names': self.known_names,
                'ids': self.known_ids
            }
            with open(ENCODINGS_FILE, 'wb') as f:
                pickle.dump(data, f)
            
            # Save trained model
            if self.is_trained:
                recognizer_path = ENCODINGS_FILE.replace('.pkl', '_model.yml')
                self.recognizer.write(recognizer_path)
            
            return True
        except Exception as e:
            print(f"Error saving encodings: {e}")
            return False
    
    def _retrain_recognizer(self):
        """Retrain the LBPH recognizer with all saved faces (supports multiple images per student)"""
        faces = []
        labels = []
        
        for idx, student_id in enumerate(self.known_ids):
            # Find ALL images for this student (supports multiple images)
            for file in os.listdir(STUDENTS_DIR):
                if file.startswith(f"{student_id}_") and file.endswith('.jpg'):
                    img_path = os.path.join(STUDENTS_DIR, file)
                    img = cv2.imread(img_path, cv2.IMREAD_GRAYSCALE)
                    if img is not None:
                        # Detect face in image
                        detected_faces = self.face_cascade.detectMultiScale(
                            img, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50)
                        )
                        for (x, y, w, h) in detected_faces:
                            face_roi = img[y:y+h, x:x+w]
                            face_roi = cv2.resize(face_roi, (100, 100))
                            faces.append(face_roi)
                            labels.append(idx)
        
        if len(faces) > 0:
            self.recognizer = cv2.face.LBPHFaceRecognizer_create()
            self.recognizer.train(faces, np.array(labels))
            self.is_trained = True
    
    def detect_faces(self, frame: np.ndarray) -> List[Tuple[int, int, int, int]]:
        """
        Detect faces in a frame using Haar Cascade
        
        Returns:
            List of (top, right, bottom, left) tuples for each face
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, 
            scaleFactor=1.1, 
            minNeighbors=5, 
            minSize=(60, 60)
        )
        
        # Convert from (x, y, w, h) to (top, right, bottom, left)
        result = []
        for (x, y, w, h) in faces:
            result.append((y, x + w, y + h, x))
        
        return result
    
    def add_student(self, student_id: str, name: str, image: np.ndarray) -> Tuple[bool, str]:
        """
        Add a new student's face (single image)
        
        Args:
            student_id: Unique student ID
            name: Student name
            image: Face image (BGR)
        
        Returns:
            (success, message) tuple
        """
        # Check if student already exists
        if student_id in self.known_ids:
            return False, f"Student with ID {student_id} already exists"
        
        # Detect face
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50)
        )
        
        if len(faces) == 0:
            return False, "No face detected in the image. Please try again."
        
        # Save the image
        image_path = os.path.join(STUDENTS_DIR, f"{student_id}_{name.replace(' ', '_')}.jpg")
        cv2.imwrite(image_path, image)
        
        # Add to known faces
        self.known_names.append(name)
        self.known_ids.append(student_id)
        
        # Retrain recognizer
        self._retrain_recognizer()
        
        # Save data
        self.save_encodings()
        
        return True, f"Successfully registered {name}"
    
    def add_student_multi(self, student_id: str, name: str, images: list) -> Tuple[bool, str]:
        """
        Add a new student with multiple face images for better recognition
        
        Args:
            student_id: Unique student ID
            name: Student name
            images: List of face images (BGR numpy arrays)
        
        Returns:
            (success, message) tuple
        """
        # Check if student already exists
        if student_id in self.known_ids:
            return False, f"Student with ID {student_id} already exists"
        
        if not images or len(images) == 0:
            return False, "No images provided"
        
        # Save all images with index
        saved_count = 0
        for i, image in enumerate(images):
            # Detect face
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
            faces = self.face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(50, 50)
            )
            
            if len(faces) > 0:
                # Save the image with index
                safe_name = name.replace(' ', '_')
                image_path = os.path.join(STUDENTS_DIR, f"{student_id}_{safe_name}_{i+1}.jpg")
                cv2.imwrite(image_path, image)
                saved_count += 1
        
        if saved_count == 0:
            return False, "No faces detected in any image. Please try again."
        
        # Add to known faces
        self.known_names.append(name)
        self.known_ids.append(student_id)
        
        # Retrain recognizer with all images
        self._retrain_recognizer()
        
        # Save data
        self.save_encodings()
        
        return True, f"Successfully registered {name} with {saved_count} photos"
    
    def remove_student(self, student_id: str) -> Tuple[bool, str]:
        """Remove a student from the database"""
        if student_id not in self.known_ids:
            return False, f"Student with ID {student_id} not found"
        
        index = self.known_ids.index(student_id)
        name = self.known_names[index]
        
        # Remove from lists
        self.known_names.pop(index)
        self.known_ids.pop(index)
        
        # Remove ALL image files for this student
        for file in os.listdir(STUDENTS_DIR):
            if file.startswith(f"{student_id}_"):
                os.remove(os.path.join(STUDENTS_DIR, file))
        
        # Retrain recognizer
        if len(self.known_ids) > 0:
            self._retrain_recognizer()
        else:
            self.is_trained = False
        
        # Save updated data
        self.save_encodings()
        
        return True, f"Successfully removed {name}"
    
    def recognize_face(self, frame: np.ndarray) -> List[Dict]:
        """
        Recognize faces in a frame
        
        Returns:
            List of dictionaries with 'id', 'name', 'location', 'confidence'
        """
        results = []
        
        if not self.is_trained or len(self.known_ids) == 0:
            # Just detect faces without recognition
            locations = self.detect_faces(frame)
            for loc in locations:
                results.append({
                    'id': None,
                    'name': 'Unknown',
                    'location': loc,
                    'confidence': 0
                })
            return results
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(
            gray, scaleFactor=1.1, minNeighbors=5, minSize=(60, 60)
        )
        
        for (x, y, w, h) in faces:
            face_roi = gray[y:y+h, x:x+w]
            face_roi = cv2.resize(face_roi, (100, 100))
            
            try:
                label, confidence = self.recognizer.predict(face_roi)
                
                # LBPH confidence: lower is better, typically 0-100 for good match
                # Convert to 0-1 scale where higher is better
                normalized_confidence = max(0, 1 - (confidence / 100))
                
                # Threshold for recognition (confidence < 70 is usually good match)
                if confidence < 70:
                    results.append({
                        'id': self.known_ids[label],
                        'name': self.known_names[label],
                        'location': (y, x + w, y + h, x),
                        'confidence': normalized_confidence
                    })
                else:
                    results.append({
                        'id': None,
                        'name': 'Unknown',
                        'location': (y, x + w, y + h, x),
                        'confidence': 0
                    })
            except Exception as e:
                print(f"Recognition error: {e}")
                results.append({
                    'id': None,
                    'name': 'Unknown',
                    'location': (y, x + w, y + h, x),
                    'confidence': 0
                })
        
        return results
    
    def get_all_students(self) -> List[Dict]:
        """Get list of all registered students"""
        students = []
        for i in range(len(self.known_ids)):
            students.append({
                'id': self.known_ids[i],
                'name': self.known_names[i]
            })
        return students
    
    def get_student_count(self) -> int:
        """Get total number of registered students"""
        return len(self.known_ids)
