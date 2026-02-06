"""
View Attendance Page
Display and filter attendance records
"""
import customtkinter as ctk
from datetime import date, datetime, timedelta
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import COLORS


class ViewAttendancePage(ctk.CTkFrame):
    """Page for viewing attendance records"""
    
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.selected_date = date.today()
        
        self._create_widgets()
        self._load_attendance()
    
    def _create_widgets(self):
        """Create page widgets"""
        # Header
        header = ctk.CTkLabel(
            self,
            text="📊 View Attendance",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["text"]
        )
        header.pack(pady=(30, 5), padx=30, anchor="w")
        
        instruction = ctk.CTkLabel(
            self,
            text="View and filter attendance records by date.",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
        instruction.pack(pady=(0, 20), padx=30, anchor="w")
        
        # Controls frame
        controls_frame = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=15)
        controls_frame.pack(fill="x", padx=30, pady=(0, 15))
        
        # Date selection
        date_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        date_frame.pack(fill="x", padx=20, pady=15)
        
        date_label = ctk.CTkLabel(
            date_frame,
            text="📅 Date:",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"]
        )
        date_label.pack(side="left", padx=(0, 10))
        
        # Quick date buttons
        today_btn = ctk.CTkButton(
            date_frame,
            text="Today",
            font=ctk.CTkFont(size=12),
            width=80,
            height=30,
            corner_radius=8,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=lambda: self._set_date(date.today())
        )
        today_btn.pack(side="left", padx=5)
        
        yesterday_btn = ctk.CTkButton(
            date_frame,
            text="Yesterday",
            font=ctk.CTkFont(size=12),
            width=80,
            height=30,
            corner_radius=8,
            fg_color=COLORS["accent"],
            hover_color=COLORS["primary_hover"],
            command=lambda: self._set_date(date.today() - timedelta(days=1))
        )
        yesterday_btn.pack(side="left", padx=5)
        
        # Date entry
        self.date_entry = ctk.CTkEntry(
            date_frame,
            width=120,
            height=30,
            font=ctk.CTkFont(size=12),
            placeholder_text="YYYY-MM-DD",
            fg_color=COLORS["background"],
            border_color=COLORS["accent"]
        )
        self.date_entry.pack(side="left", padx=10)
        self.date_entry.insert(0, self.selected_date.strftime("%Y-%m-%d"))
        
        load_btn = ctk.CTkButton(
            date_frame,
            text="🔍 Load",
            font=ctk.CTkFont(size=12),
            width=80,
            height=30,
            corner_radius=8,
            fg_color=COLORS["success"],
            hover_color="#00b359",
            command=self._load_from_entry
        )
        load_btn.pack(side="left", padx=5)
        
        # Refresh button
        refresh_btn = ctk.CTkButton(
            date_frame,
            text="🔄 Refresh",
            font=ctk.CTkFont(size=12),
            width=80,
            height=30,
            corner_radius=8,
            fg_color=COLORS["warning"],
            hover_color="#e69500",
            command=self._load_attendance
        )
        refresh_btn.pack(side="right")
        
        # Stats row
        self.stats_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        self.stats_frame.pack(fill="x", padx=20, pady=(0, 15))
        
        self.date_display = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=ctk.CTkFont(size=16, weight="bold"),
            text_color=COLORS["text"]
        )
        self.date_display.pack(side="left")
        
        self.stats_label = ctk.CTkLabel(
            self.stats_frame,
            text="",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
        self.stats_label.pack(side="right")
        
        # Table frame
        table_frame = ctk.CTkFrame(self, fg_color=COLORS["surface"], corner_radius=15)
        table_frame.pack(fill="both", expand=True, padx=30, pady=(0, 20))
        
        # Table header
        header_frame = ctk.CTkFrame(table_frame, fg_color=COLORS["accent"], corner_radius=10)
        header_frame.pack(fill="x", padx=15, pady=(15, 5))
        
        headers = [("S.No", 60), ("Student ID", 120), ("Name", 200), ("Time", 100), ("Status", 100)]
        
        for text, width in headers:
            label = ctk.CTkLabel(
                header_frame,
                text=text,
                font=ctk.CTkFont(size=13, weight="bold"),
                text_color=COLORS["text"],
                width=width
            )
            label.pack(side="left", padx=10, pady=8)
        
        # Table content (scrollable)
        self.table_scroll = ctk.CTkScrollableFrame(
            table_frame,
            fg_color="transparent",
            corner_radius=0
        )
        self.table_scroll.pack(fill="both", expand=True, padx=15, pady=(5, 15))
        
        # Empty state
        self.empty_label = ctk.CTkLabel(
            self.table_scroll,
            text="No attendance records found",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
    
    def _set_date(self, new_date):
        """Set selected date and reload"""
        self.selected_date = new_date
        self.date_entry.delete(0, 'end')
        self.date_entry.insert(0, new_date.strftime("%Y-%m-%d"))
        self._load_attendance()
    
    def _load_from_entry(self):
        """Load attendance from date entry"""
        date_str = self.date_entry.get().strip()
        try:
            new_date = datetime.strptime(date_str, "%Y-%m-%d").date()
            self.selected_date = new_date
            self._load_attendance()
        except ValueError:
            self.date_display.configure(text="❌ Invalid date format (use YYYY-MM-DD)")
    
    def _load_attendance(self):
        """Load attendance for selected date"""
        # Clear existing rows
        for widget in self.table_scroll.winfo_children():
            widget.destroy()
        
        # Update date display
        self.date_display.configure(
            text=f"📅 {self.selected_date.strftime('%B %d, %Y')}"
        )
        
        # Get attendance data
        attendance = self.app.attendance_manager.get_attendance_by_date(self.selected_date)
        all_students = self.app.face_module.get_all_students()
        
        total = len(all_students)
        
        # Get IDs of registered students
        registered_ids = set(str(s['id']) for s in all_students)
        
        # Count only registered students who are present (ignore deleted students)
        if not attendance.empty:
            present_ids = set(attendance['StudentID'].astype(str).tolist())
            present = len(present_ids.intersection(registered_ids))
        else:
            present = 0
        
        absent = total - present
        
        self.stats_label.configure(
            text=f"Total: {total}  |  ✅ Present: {present}  |  ❌ Absent: {absent}"
        )
        
        if total == 0:
            self.empty_label = ctk.CTkLabel(
                self.table_scroll,
                text="No students registered yet",
                font=ctk.CTkFont(size=14),
                text_color=COLORS["text_secondary"]
            )
            self.empty_label.pack(pady=50)
            return
        
        # Get present student IDs
        present_ids = set(attendance['StudentID'].astype(str).tolist()) if not attendance.empty else set()
        
        # Create attendance map for time lookup
        attendance_map = {}
        if not attendance.empty:
            for _, row in attendance.iterrows():
                attendance_map[str(row['StudentID'])] = row['Time']
        
        # Display all students
        for i, student in enumerate(all_students):
            student_id = str(student['id'])
            is_present = student_id in present_ids
            time_marked = attendance_map.get(student_id, "-")
            
            row_color = COLORS["background"] if i % 2 == 0 else COLORS["surface"]
            
            row_frame = ctk.CTkFrame(self.table_scroll, fg_color=row_color, corner_radius=5)
            row_frame.pack(fill="x", pady=2)
            
            # S.No
            sno_label = ctk.CTkLabel(
                row_frame,
                text=str(i + 1),
                font=ctk.CTkFont(size=12),
                text_color=COLORS["text"],
                width=60
            )
            sno_label.pack(side="left", padx=10, pady=8)
            
            # Student ID
            id_label = ctk.CTkLabel(
                row_frame,
                text=student_id,
                font=ctk.CTkFont(size=12),
                text_color=COLORS["text"],
                width=120
            )
            id_label.pack(side="left", padx=10, pady=8)
            
            # Name
            name_label = ctk.CTkLabel(
                row_frame,
                text=student['name'],
                font=ctk.CTkFont(size=12),
                text_color=COLORS["text"],
                width=200,
                anchor="w"
            )
            name_label.pack(side="left", padx=10, pady=8)
            
            # Time
            time_label = ctk.CTkLabel(
                row_frame,
                text=time_marked,
                font=ctk.CTkFont(size=12),
                text_color=COLORS["text"],
                width=100
            )
            time_label.pack(side="left", padx=10, pady=8)
            
            # Status
            status_text = "✅ Present" if is_present else "❌ Absent"
            status_color = COLORS["success"] if is_present else COLORS["error"]
            
            status_label = ctk.CTkLabel(
                row_frame,
                text=status_text,
                font=ctk.CTkFont(size=12, weight="bold"),
                text_color=status_color,
                width=100
            )
            status_label.pack(side="left", padx=10, pady=8)
