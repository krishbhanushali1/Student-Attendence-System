"""
Liveness Detector Module
Implements blink detection to prevent photo spoofing attacks
Uses Eye Aspect Ratio (EAR) algorithm
"""
import cv2
import numpy as np
from typing import Tuple, List, Optional
import time
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import EYE_AR_THRESHOLD, EYE_AR_CONSEC_FRAMES, REQUIRED_BLINKS, LIVENESS_TIMEOUT

# Try to import dlib, fall back to OpenCV if not available
try:
    import dlib
    DLIB_AVAILABLE = True
    # Load the facial landmark predictor
    PREDICTOR_PATH = os.path.join(os.path.dirname(__file__), "shape_predictor_68_face_landmarks.dat")
except ImportError:
    DLIB_AVAILABLE = False


class LivenessDetector:
    """
    Detects liveness using blink detection
    Uses Eye Aspect Ratio (EAR) to detect blinks
    """
    
    def __init__(self):
        self.blink_count = 0
        self.frame_count = 0
        self.eye_closed = False
        self.last_ear = 0
        self.start_time = None
        
        # OpenCV face and eye detectors (fallback)
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
        )
        self.eye_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + 'haarcascade_eye.xml'
        )
        
        # Dlib detector and predictor (if available)
        if DLIB_AVAILABLE and os.path.exists(PREDICTOR_PATH):
            self.detector = dlib.get_frontal_face_detector()
            self.predictor = dlib.shape_predictor(PREDICTOR_PATH)
            self.use_dlib = True
        else:
            self.use_dlib = False
        
        # Eye landmark indices for 68-point model
        self.LEFT_EYE_INDICES = list(range(36, 42))
        self.RIGHT_EYE_INDICES = list(range(42, 48))
    
    def reset(self):
        """Reset the liveness detector state"""
        self.blink_count = 0
        self.frame_count = 0
        self.eye_closed = False
        self.last_ear = 0
        self.start_time = time.time()
    
    def calculate_ear(self, eye_points: np.ndarray) -> float:
        """
        Calculate Eye Aspect Ratio (EAR)
        
        EAR = (||p2-p6|| + ||p3-p5||) / (2 * ||p1-p4||)
        
        Where p1-p6 are the 6 landmarks around the eye
        """
        # Compute euclidean distances
        A = np.linalg.norm(eye_points[1] - eye_points[5])
        B = np.linalg.norm(eye_points[2] - eye_points[4])
        C = np.linalg.norm(eye_points[0] - eye_points[3])
        
        # Calculate EAR
        ear = (A + B) / (2.0 * C) if C > 0 else 0
        return ear
    
    def get_eye_landmarks(self, gray: np.ndarray, face_rect) -> Tuple[Optional[np.ndarray], Optional[np.ndarray]]:
        """Get eye landmarks using dlib predictor"""
        if not self.use_dlib:
            return None, None
        
        shape = self.predictor(gray, face_rect)
        
        # Extract left eye landmarks
        left_eye = np.array([
            (shape.part(i).x, shape.part(i).y) 
            for i in self.LEFT_EYE_INDICES
        ])
        
        # Extract right eye landmarks
        right_eye = np.array([
            (shape.part(i).x, shape.part(i).y) 
            for i in self.RIGHT_EYE_INDICES
        ])
        
        return left_eye, right_eye
    
    def detect_blink_opencv(self, frame: np.ndarray) -> Tuple[bool, int, float]:
        """
        Fallback blink detection using OpenCV
        Less accurate but doesn't require dlib predictor
        
        Returns:
            (blink_detected_this_frame, total_blinks, ear_value)
        """
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.face_cascade.detectMultiScale(gray, 1.3, 5)
        
        blink_detected = False
        avg_ear = 0.5  # Default value
        
        for (x, y, w, h) in faces:
            roi_gray = gray[y:y+h, x:x+w]
            eyes = self.eye_cascade.detectMultiScale(roi_gray, 1.1, 3)
            
            # If no eyes detected (closed), it might be a blink
            if len(eyes) < 2:
                if not self.eye_closed:
                    self.frame_count += 1
                    if self.frame_count >= EYE_AR_CONSEC_FRAMES:
                        self.eye_closed = True
                        avg_ear = 0.15  # Simulated low EAR
            else:
                if self.eye_closed:
                    self.blink_count += 1
                    blink_detected = True
                    self.eye_closed = False
                self.frame_count = 0
                avg_ear = 0.35  # Simulated normal EAR
            
            break  # Process only first face
        
        return blink_detected, self.blink_count, avg_ear
    
    def detect_blink(self, frame: np.ndarray) -> Tuple[bool, int, float]:
        """
        Detect blink in the current frame
        
        Returns:
            (blink_detected_this_frame, total_blinks, ear_value)
        """
        if not self.use_dlib:
            return self.detect_blink_opencv(frame)
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.detector(gray, 0)
        
        blink_detected = False
        avg_ear = 0.5  # Default
        
        for face in faces:
            left_eye, right_eye = self.get_eye_landmarks(gray, face)
            
            if left_eye is None or right_eye is None:
                continue
            
            # Calculate EAR for both eyes
            left_ear = self.calculate_ear(left_eye)
            right_ear = self.calculate_ear(right_eye)
            avg_ear = (left_ear + right_ear) / 2.0
            
            # Check for blink
            if avg_ear < EYE_AR_THRESHOLD:
                self.frame_count += 1
            else:
                if self.frame_count >= EYE_AR_CONSEC_FRAMES:
                    self.blink_count += 1
                    blink_detected = True
                self.frame_count = 0
            
            break  # Process only first face
        
        self.last_ear = avg_ear
        return blink_detected, self.blink_count, avg_ear
    
    def verify_liveness(self, blink_count: int, time_elapsed: float) -> Tuple[bool, str]:
        """
        Check if liveness requirements are met
        
        Returns:
            (is_live, status_message)
        """
        if blink_count >= REQUIRED_BLINKS:
            return True, "Liveness verified!"
        
        if time_elapsed > LIVENESS_TIMEOUT:
            return False, "Timeout! Please try again."
        
        remaining = REQUIRED_BLINKS - blink_count
        return False, f"Please blink {remaining} more time(s)"
    
    def get_time_remaining(self) -> float:
        """Get remaining time for liveness check"""
        if self.start_time is None:
            return LIVENESS_TIMEOUT
        elapsed = time.time() - self.start_time
        return max(0, LIVENESS_TIMEOUT - elapsed)
    
    def is_timeout(self) -> bool:
        """Check if liveness check has timed out"""
        if self.start_time is None:
            return False
        return (time.time() - self.start_time) > LIVENESS_TIMEOUT
    
    def draw_eye_landmarks(self, frame: np.ndarray) -> np.ndarray:
        """Draw eye landmarks on frame for visualization"""
        if not self.use_dlib:
            return frame
        
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = self.detector(gray, 0)
        
        for face in faces:
            left_eye, right_eye = self.get_eye_landmarks(gray, face)
            
            if left_eye is not None:
                for point in left_eye:
                    cv2.circle(frame, tuple(point), 2, (0, 255, 0), -1)
            
            if right_eye is not None:
                for point in right_eye:
                    cv2.circle(frame, tuple(point), 2, (0, 255, 0), -1)
        
        return frame
