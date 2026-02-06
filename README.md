# Student Attendance System with Face Recognition

## Overview
A modern Student Attendance System built with Python, using facial recognition to automatically mark attendance. The application features a futuristic UI with a robot mascot, real-time face detection, and comprehensive reporting.

## Features
-   **Facial Recognition**: Automatically detects and recognizes registered students.
-   **Liveness Detection**: Prevents spoofing (photo attacks) by requiring eye blinks.
-   **Modern Dashboard**: Glassmorphic stats cards and an animated robot mascot.
-   **Voice Announcements**: Audible confirmation when attendance is marked.
-   **Reporting**: Generate daily attendance reports and export to CSV.
-   **Management**: Easy-to-use interface to register, edit, and delete students.

## Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/yourusername/student-attendance-system.git
    cd student-attendance-system
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

## Usage

1.  Run the application:
    ```bash
    python main.py
    ```

2.  **Register Students**: Go to the "Register Student" page to add face data.
3.  **Mark Attendance**: Go to "Mark Attendance" to start the camera feed.
4.  **View Reports**: Check attendance statistics in the "View Attendance" or "Reports" section.

## Technology Stack
-   **Python 3.11**
-   **CustomTkinter** (UI)
-   **OpenCV** (Face Detection)
-   **Pandas** (Data Management)
-   **Pyttsx3** (Text-to-Speech)

## License
[MIT License](LICENSE)
