"""
Register Student Page
Capture MULTIPLE face photos (5 images) for better recognition
"""
import customtkinter as ctk
import cv2
from PIL import Image, ImageTk
import threading
import time
import sys
import os
import re

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import COLORS, CAMERA_INDEX, FRAME_WIDTH, FRAME_HEIGHT, STUDENTS_DIR

# Number of images to capture per student
IMAGES_PER_STUDENT = 5


class RegisterStudentPage(ctk.CTkFrame):
    """Page for registering new students with multiple face images"""
    
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.camera = None
        self.is_running = False
        self.captured_frames = []  # Store multiple frames
        self.current_capture_index = 0
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create page widgets"""
        # Header
        header = ctk.CTkLabel(
            self,
            text="👤 Register New Student",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["text"]
        )
        header.pack(pady=(30, 5), padx=30, anchor="w")
        
        instruction = ctk.CTkLabel(
            self,
            text=f"Capture {IMAGES_PER_STUDENT} photos from different angles for better recognition accuracy.",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
        instruction.pack(pady=(0, 20), padx=30, anchor="w")
        
        # Main content
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=30, pady=10)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)
        
        # Left side - Form
        form_frame = ctk.CTkFrame(content_frame, fg_color=COLORS["surface"], corner_radius=15)
        form_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        
        form_title = ctk.CTkLabel(
            form_frame,
            text="📝 Student Information",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text"]
        )
        form_title.pack(pady=(20, 20), padx=20, anchor="w")
        
        # Student ID
        id_label = ctk.CTkLabel(
            form_frame,
            text="Student ID / Roll Number *",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text"]
        )
        id_label.pack(pady=(10, 5), padx=20, anchor="w")
        
        self.id_entry = ctk.CTkEntry(
            form_frame,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="e.g., 101",
            fg_color=COLORS["background"],
            border_color=COLORS["accent"]
        )
        self.id_entry.pack(fill="x", pady=(0, 15), padx=20)
        
        # Name
        name_label = ctk.CTkLabel(
            form_frame,
            text="Full Name *",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text"]
        )
        name_label.pack(pady=(10, 5), padx=20, anchor="w")
        
        self.name_entry = ctk.CTkEntry(
            form_frame,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="e.g., Rahul Sharma",
            fg_color=COLORS["background"],
            border_color=COLORS["accent"]
        )
        self.name_entry.pack(fill="x", pady=(0, 15), padx=20)
        
        # Email (optional)
        email_label = ctk.CTkLabel(
            form_frame,
            text="Email (Optional)",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text"]
        )
        email_label.pack(pady=(10, 5), padx=20, anchor="w")
        
        self.email_entry = ctk.CTkEntry(
            form_frame,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="e.g., rahul@example.com",
            fg_color=COLORS["background"],
            border_color=COLORS["accent"]
        )
        self.email_entry.pack(fill="x", pady=(0, 15), padx=20)
        
        # Phone (optional)
        phone_label = ctk.CTkLabel(
            form_frame,
            text="Phone (Optional)",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text"]
        )
        phone_label.pack(pady=(10, 5), padx=20, anchor="w")
        
        self.phone_entry = ctk.CTkEntry(
            form_frame,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="e.g., 9876543210",
            fg_color=COLORS["background"],
            border_color=COLORS["accent"]
        )
        self.phone_entry.pack(fill="x", pady=(0, 15), padx=20)
        
        # Status message
        self.status_label = ctk.CTkLabel(
            form_frame,
            text="",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"],
            wraplength=300
        )
        self.status_label.pack(pady=10, padx=20)
        
        # Register button
        self.register_btn = ctk.CTkButton(
            form_frame,
            text="✅  Register Student",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=45,
            corner_radius=10,
            fg_color=COLORS["success"],
            hover_color="#00b359",
            state="disabled",
            command=self._register_student
        )
        self.register_btn.pack(fill="x", pady=(20, 30), padx=20)
        
        # Right side - Camera
        camera_outer_frame = ctk.CTkFrame(content_frame, fg_color=COLORS["surface"], corner_radius=15)
        camera_outer_frame.grid(row=0, column=1, sticky="nsew")
        
        camera_title = ctk.CTkLabel(
            camera_outer_frame,
            text="📷 Face Capture",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text"]
        )
        camera_title.pack(pady=(20, 10), padx=20, anchor="w")
        
        # Progress indicator
        self.progress_label = ctk.CTkLabel(
            camera_outer_frame,
            text=f"Photos: 0 / {IMAGES_PER_STUDENT}",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["warning"]
        )
        self.progress_label.pack(pady=(0, 5), padx=20, anchor="w")
        
        # Progress bar
        self.progress_bar = ctk.CTkProgressBar(
            camera_outer_frame,
            height=10,
            corner_radius=5,
            fg_color=COLORS["background"],
            progress_color=COLORS["success"]
        )
        self.progress_bar.pack(fill="x", padx=20, pady=(0, 10))
        self.progress_bar.set(0)
        
        # Camera display
        camera_frame = ctk.CTkFrame(camera_outer_frame, fg_color=COLORS["background"], corner_radius=10)
        camera_frame.pack(fill="both", expand=True, padx=20, pady=(0, 10))
        
        self.camera_label = ctk.CTkLabel(
            camera_frame,
            text="📷 Camera Off\n\nClick 'Start Camera' to begin",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
        self.camera_label.pack(expand=True, fill="both", padx=10, pady=10)
        
        # Angle instructions
        self.angle_label = ctk.CTkLabel(
            camera_outer_frame,
            text="",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["primary"],
            wraplength=350
        )
        self.angle_label.pack(pady=5, padx=20)
        
        # Camera buttons
        btn_frame = ctk.CTkFrame(camera_outer_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=10)
        
        self.start_btn = ctk.CTkButton(
            btn_frame,
            text="▶️ Start Camera",
            font=ctk.CTkFont(size=13),
            height=40,
            corner_radius=10,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self._toggle_camera
        )
        self.start_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
        
        self.capture_btn = ctk.CTkButton(
            btn_frame,
            text="📸 Capture",
            font=ctk.CTkFont(size=13),
            height=40,
            corner_radius=10,
            fg_color=COLORS["success"],
            hover_color="#00b359",
            state="disabled",
            command=self._capture_photo
        )
        self.capture_btn.pack(side="left", expand=True, fill="x", padx=(5, 5))
        
        self.reset_btn = ctk.CTkButton(
            btn_frame,
            text="🔄 Reset",
            font=ctk.CTkFont(size=13),
            height=40,
            corner_radius=10,
            fg_color=COLORS["warning"],
            hover_color="#e69500",
            state="disabled",
            command=self._reset_captures
        )
        self.reset_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))
        
        # Thumbnails of captured photos
        self.thumbnails_frame = ctk.CTkFrame(camera_outer_frame, fg_color="transparent")
        self.thumbnails_frame.pack(fill="x", padx=20, pady=(5, 15))
        
        self.thumbnail_labels = []
        for i in range(IMAGES_PER_STUDENT):
            thumb = ctk.CTkLabel(
                self.thumbnails_frame,
                text=f"{i+1}",
                width=60,
                height=60,
                fg_color=COLORS["background"],
                corner_radius=5,
                font=ctk.CTkFont(size=12)
            )
            thumb.pack(side="left", padx=3)
            self.thumbnail_labels.append(thumb)
    
    def _get_angle_instruction(self, index):
        """Get instruction for current capture angle"""
        instructions = [
            "📷 Look straight at the camera (front face)",
            "👈 Turn your head slightly LEFT",
            "👉 Turn your head slightly RIGHT",
            "👆 Tilt your head slightly UP",
            "👇 Tilt your head slightly DOWN"
        ]
        if index < len(instructions):
            return instructions[index]
        return "📷 Capture another angle"
    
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
            self.status_label.configure(text="❌ Could not open camera", text_color=COLORS["error"])
            return
        
        self.is_running = True
        self.start_btn.configure(text="⏹️ Stop Camera", fg_color=COLORS["error"])
        self.capture_btn.configure(state="normal")
        self.reset_btn.configure(state="normal")
        
        # Update angle instruction
        self.angle_label.configure(text=self._get_angle_instruction(len(self.captured_frames)))
        
        # Start camera thread
        self.camera_thread = threading.Thread(target=self._camera_loop, daemon=True)
        self.camera_thread.start()
    
    def _stop_camera(self):
        """Stop the camera feed"""
        self.is_running = False
        time.sleep(0.2)
        
        if self.camera:
            self.camera.release()
            self.camera = None
        
        self.start_btn.configure(text="▶️ Start Camera", fg_color=COLORS["primary"])
        self.capture_btn.configure(state="disabled")
        
        if len(self.captured_frames) == 0:
            self.camera_label.configure(
                image=None,
                text="📷 Camera Off\n\nClick 'Start Camera' to begin"
            )
    
    def _camera_loop(self):
        """Main camera processing loop"""
        while self.is_running:
            ret, frame = self.camera.read()
            if not ret:
                continue
            
            # Mirror the frame
            frame = cv2.flip(frame, 1)
            
            # Detect faces for visualization
            face_locations = self.app.face_module.detect_faces(frame)
            
            for (top, right, bottom, left) in face_locations:
                cv2.rectangle(frame, (left, top), (right, bottom), (0, 255, 0), 2)
            
            # Show capture count on frame
            cv2.putText(frame, f"Photo {len(self.captured_frames) + 1} of {IMAGES_PER_STUDENT}", 
                       (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            
            # Convert frame for display
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = img.resize((400, 300), Image.Resampling.LANCZOS)
            imgtk = ImageTk.PhotoImage(image=img)
            
            self.after(0, lambda i=imgtk: self._update_camera_display(i))
            
            time.sleep(0.03)
    
    def _update_camera_display(self, imgtk):
        """Update camera display"""
        self.camera_label.configure(image=imgtk, text="")
        self.camera_label.image = imgtk
    
    def _capture_photo(self):
        """Capture current frame"""
        if not self.camera or not self.is_running:
            return
        
        if len(self.captured_frames) >= IMAGES_PER_STUDENT:
            self.status_label.configure(
                text="✅ All photos captured! Click 'Register' to save.",
                text_color=COLORS["success"]
            )
            return
        
        ret, frame = self.camera.read()
        if ret:
            frame = cv2.flip(frame, 1)
            
            # Check if face is detected
            face_locations = self.app.face_module.detect_faces(frame)
            
            if len(face_locations) == 0:
                self.status_label.configure(
                    text="❌ No face detected! Please position your face.",
                    text_color=COLORS["error"]
                )
                return
            
            if len(face_locations) > 1:
                self.status_label.configure(
                    text="⚠️ Multiple faces detected! Only one face allowed.",
                    text_color=COLORS["warning"]
                )
                return
            
            # Save the frame
            self.captured_frames.append(frame.copy())
            
            # Update thumbnail
            frame_rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(frame_rgb)
            img = img.resize((60, 45), Image.Resampling.LANCZOS)
            imgtk = ImageTk.PhotoImage(image=img)
            
            idx = len(self.captured_frames) - 1
            self.thumbnail_labels[idx].configure(image=imgtk, text="")
            self.thumbnail_labels[idx].image = imgtk
            
            # Update progress
            progress = len(self.captured_frames) / IMAGES_PER_STUDENT
            self.progress_bar.set(progress)
            self.progress_label.configure(
                text=f"Photos: {len(self.captured_frames)} / {IMAGES_PER_STUDENT}",
                text_color=COLORS["success"] if len(self.captured_frames) == IMAGES_PER_STUDENT else COLORS["warning"]
            )
            
            # Update angle instruction
            if len(self.captured_frames) < IMAGES_PER_STUDENT:
                self.angle_label.configure(text=self._get_angle_instruction(len(self.captured_frames)))
                self.status_label.configure(
                    text=f"✅ Photo {len(self.captured_frames)} captured!",
                    text_color=COLORS["success"]
                )
            else:
                self.angle_label.configure(text="")
                self.status_label.configure(
                    text="✅ All photos captured! Click 'Register' to save.",
                    text_color=COLORS["success"]
                )
                self.register_btn.configure(state="normal")
                self._stop_camera()
    
    def _reset_captures(self):
        """Reset all captured photos"""
        self.captured_frames = []
        self.progress_bar.set(0)
        self.progress_label.configure(
            text=f"Photos: 0 / {IMAGES_PER_STUDENT}",
            text_color=COLORS["warning"]
        )
        self.register_btn.configure(state="disabled")
        self.status_label.configure(text="", text_color=COLORS["text_secondary"])
        self.angle_label.configure(text=self._get_angle_instruction(0))
        
        # Reset thumbnails
        for thumb in self.thumbnail_labels:
            thumb.configure(image=None, text=str(self.thumbnail_labels.index(thumb) + 1))
    
    def _register_student(self):
        """Register the new student with all captured images"""
        student_id = self.id_entry.get().strip()
        name = self.name_entry.get().strip()
        email = self.email_entry.get().strip()
        phone = self.phone_entry.get().strip()
        
        # Validate
        if not student_id:
            self.status_label.configure(text="❌ Student ID is required", text_color=COLORS["error"])
            return
        
        if not name:
            self.status_label.configure(text="❌ Name is required", text_color=COLORS["error"])
            return
        
        # Validate email if provided
        if email:
            email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
            if not re.match(email_regex, email):
                self.status_label.configure(text="❌ Invalid email format", text_color=COLORS["error"])
                return
        
        # Validate phone if provided
        if phone:
            phone_regex = r'^\d{10}$'
            if not re.match(phone_regex, phone):
                self.status_label.configure(text="❌ Phone must be exactly 10 digits", text_color=COLORS["error"])
                return
        
        if len(self.captured_frames) < IMAGES_PER_STUDENT:
            self.status_label.configure(
                text=f"❌ Please capture all {IMAGES_PER_STUDENT} photos first",
                text_color=COLORS["error"]
            )
            return
        
        # Register with multiple images
        success, message = self.app.student_manager.add_student_multi(
            student_id, name, self.captured_frames, email, phone
        )
        
        if success:
            self.status_label.configure(text=f"✅ {message}", text_color=COLORS["success"])
            self.app.update_stats()
            
            # Clear form
            self.id_entry.delete(0, 'end')
            self.name_entry.delete(0, 'end')
            self.email_entry.delete(0, 'end')
            self.phone_entry.delete(0, 'end')
            self._reset_captures()
            
            self.camera_label.configure(
                image=None,
                text="📷 Camera Off\n\nClick 'Start Camera' to begin"
            )
            
            # Voice announcement
            self.app.voice_announcer.speak(f"Student {name} registered successfully")
        else:
            self.status_label.configure(text=f"❌ {message}", text_color=COLORS["error"])
    
    def destroy(self):
        """Clean up when page is destroyed"""
        self._stop_camera()
        super().destroy()
