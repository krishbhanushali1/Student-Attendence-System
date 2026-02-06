"""
Student Manager Module
Handles student registration and management
"""
import os
import pandas as pd
from typing import List, Dict, Tuple, Optional
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import STUDENTS_CSV, STUDENTS_DIR


class StudentManager:
    """Manages student database"""
    
    def __init__(self, face_recognition_module):
        self.face_module = face_recognition_module
        self._ensure_file_exists()
    
    def _ensure_file_exists(self):
        """Ensure the students CSV file exists"""
        if not os.path.exists(STUDENTS_CSV):
            df = pd.DataFrame(columns=['StudentID', 'Name', 'Email', 'Phone', 'RegisteredDate'])
            df.to_csv(STUDENTS_CSV, index=False)
    
    def add_student(self, student_id: str, name: str, image, email: str = "", phone: str = "") -> Tuple[bool, str]:
        """
        Register a new student
        
        Args:
            student_id: Unique student ID
            name: Student name
            image: Face image (numpy array)
            email: Optional email
            phone: Optional phone number
        
        Returns:
            (success, message) tuple
        """
        # Validate input
        if not student_id or not name:
            return False, "Student ID and Name are required"
        
        # Check for duplicate ID
        students_df = pd.read_csv(STUDENTS_CSV)
        if str(student_id) in students_df['StudentID'].astype(str).values:
            return False, f"Student ID {student_id} already exists"
        
        # Add face encoding
        success, message = self.face_module.add_student(student_id, name, image)
        
        if not success:
            return False, message
        
        # Add to CSV database
        from datetime import datetime
        new_record = pd.DataFrame([{
            'StudentID': student_id,
            'Name': name,
            'Email': email,
            'Phone': phone,
            'RegisteredDate': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }])
        
        students_df = pd.concat([students_df, new_record], ignore_index=True)
        students_df.to_csv(STUDENTS_CSV, index=False)
        
        return True, f"Successfully registered {name}"
    
    def add_student_multi(self, student_id: str, name: str, images: list, email: str = "", phone: str = "") -> Tuple[bool, str]:
        """
        Register a new student with multiple face images
        
        Args:
            student_id: Unique student ID
            name: Student name
            images: List of face images (numpy arrays)
            email: Optional email
            phone: Optional phone number
        
        Returns:
            (success, message) tuple
        """
        # Validate input
        if not student_id or not name:
            return False, "Student ID and Name are required"
        
        if not images or len(images) == 0:
            return False, "At least one image is required"
        
        # Check for duplicate ID
        students_df = pd.read_csv(STUDENTS_CSV)
        if str(student_id) in students_df['StudentID'].astype(str).values:
            return False, f"Student ID {student_id} already exists"
        
        # Add face encodings (with multiple images)
        success, message = self.face_module.add_student_multi(student_id, name, images)
        
        if not success:
            return False, message
        
        # Add to CSV database
        from datetime import datetime
        new_record = pd.DataFrame([{
            'StudentID': student_id,
            'Name': name,
            'Email': email,
            'Phone': phone,
            'RegisteredDate': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }])
        
        students_df = pd.concat([students_df, new_record], ignore_index=True)
        students_df.to_csv(STUDENTS_CSV, index=False)
        
        return True, f"Successfully registered {name} with {len(images)} photos"
    
    def remove_student(self, student_id: str) -> Tuple[bool, str]:
        """
        Remove a student from the system
        
        Args:
            student_id: Student ID to remove
        
        Returns:
            (success, message) tuple
        """
        # Remove from face recognition
        success, message = self.face_module.remove_student(student_id)
        
        if not success:
            return False, message
        
        # Remove from CSV
        students_df = pd.read_csv(STUDENTS_CSV)
        students_df = students_df[students_df['StudentID'].astype(str) != str(student_id)]
        students_df.to_csv(STUDENTS_CSV, index=False)
        
        return True, message
    
    def get_student(self, student_id: str) -> Optional[Dict]:
        """Get student details by ID"""
        students_df = pd.read_csv(STUDENTS_CSV)
        record = students_df[students_df['StudentID'].astype(str) == str(student_id)]
        
        if record.empty:
            return None
        
        return record.iloc[0].to_dict()
    
    def get_all_students(self) -> List[Dict]:
        """Get all registered students"""
        if not os.path.exists(STUDENTS_CSV):
            return []
        
        students_df = pd.read_csv(STUDENTS_CSV)
        return students_df.to_dict('records')
    
    def get_student_count(self) -> int:
        """Get total number of registered students"""
        if not os.path.exists(STUDENTS_CSV):
            return 0
        
        students_df = pd.read_csv(STUDENTS_CSV)
        return len(students_df)
    
    def update_student(self, student_id: str, name: str = None, email: str = None, phone: str = None) -> Tuple[bool, str]:
        """Update student information (not face)"""
        students_df = pd.read_csv(STUDENTS_CSV)
        mask = students_df['StudentID'].astype(str) == str(student_id)
        
        if not mask.any():
            return False, f"Student ID {student_id} not found"
        
        if name:
            students_df.loc[mask, 'Name'] = name
        if email is not None:
            students_df.loc[mask, 'Email'] = email
        if phone is not None:
            students_df.loc[mask, 'Phone'] = phone
        
        students_df.to_csv(STUDENTS_CSV, index=False)
        return True, "Student information updated"
    
    def search_students(self, query: str) -> List[Dict]:
        """Search students by name or ID"""
        students_df = pd.read_csv(STUDENTS_CSV)
        query = query.lower()
        
        mask = (
            students_df['StudentID'].astype(str).str.lower().str.contains(query) |
            students_df['Name'].astype(str).str.lower().str.contains(query)
        )
        
        return students_df[mask].to_dict('records')
    
    def get_student_image_path(self, student_id: str) -> Optional[str]:
        """Get the path to a student's face image"""
        for file in os.listdir(STUDENTS_DIR):
            if file.startswith(f"{student_id}_"):
                return os.path.join(STUDENTS_DIR, file)
        return None
