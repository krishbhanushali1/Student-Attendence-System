"""
Mark Attendance Page
Live camera feed with face recognition and liveness detection
AUTO-MARKS ATTENDANCE after liveness verification
"""
import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import threading
import time
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import COLORS, CAMERA_INDEX, FRAME_WIDTH, FRAME_HEIGHT, REQUIRED_BLINKS
from modules.liveness_detector import LivenessDetector


class MarkAttendancePage(ctk.CTkFrame):
    """Page for marking attendance with face recognition"""
    
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.camera = None
        self.is_running = False
        self.is_marking = False
        self.liveness_detector = LivenessDetector()
        self.recognized_student = None
        self.liveness_verified = False
        self.attendance_marked_for_current = False  # Prevent marking twice
        self.cooldown_time = 0  # Cooldown after marking
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create page widgets"""
        # Header
        header = ctk.CTkLabel(
            self,
            text="📸 Mark Attendance",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["text"]
        )
        header.pack(pady=(30, 5), padx=30, anchor="w")
        
        instruction = ctk.CTkLabel(
            self,
            text="Look at the camera and blink your eyes. Attendance marks AUTOMATICALLY!",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
        instruction.pack(pady=(0, 20), padx=30, anchor="w")
        
        # Main content
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=30, pady=10)
        content_frame.grid_columnconfigure(0, weight=3)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)
        
        # Left side - Camera feed
        camera_frame = ctk.CTkFrame(content_frame, fg_color=COLORS["surface"], corner_radius=15)
        camera_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        
        # Camera display
        self.camera_label = ctk.CTkLabel(
            camera_frame,
            text="📷 Camera Off\n\nClick 'Start Camera' to begin",
            font=ctk.CTkFont(size=16),
            text_color=COLORS["text_secondary"]
        )
        self.camera_label.pack(expand=True, fill="both", padx=20, pady=20)
        
        # Right side - Status and controls
        control_frame = ctk.CTkFrame(content_frame, fg_color=COLORS["surface"], corner_radius=15)
        control_frame.grid(row=0, column=1, sticky="nsew")
        
        # Status section
        status_title = ctk.CTkLabel(
            control_frame,
            text="📋 Status",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text"]
        )
        status_title.pack(pady=(20, 10), padx=20, anchor="w")
        
        # Status message
        self.status_label = ctk.CTkLabel(
            control_frame,
            text="Camera not started",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"],
            wraplength=200
        )
        self.status_label.pack(pady=10, padx=20, anchor="w")
        
        # Face detected indicator
        self.face_indicator = ctk.CTkLabel(
            control_frame,
            text="👤 No Face Detected",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["warning"]
        )
        self.face_indicator.pack(pady=5, padx=20, anchor="w")
        
        # Recognized name
        self.name_label = ctk.CTkLabel(
            control_frame,
            text="Name: --",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLORS["text"]
        )
        self.name_label.pack(pady=10, padx=20, anchor="w")
        
        # Liveness status
        self.liveness_frame = ctk.CTkFrame(control_frame, fg_color=COLORS["accent"], corner_radius=10)
        self.liveness_frame.pack(fill="x", pady=10, padx=20)
        
        liveness_title = ctk.CTkLabel(
            self.liveness_frame,
            text="👁️ Liveness Check",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"]
        )
        liveness_title.pack(pady=(10, 5))
        
        self.blink_label = ctk.CTkLabel(
            self.liveness_frame,
            text=f"Blinks: 0 / {REQUIRED_BLINKS}",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["warning"]
        )
        self.blink_label.pack(pady=5)
        
        self.liveness_status = ctk.CTkLabel(
            self.liveness_frame,
            text="Waiting...",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"]
        )
        self.liveness_status.pack(pady=(5, 10))
        
        # Buttons
        self.start_btn = ctk.CTkButton(
            control_frame,
            text="▶️  Start Camera",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=45,
            corner_radius=10,
            fg_color=COLORS["success"],
            hover_color="#00b359",
            command=self._toggle_camera
        )
        self.start_btn.pack(fill="x", pady=(30, 10), padx=20)
        
        # Success indicator (green box that shows when marked)
        self.success_frame = ctk.CTkFrame(control_frame, fg_color=COLORS["success"], corner_radius=10)
        self.success_label = ctk.CTkLabel(
            self.success_frame,
            text="",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color="white"
        )
        self.success_label.pack(pady=15, padx=10)
        
        # Recent attendance
        recent_title = ctk.CTkLabel(
            control_frame,
            text="🕐 Recent",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"]
        )
        recent_title.pack(pady=(20, 5), padx=20, anchor="w")
        
        self.recent_list = ctk.CTkTextbox(
            control_frame,
            height=100,
            font=ctk.CTkFont(size=12),
            fg_color=COLORS["background"],
            text_color=COLORS["text"]
        )
        self.recent_list.pack(fill="x", pady=10, padx=20)
        self._update_recent_list()
    
    def _toggle_camera(self):
        """Toggle camera on/off"""
        if self.is_running:
            self._stop_camera()
        else:
            self._start_camera()
    
    def _start_camera(self):
        """Start the camera feed"""
        self.camera = cv2.VideoCapture(CAMERA_INDEX)
        self.camera.set(cv2.CAP_PROP_FRAME_WIDTH, FRAME_WIDTH)
        self.camera.set(cv2.CAP_PROP_FRAME_HEIGHT, FRAME_HEIGHT)
        
        if not self.camera.isOpened():
            self.status_label.configure(text="❌ Could not open camera")
            return
        
        self.is_running = True
        self.start_btn.configure(text="⏹️  Stop Camera", fg_color=COLORS["error"])
        self.status_label.configure(text="Camera started. Looking for faces...")
        
        # Reset state
        self.liveness_detector.reset()
        self.recognized_student = None
        self.liveness_verified = False
        self.attendance_marked_for_current = False
        self.cooldown_time = 0
        
        # Hide success frame
        self.success_frame.pack_forget()
        
        # Start camera thread
        self.camera_thread = threading.Thread(target=self._camera_loop, daemon=True)
        self.camera_thread.start()
    
    def _stop_camera(self):
        """Stop the camera feed"""
        self.is_running = False
        time.sleep(0.2)  # Wait for thread to stop
        
        if self.camera:
            self.camera.release()
            self.camera = None
        
        self.start_btn.configure(text="▶️  Start Camera", fg_color=COLORS["success"])
        self.camera_label.configure(
            image=None,
            text="📷 Camera Off\n\nClick 'Start Camera' to begin"
        )
        self.status_label.configure(text="Camera stopped")
        self.face_indicator.configure(text="👤 No Face Detected", text_color=COLORS["warning"])
        self.name_label.configure(text="Name: --")
    
    def _camera_loop(self):
        """Main camera processing loop"""
        last_student_id = None
        
        while self.is_running:
            ret, frame = self.camera.read()
            if not ret:
                continue
            
            # Check cooldown
            if self.cooldown_time > 0:
                self.cooldown_time -= 1
                time.sleep(0.03)
                continue
            
            # Mirror the frame for natural viewing
            frame = cv2.flip(frame, 1)
            
            # Recognize faces
            results = self.app.face_module.recognize_face(frame)
            
            if results:
                result = results[0]  # Take first face
                top, right, bottom, left = result['location']
                
                if result['id']:
                    # Check if this is a different student
                    if last_student_id != result['id']:
                        last_student_id = result['id']
                        self.liveness_detector.reset()
                        self.liveness_verified = False
                        self.attendance_marked_for_current = False
                    
                    # Known face
                    self.recognized_student = result
                    color = (0, 255, 0)  # Green
                    label = f"{result['name']} ({result['confidence']*100:.1f}%)"
                    
                    # Update UI (thread-safe)
                    self.after(0, lambda: self.face_indicator.configure(
                        text="✅ Face Recognized",
                        text_color=COLORS["success"]
                    ))
                    self.after(0, lambda n=result['name']: self.name_label.configure(
                        text=f"Name: {n}"
                    ))
                    
                    # Check liveness
                    blink_detected, blink_count, ear = self.liveness_detector.detect_blink(frame)
                    
                    self.after(0, lambda c=blink_count: self.blink_label.configure(
                        text=f"Blinks: {c} / {REQUIRED_BLINKS}",
                        text_color=COLORS["success"] if c >= REQUIRED_BLINKS else COLORS["warning"]
                    ))
                    
                    if blink_count >= REQUIRED_BLINKS and not self.attendance_marked_for_current:
                        self.liveness_verified = True
                        self.after(0, lambda: self.liveness_status.configure(
                            text="✅ Verified!",
                            text_color=COLORS["success"]
                        ))
                        
                        # AUTO-MARK ATTENDANCE!
                        self.after(0, self._auto_mark_attendance)
                    else:
                        if not self.attendance_marked_for_current:
                            self.after(0, lambda: self.liveness_status.configure(
                                text="Please blink your eyes",
                                text_color=COLORS["text_secondary"]
                            ))
                else:
                    # Unknown face
                    color = (0, 0, 255)  # Red
                    label = "Unknown"
                    self.recognized_student = None
                    last_student_id = None
                    
                    self.after(0, lambda: self.face_indicator.configure(
                        text="❓ Unknown Face",
                        text_color=COLORS["error"]
                    ))
                    self.after(0, lambda: self.name_label.configure(text="Name: Unknown"))
                    self.after(0, lambda: self.status_label.configure(
                        text="Face not recognized. Please register first."
                    ))
                
                # Draw rectangle and label
                cv2.rectangle(frame, (left, top), (right, bottom), color, 2)
                cv2.putText(frame, label, (left, top - 10), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            else:
                # No face detected
                self.recognized_student = None
                last_student_id = None
                self.liveness_detector.reset()
                self.liveness_verified = False
                self.attendance_marked_for_current = False
                
                # Hide success frame
                self.after(0, lambda: self.success_frame.pack_forget())
                
                self.after(0, lambda: self.face_indicator.configure(
                    text="👤 No Face Detected",
                    text_color=COLORS["warning"]
                ))
                self.after(0, lambda: self.name_label.configure(text="Name: --"))
                self.after(0, lambda: self.blink_label.configure(
                    text=f"Blinks: 0 / {REQUIRED_BLINKS}",
                    text_color=COLORS["warning"]
                ))
                self.after(0, lambda: self.liveness_status.configure(
                    text="Waiting...",
                    text_color=COLORS["text_secondary"]
                ))
            
            # Convert frame for display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = img.resize((580, 430), Image.Resampling.LANCZOS)
            imgtk = ImageTk.PhotoImage(image=img)
            
            # Update camera label (thread-safe)
            self.after(0, lambda i=imgtk: self._update_camera_display(i))
            
            time.sleep(0.03)  # ~30 FPS
    
    def _update_camera_display(self, imgtk):
        """Update camera display (called from main thread)"""
        self.camera_label.configure(image=imgtk, text="")
        self.camera_label.image = imgtk  # Keep reference
    
    def _auto_mark_attendance(self):
        """Automatically mark attendance after liveness verification"""
        if not self.recognized_student or not self.liveness_verified:
            return
        
        if self.attendance_marked_for_current:
            return
        
        student_id = self.recognized_student['id']
        name = self.recognized_student['name']
        
        # Check if already marked today
        if self.app.attendance_manager.is_already_marked(student_id):
            self.status_label.configure(
                text=f"⚠️ {name}'s attendance already marked today!",
                text_color=COLORS["warning"]
            )
            self.app.voice_announcer.announce_already_marked(name)
            self.attendance_marked_for_current = True
            return
        
        # Mark attendance
        success, message = self.app.attendance_manager.mark_attendance(student_id, name)
        
        if success:
            self.attendance_marked_for_current = True
            
            # Show success frame
            self.success_label.configure(text=f"✅ Attendance marked for {name}!")
            self.success_frame.pack(fill="x", pady=10, padx=20)
            
            self.status_label.configure(
                text=f"✅ {message}",
                text_color=COLORS["success"]
            )
            
            # SPEAK THE NAME!
            self.app.voice_announcer.announce_attendance(name)
            
            self.app.update_stats()
            self._update_recent_list()
            
            # Reset liveness for next student
            self.liveness_detector.reset()
            self.blink_label.configure(
                text=f"Blinks: 0 / {REQUIRED_BLINKS}",
                text_color=COLORS["warning"]
            )
            
            # Set cooldown (about 3 seconds before processing next)
            self.cooldown_time = 100
        else:
            self.status_label.configure(
                text=f"❌ {message}",
                text_color=COLORS["error"]
            )
    
    def _update_recent_list(self):
        """Update the recent attendance list"""
        self.recent_list.delete("1.0", "end")
        
        attendance = self.app.attendance_manager.get_today_attendance()
        if attendance.empty:
            self.recent_list.insert("1.0", "No attendance today")
        else:
            # Show last 5
            recent = attendance.tail(5).iloc[::-1]
            for _, row in recent.iterrows():
                self.recent_list.insert("end", f"✅ {row['Name']} - {row['Time']}\n")
    
    def destroy(self):
        """Clean up when page is destroyed"""
        self._stop_camera()
        super().destroy()
