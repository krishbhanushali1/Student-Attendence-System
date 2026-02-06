"""
Configuration settings for the Student Attendance System
"""
import os

# Base directory
BASE_DIR = os.path.dirname(os.path.abspath(__file__))

# Data directories
DATA_DIR = os.path.join(BASE_DIR, "data")
STUDENTS_DIR = os.path.join(DATA_DIR, "students")
ATTENDANCE_DIR = os.path.join(DATA_DIR, "attendance")

# Data files
STUDENTS_CSV = os.path.join(DATA_DIR, "students.csv")
ENCODINGS_FILE = os.path.join(DATA_DIR, "encodings.pkl")

# Face Recognition Settings
FACE_RECOGNITION_TOLERANCE = 0.5  # Lower = more strict matching
FACE_DETECTION_MODEL = "hog"  # "hog" is faster, "cnn" is more accurate

# Liveness Detection Settings
EYE_AR_THRESHOLD = 0.25  # Eye Aspect Ratio threshold for blink
EYE_AR_CONSEC_FRAMES = 2  # Consecutive frames for blink detection
REQUIRED_BLINKS = 2  # Number of blinks required for liveness check
LIVENESS_TIMEOUT = 15  # Seconds to complete liveness check

# Webcam Settings
CAMERA_INDEX = 0  # Default camera
FRAME_WIDTH = 640
FRAME_HEIGHT = 480

# GUI Colors (Modern Dark Theme)
COLORS = {
    "primary": "#1f538d",
    "primary_hover": "#14375e",
    "secondary": "#2d2d2d",
    "background": "#1a1a2e",
    "surface": "#16213e",
    "text": "#ffffff",
    "text_secondary": "#a0a0a0",
    "success": "#00d26a",
    "error": "#ff4757",
    "warning": "#ffa502",
    "accent": "#0f3460"
}

# Voice Settings
VOICE_RATE = 150  # Words per minute
VOICE_VOLUME = 1.0  # 0.0 to 1.0

# Create directories if they don't exist
def init_directories():
    """Create necessary directories for the application"""
    directories = [DATA_DIR, STUDENTS_DIR, ATTENDANCE_DIR]
    for directory in directories:
        os.makedirs(directory, exist_ok=True)

# Initialize directories when config is imported
init_directories()
