"""
Student Attendance System Using Facial Recognition
Main Entry Point

Features:
- Face recognition for automatic attendance marking
- Blink detection for liveness verification (anti-spoofing)
- Voice announcements for attendance confirmation
- Daily report generation with CSV export
- Modern dark-themed GUI

Author: Student Project
Version: 1.0
"""

import sys
import os

# Ensure the project directory is in the path
project_dir = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, project_dir)

# Import configuration to initialize directories
import config

def check_dependencies():
    """Check if all required dependencies are installed"""
    missing = []
    
    try:
        import cv2
        # Check if LBPH recognizer is available (requires opencv-contrib)
        if not hasattr(cv2, 'face'):
            missing.append("opencv-contrib-python")
    except ImportError:
        missing.append("opencv-python")
        missing.append("opencv-contrib-python")
    
    try:
        import customtkinter
    except ImportError:
        missing.append("customtkinter")
    
    try:
        import pyttsx3
    except ImportError:
        missing.append("pyttsx3")
    
    try:
        import pandas
    except ImportError:
        missing.append("pandas")
    
    try:
        import numpy
    except ImportError:
        missing.append("numpy")
    
    try:
        from PIL import Image
    except ImportError:
        missing.append("Pillow")
    
    if missing:
        print("=" * 50)
        print("Missing Dependencies Detected!")
        print("=" * 50)
        print("\nPlease install the following packages:")
        print(f"\n  pip install {' '.join(missing)}")
        print("\nOr install all dependencies at once:")
        print(f"\n  pip install -r requirements.txt")
        print("\n" + "=" * 50)
        return False
    
    return True


def main():
    """Main application entry point"""
    print("=" * 50)
    print("  Student Attendance System")
    print("  Using Facial Recognition")
    print("=" * 50)
    print("\nChecking dependencies...")
    
    if not check_dependencies():
        input("\nPress Enter to exit...")
        sys.exit(1)
    
    print("All dependencies found!")
    print("\nStarting application...")
    
    # Import and run the main window
    from gui.main_window import MainWindow
    
    # Create and run the application
    app = MainWindow()
    
    # Center the window on screen
    app.update_idletasks()
    width = app.winfo_width()
    height = app.winfo_height()
    screen_width = app.winfo_screenwidth()
    screen_height = app.winfo_screenheight()
    x = (screen_width - width) // 2
    y = (screen_height - height) // 2
    app.geometry(f"+{x}+{y}")
    
    # Run the main loop
    app.mainloop()


if __name__ == "__main__":
    main()
