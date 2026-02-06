"""
Manage Students Page
View, Edit, and Delete registered students
"""
import customtkinter as ctk
from PIL import Image, ImageTk
import cv2
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import COLORS, STUDENTS_DIR


class ManageStudentsPage(ctk.CTkFrame):
    """Page for managing registered students"""
    
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.selected_student = None
        
        self._create_widgets()
        self._load_students()
    
    def _create_widgets(self):
        """Create page widgets"""
        # Header
        header = ctk.CTkLabel(
            self,
            text="👥 Manage Students",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["text"]
        )
        header.pack(pady=(30, 5), padx=30, anchor="w")
        
        instruction = ctk.CTkLabel(
            self,
            text="View, edit, or delete registered students.",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
        instruction.pack(pady=(0, 20), padx=30, anchor="w")
        
        # Main content
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=30, pady=10)
        content_frame.grid_columnconfigure(0, weight=2)
        content_frame.grid_columnconfigure(1, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)
        
        # Left side - Student list
        list_frame = ctk.CTkFrame(content_frame, fg_color=COLORS["surface"], corner_radius=15)
        list_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        
        # Search bar
        search_frame = ctk.CTkFrame(list_frame, fg_color="transparent")
        search_frame.pack(fill="x", padx=20, pady=(20, 10))
        
        self.search_entry = ctk.CTkEntry(
            search_frame,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="🔍 Search by name or ID...",
            fg_color=COLORS["background"],
            border_color=COLORS["accent"]
        )
        self.search_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.search_entry.bind("<KeyRelease>", self._on_search)
        
        refresh_btn = ctk.CTkButton(
            search_frame,
            text="🔄",
            width=40,
            height=40,
            corner_radius=10,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self._load_students
        )
        refresh_btn.pack(side="right")
        
        # Student count
        self.count_label = ctk.CTkLabel(
            list_frame,
            text="Total: 0 students",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"]
        )
        self.count_label.pack(pady=(0, 10), padx=20, anchor="w")
        
        # Scrollable student list
        self.students_scroll = ctk.CTkScrollableFrame(
            list_frame,
            fg_color="transparent",
            corner_radius=0
        )
        self.students_scroll.pack(fill="both", expand=True, padx=15, pady=(0, 15))
        
        # Right side - Student details
        details_outer = ctk.CTkFrame(content_frame, fg_color=COLORS["surface"], corner_radius=15)
        details_outer.grid(row=0, column=1, sticky="nsew")
        
        details_title = ctk.CTkLabel(
            details_outer,
            text="📋 Student Details",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text"]
        )
        details_title.pack(pady=(20, 10), padx=20, anchor="w")
        
        # Scrollable details frame
        details_frame = ctk.CTkScrollableFrame(
            details_outer,
            fg_color="transparent",
            corner_radius=0
        )
        details_frame.pack(fill="both", expand=True, padx=5, pady=(0, 10))
        
        # Photo display
        self.photo_frame = ctk.CTkFrame(details_frame, fg_color=COLORS["background"], corner_radius=10)
        self.photo_frame.pack(padx=15, pady=10)
        
        self.photo_label = ctk.CTkLabel(
            self.photo_frame,
            text="👤\nNo student\nselected",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"],
            width=120,
            height=120
        )
        self.photo_label.pack(padx=10, pady=10)
        
        # Student info
        self.info_frame = ctk.CTkFrame(details_frame, fg_color="transparent")
        self.info_frame.pack(fill="x", padx=15, pady=10)
        
        # ID
        id_label = ctk.CTkLabel(
            self.info_frame,
            text="Student ID:",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"]
        )
        id_label.pack(anchor="w")
        
        self.id_display = ctk.CTkLabel(
            self.info_frame,
            text="--",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLORS["text"]
        )
        self.id_display.pack(anchor="w", pady=(0, 10))
        
        # Name
        name_label = ctk.CTkLabel(
            self.info_frame,
            text="Name:",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"]
        )
        name_label.pack(anchor="w")
        
        self.name_entry = ctk.CTkEntry(
            self.info_frame,
            height=35,
            font=ctk.CTkFont(size=14),
            fg_color=COLORS["background"],
            border_color=COLORS["accent"],
            state="disabled"
        )
        self.name_entry.pack(fill="x", pady=(0, 10))
        
        # Email
        email_label = ctk.CTkLabel(
            self.info_frame,
            text="Email:",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"]
        )
        email_label.pack(anchor="w")
        
        self.email_entry = ctk.CTkEntry(
            self.info_frame,
            height=35,
            font=ctk.CTkFont(size=14),
            fg_color=COLORS["background"],
            border_color=COLORS["accent"],
            state="disabled"
        )
        self.email_entry.pack(fill="x", pady=(0, 10))
        
        # Phone
        phone_label = ctk.CTkLabel(
            self.info_frame,
            text="Phone:",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"]
        )
        phone_label.pack(anchor="w")
        
        self.phone_entry = ctk.CTkEntry(
            self.info_frame,
            height=35,
            font=ctk.CTkFont(size=14),
            fg_color=COLORS["background"],
            border_color=COLORS["accent"],
            state="disabled"
        )
        self.phone_entry.pack(fill="x", pady=(0, 10))
        
        # Status message
        self.status_label = ctk.CTkLabel(
            details_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"]
        )
        self.status_label.pack(pady=5, padx=20)
        
        # Action buttons
        btn_frame = ctk.CTkFrame(details_frame, fg_color="transparent")
        btn_frame.pack(fill="x", padx=20, pady=(10, 20))
        
        self.edit_btn = ctk.CTkButton(
            btn_frame,
            text="✏️ Edit",
            font=ctk.CTkFont(size=13),
            height=40,
            corner_radius=10,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            state="disabled",
            command=self._toggle_edit_mode
        )
        self.edit_btn.pack(fill="x", pady=5)
        
        self.save_btn = ctk.CTkButton(
            btn_frame,
            text="💾 Save Changes",
            font=ctk.CTkFont(size=13),
            height=40,
            corner_radius=10,
            fg_color=COLORS["success"],
            hover_color="#00b359",
            command=self._save_changes
        )
        # Save button starts hidden
        
        self.delete_btn = ctk.CTkButton(
            btn_frame,
            text="🗑️ Delete Student",
            font=ctk.CTkFont(size=13),
            height=40,
            corner_radius=10,
            fg_color=COLORS["error"],
            hover_color="#cc3d4a",
            state="disabled",
            command=self._confirm_delete
        )
        self.delete_btn.pack(fill="x", pady=5)
        
        # Delete confirmation dialog (hidden by default)
        self.confirm_frame = ctk.CTkFrame(details_frame, fg_color=COLORS["error"], corner_radius=10)
        
        confirm_label = ctk.CTkLabel(
            self.confirm_frame,
            text="⚠️ Are you sure you want to delete this student?",
            font=ctk.CTkFont(size=12),
            text_color="white",
            wraplength=200
        )
        confirm_label.pack(pady=(10, 5), padx=10)
        
        confirm_btn_frame = ctk.CTkFrame(self.confirm_frame, fg_color="transparent")
        confirm_btn_frame.pack(pady=(5, 10))
        
        yes_btn = ctk.CTkButton(
            confirm_btn_frame,
            text="Yes, Delete",
            font=ctk.CTkFont(size=12),
            width=80,
            height=30,
            fg_color="white",
            text_color=COLORS["error"],
            hover_color="#ffcccc",
            command=self._delete_student
        )
        yes_btn.pack(side="left", padx=5)
        
        no_btn = ctk.CTkButton(
            confirm_btn_frame,
            text="Cancel",
            font=ctk.CTkFont(size=12),
            width=80,
            height=30,
            fg_color="transparent",
            border_width=1,
            border_color="white",
            text_color="white",
            hover_color="#ff6b7a",
            command=self._cancel_delete
        )
        no_btn.pack(side="left", padx=5)
        
        self.is_edit_mode = False
    
    def _load_students(self):
        """Load all students into the list"""
        # Clear existing items
        for widget in self.students_scroll.winfo_children():
            widget.destroy()
        
        students = self.app.student_manager.get_all_students()
        self.count_label.configure(text=f"Total: {len(students)} students")
        
        if not students:
            empty_label = ctk.CTkLabel(
                self.students_scroll,
                text="No students registered yet.\n\nGo to 'Register Student' to add students.",
                font=ctk.CTkFont(size=14),
                text_color=COLORS["text_secondary"]
            )
            empty_label.pack(pady=50)
            return
        
        for student in students:
            self._create_student_card(student)
    
    def _create_student_card(self, student):
        """Create a clickable student card"""
        card = ctk.CTkFrame(
            self.students_scroll,
            fg_color=COLORS["background"],
            corner_radius=10,
            cursor="hand2"
        )
        card.pack(fill="x", pady=5)
        
        # Student info
        info_frame = ctk.CTkFrame(card, fg_color="transparent")
        info_frame.pack(fill="x", padx=15, pady=12)
        
        id_label = ctk.CTkLabel(
            info_frame,
            text=f"🆔 {student.get('StudentID', 'N/A')}",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text_secondary"]
        )
        id_label.pack(anchor="w")
        
        name_label = ctk.CTkLabel(
            info_frame,
            text=student.get('Name', 'Unknown'),
            font=ctk.CTkFont(size=15, weight="bold"),
            text_color=COLORS["text"]
        )
        name_label.pack(anchor="w")
        
        # Make card clickable
        def on_click(event, s=student):
            self._select_student(s)
        
        card.bind("<Button-1>", on_click)
        info_frame.bind("<Button-1>", on_click)
        id_label.bind("<Button-1>", on_click)
        name_label.bind("<Button-1>", on_click)
    
    def _select_student(self, student):
        """Select a student and show details"""
        self.selected_student = student
        
        # Update display
        student_id = str(student.get('StudentID', ''))
        name = student.get('Name', '')
        email = student.get('Email', '') or ''
        phone = student.get('Phone', '') or ''
        
        self.id_display.configure(text=student_id)
        
        # Update entries
        self.name_entry.configure(state="normal")
        self.name_entry.delete(0, 'end')
        self.name_entry.insert(0, name)
        self.name_entry.configure(state="disabled")
        
        self.email_entry.configure(state="normal")
        self.email_entry.delete(0, 'end')
        self.email_entry.insert(0, email)
        self.email_entry.configure(state="disabled")
        
        self.phone_entry.configure(state="normal")
        self.phone_entry.delete(0, 'end')
        self.phone_entry.insert(0, phone)
        self.phone_entry.configure(state="disabled")
        
        # Load photo
        self._load_student_photo(student_id)
        
        # Enable buttons
        self.edit_btn.configure(state="normal")
        self.delete_btn.configure(state="normal")
        
        # Hide confirm dialog
        self.confirm_frame.pack_forget()
        
        self.status_label.configure(text="", text_color=COLORS["text_secondary"])
    
    def _load_student_photo(self, student_id):
        """Load and display student's photo"""
        # Find first image for this student
        photo_path = None
        for file in os.listdir(STUDENTS_DIR):
            if file.startswith(f"{student_id}_") and file.endswith('.jpg'):
                photo_path = os.path.join(STUDENTS_DIR, file)
                break
        
        if photo_path and os.path.exists(photo_path):
            try:
                img = cv2.imread(photo_path)
                img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
                img = Image.fromarray(img)
                img = img.resize((150, 150), Image.Resampling.LANCZOS)
                imgtk = ImageTk.PhotoImage(image=img)
                
                self.photo_label.configure(image=imgtk, text="")
                self.photo_label.image = imgtk
            except Exception as e:
                self.photo_label.configure(image=None, text="📷\nPhoto\nError")
        else:
            self.photo_label.configure(image=None, text="📷\nNo\nPhoto")
    
    def _toggle_edit_mode(self):
        """Toggle between view and edit mode"""
        if not self.is_edit_mode:
            # Enter edit mode
            self.is_edit_mode = True
            self.name_entry.configure(state="normal")
            self.email_entry.configure(state="normal")
            self.phone_entry.configure(state="normal")
            self.edit_btn.configure(text="❌ Cancel")
            self.save_btn.pack(fill="x", pady=5, before=self.delete_btn)
            self.delete_btn.configure(state="disabled")
            self.status_label.configure(text="Edit mode - make changes and click Save", text_color=COLORS["warning"])
        else:
            # Exit edit mode
            self._exit_edit_mode()
    
    def _exit_edit_mode(self):
        """Exit edit mode without saving"""
        self.is_edit_mode = False
        self.name_entry.configure(state="disabled")
        self.email_entry.configure(state="disabled")
        self.phone_entry.configure(state="disabled")
        self.edit_btn.configure(text="✏️ Edit")
        self.save_btn.pack_forget()
        self.delete_btn.configure(state="normal")
        self.status_label.configure(text="", text_color=COLORS["text_secondary"])
        
        # Reload original values
        if self.selected_student:
            self._select_student(self.selected_student)
    
    def _save_changes(self):
        """Save changes to student"""
        if not self.selected_student:
            return
        
        student_id = str(self.selected_student.get('StudentID', ''))
        new_name = self.name_entry.get().strip()
        new_email = self.email_entry.get().strip()
        new_phone = self.phone_entry.get().strip()
        
        if not new_name:
            self.status_label.configure(text="❌ Name is required", text_color=COLORS["error"])
            return
        
        success, message = self.app.student_manager.update_student(
            student_id, name=new_name, email=new_email, phone=new_phone
        )
        
        if success:
            self.status_label.configure(text="✅ Changes saved!", text_color=COLORS["success"])
            self._exit_edit_mode()
            self._load_students()
            
            # Update selected student reference
            self.selected_student['Name'] = new_name
            self.selected_student['Email'] = new_email
            self.selected_student['Phone'] = new_phone
        else:
            self.status_label.configure(text=f"❌ {message}", text_color=COLORS["error"])
    
    def _confirm_delete(self):
        """Show delete confirmation dialog"""
        self.confirm_frame.pack(fill="x", padx=20, pady=10)
    
    def _cancel_delete(self):
        """Cancel delete operation"""
        self.confirm_frame.pack_forget()
    
    def _delete_student(self):
        """Delete the selected student"""
        if not self.selected_student:
            return
        
        student_id = str(self.selected_student.get('StudentID', ''))
        name = self.selected_student.get('Name', '')
        
        success, message = self.app.student_manager.remove_student(student_id)
        
        if success:
            self.status_label.configure(text=f"✅ {name} deleted", text_color=COLORS["success"])
            self.app.voice_announcer.speak(f"Student {name} deleted")
            self.app.update_stats()
            
            # Reset selection
            self.selected_student = None
            self.id_display.configure(text="--")
            self.name_entry.configure(state="normal")
            self.name_entry.delete(0, 'end')
            self.name_entry.configure(state="disabled")
            self.email_entry.configure(state="normal")
            self.email_entry.delete(0, 'end')
            self.email_entry.configure(state="disabled")
            self.phone_entry.configure(state="normal")
            self.phone_entry.delete(0, 'end')
            self.phone_entry.configure(state="disabled")
            self.photo_label.configure(image=None, text="👤\nNo student\nselected")
            self.edit_btn.configure(state="disabled")
            self.delete_btn.configure(state="disabled")
            
            # Hide confirm and reload
            self.confirm_frame.pack_forget()
            self._load_students()
        else:
            self.status_label.configure(text=f"❌ {message}", text_color=COLORS["error"])
    
    def _on_search(self, event):
        """Filter students based on search query"""
        query = self.search_entry.get().strip()
        
        # Clear existing items
        for widget in self.students_scroll.winfo_children():
            widget.destroy()
        
        if query:
            students = self.app.student_manager.search_students(query)
        else:
            students = self.app.student_manager.get_all_students()
        
        self.count_label.configure(text=f"Found: {len(students)} students")
        
        if not students:
            empty_label = ctk.CTkLabel(
                self.students_scroll,
                text="No students found matching your search.",
                font=ctk.CTkFont(size=14),
                text_color=COLORS["text_secondary"]
            )
            empty_label.pack(pady=50)
            return
        
        for student in students:
            self._create_student_card(student)
