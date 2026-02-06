"""
Main Window - Application Dashboard
Modern GUI using CustomTkinter with navigation sidebar
"""
import customtkinter as ctk
from PIL import Image, ImageTk
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from config import COLORS
from modules.face_recognition_module import FaceRecognitionModule
from modules.attendance_manager import AttendanceManager
from modules.student_manager import StudentManager
from modules.voice_announcer import VoiceAnnouncer
from modules.report_generator import ReportGenerator
from modules.robot_widget import RobotWidget

# Import page modules (will be created)
from gui.mark_attendance_page import MarkAttendancePage
from gui.register_student_page import RegisterStudentPage
from gui.view_attendance_page import ViewAttendancePage
from gui.report_page import ReportPage
from gui.manage_students_page import ManageStudentsPage


class MainWindow(ctk.CTk):
    """Main application window with navigation"""
    
    def __init__(self):
        super().__init__()
        
        # Configure window
        self.title("Student Attendance System")
        self.geometry("1200x700")
        self.minsize(1000, 600)
        
        # Set appearance
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        # Configure colors
        self.configure(fg_color=COLORS["background"])
        
        # Initialize modules
        self._init_modules()
        
        # Build UI
        self._create_layout()
        self._create_sidebar()
        self._create_content_area()
        
        # Load dashboard by default
        self._show_dashboard()
        
        # Bind close event
        self.protocol("WM_DELETE_WINDOW", self._on_close)
    
    def _init_modules(self):
        """Initialize all backend modules"""
        self.face_module = FaceRecognitionModule()
        self.attendance_manager = AttendanceManager()
        self.student_manager = StudentManager(self.face_module)
        self.voice_announcer = VoiceAnnouncer()
        self.report_generator = ReportGenerator(self.attendance_manager, self.face_module)
    
    def _create_layout(self):
        """Create main layout grid"""
        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)
    
    def _create_sidebar(self):
        """Create navigation sidebar"""
        self.sidebar = ctk.CTkFrame(
            self,
            width=250,
            corner_radius=0,
            fg_color=COLORS["surface"]
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_rowconfigure(10, weight=1)
        
        # App Title
        title_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        title_frame.grid(row=0, column=0, padx=20, pady=(30, 10), sticky="ew")
        
        title_label = ctk.CTkLabel(
            title_frame,
            text="📋 Attendance",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=COLORS["text"]
        )
        title_label.pack(anchor="w")
        
        subtitle_label = ctk.CTkLabel(
            title_frame,
            text="Face Recognition System",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"]
        )
        subtitle_label.pack(anchor="w")
        
        # Separator
        separator = ctk.CTkFrame(self.sidebar, height=2, fg_color=COLORS["accent"])
        separator.grid(row=1, column=0, padx=20, pady=20, sticky="ew")
        
        # Navigation buttons
        self.nav_buttons = {}
        
        nav_items = [
            ("🏠", "Dashboard", self._show_dashboard),
            ("📸", "Mark Attendance", self._show_mark_attendance),
            ("👤", "Register Student", self._show_register_student),
            ("👥", "Manage Students", self._show_manage_students),
            ("📊", "View Attendance", self._show_view_attendance),
            ("📄", "Reports", self._show_reports),
        ]
        
        for i, (icon, text, command) in enumerate(nav_items):
            btn = ctk.CTkButton(
                self.sidebar,
                text=f"  {icon}  {text}",
                font=ctk.CTkFont(size=14),
                height=45,
                anchor="w",
                corner_radius=10,
                fg_color="transparent",
                hover_color=COLORS["accent"],
                text_color=COLORS["text"],
                command=command
            )
            btn.grid(row=i+2, column=0, padx=15, pady=5, sticky="ew")
            self.nav_buttons[text] = btn
        
        # Stats at bottom
        self._create_sidebar_stats()
    
    def _create_sidebar_stats(self):
        """Create statistics display at sidebar bottom"""
        stats_frame = ctk.CTkFrame(
            self.sidebar,
            fg_color=COLORS["accent"],
            corner_radius=15
        )
        stats_frame.grid(row=11, column=0, padx=15, pady=20, sticky="ew")
        
        # Total students
        self.total_students_label = ctk.CTkLabel(
            stats_frame,
            text=f"👥 Students: {self.face_module.get_student_count()}",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["text"]
        )
        self.total_students_label.pack(padx=15, pady=(15, 5), anchor="w")
        
        # Today's attendance - filter by registered students
        all_students = self.face_module.get_all_students()
        registered_ids = set(str(s['id']) for s in all_students)
        present_today = self.attendance_manager.get_present_count(registered_ids=registered_ids)
        self.today_attendance_label = ctk.CTkLabel(
            stats_frame,
            text=f"✅ Present Today: {present_today}",
            font=ctk.CTkFont(size=13),
            text_color=COLORS["success"]
        )
        self.today_attendance_label.pack(padx=15, pady=(5, 15), anchor="w")
    
    def _create_content_area(self):
        """Create the main content area"""
        self.content_frame = ctk.CTkFrame(
            self,
            corner_radius=0,
            fg_color=COLORS["background"]
        )
        self.content_frame.grid(row=0, column=1, sticky="nsew", padx=(0, 0))
        self.content_frame.grid_columnconfigure(0, weight=1)
        self.content_frame.grid_rowconfigure(0, weight=1)
        
        # Placeholder for pages
        self.current_page = None
    
    def _set_active_nav(self, button_name: str):
        """Highlight the active navigation button"""
        for name, btn in self.nav_buttons.items():
            if name == button_name:
                btn.configure(fg_color=COLORS["primary"])
            else:
                btn.configure(fg_color="transparent")
    
    def _clear_content(self):
        """Clear the content area"""
        if self.current_page:
            self.current_page.destroy()
            self.current_page = None
    
    def _show_dashboard(self):
        """Show dashboard page"""
        self._set_active_nav("Dashboard")
        self._clear_content()
        self.current_page = DashboardPage(self.content_frame, self)
        self.current_page.pack(fill="both", expand=True)
    
    def _show_mark_attendance(self):
        """Show mark attendance page"""
        self._set_active_nav("Mark Attendance")
        self._clear_content()
        self.current_page = MarkAttendancePage(self.content_frame, self)
        self.current_page.pack(fill="both", expand=True)
    
    def _show_register_student(self):
        """Show register student page"""
        self._set_active_nav("Register Student")
        self._clear_content()
        self.current_page = RegisterStudentPage(self.content_frame, self)
        self.current_page.pack(fill="both", expand=True)
    
    def _show_manage_students(self):
        """Show manage students page"""
        self._set_active_nav("Manage Students")
        self._clear_content()
        self.current_page = ManageStudentsPage(self.content_frame, self)
        self.current_page.pack(fill="both", expand=True)
    
    def _show_view_attendance(self):
        """Show view attendance page"""
        self._set_active_nav("View Attendance")
        self._clear_content()
        self.current_page = ViewAttendancePage(self.content_frame, self)
        self.current_page.pack(fill="both", expand=True)
    
    def _show_reports(self):
        """Show reports page"""
        self._set_active_nav("Reports")
        self._clear_content()
        self.current_page = ReportPage(self.content_frame, self)
        self.current_page.pack(fill="both", expand=True)
    
    def update_stats(self):
        """Update sidebar statistics"""
        self.total_students_label.configure(
            text=f"👥 Students: {self.face_module.get_student_count()}"
        )
        # Get registered student IDs to filter out deleted students
        all_students = self.face_module.get_all_students()
        registered_ids = set(str(s['id']) for s in all_students)
        present_today = self.attendance_manager.get_present_count(registered_ids=registered_ids)
        self.today_attendance_label.configure(
            text=f"✅ Present Today: {present_today}"
        )
    
    def _on_close(self):
        """Handle window close event"""
        # Stop voice announcer
        self.voice_announcer.stop()
        # Destroy window
        self.destroy()


class DashboardPage(ctk.CTkFrame):
    """Dashboard/Home page with quick overview"""
    
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self._create_widgets()
    
    def _create_widgets(self):
        """Create dashboard widgets"""
        # Header
        header = ctk.CTkLabel(
            self,
            text="📊 Dashboard",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["text"]
        )
        header.pack(pady=(30, 10), padx=30, anchor="w")
        
        # Welcome message
        # Welcome Section with Robot
        welcome_frame = ctk.CTkFrame(self, fg_color="transparent")
        welcome_frame.pack(fill="x", padx=30, pady=(0, 20))
        
        # Text side
        text_frame = ctk.CTkFrame(welcome_frame, fg_color="transparent")
        text_frame.pack(side="left", fill="y")
        
        from datetime import datetime
        hour = datetime.now().hour
        greeting = "Good Morning" if hour < 12 else "Good Afternoon" if hour < 18 else "Good Evening"
        
        welcome_title = ctk.CTkLabel(
            text_frame,
            text=f"{greeting}!",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["text"]
        )
        welcome_title.pack(anchor="w")
        
        welcome_subtitle = ctk.CTkLabel(
            text_frame,
            text="Welcome to the Student Attendance System.",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
        welcome_subtitle.pack(anchor="w", pady=(5, 0))
        
        # Robot Mascot
        self.robot = RobotWidget(welcome_frame, width=120, height=120)
        self.robot.pack(side="right", padx=20)
        
        # Stats cards container
        cards_frame = ctk.CTkFrame(self, fg_color="transparent")
        cards_frame.pack(fill="x", padx=30)
        
        # Get statistics
        total_students = self.app.face_module.get_student_count()
        # Get registered student IDs to filter out deleted students
        all_students = self.app.face_module.get_all_students()
        registered_ids = set(str(s['id']) for s in all_students)
        present_today = self.app.attendance_manager.get_present_count(registered_ids=registered_ids)
        absent_today = total_students - present_today
        attendance_rate = (present_today / total_students * 100) if total_students > 0 else 0
        
        # Create stat cards
        self._create_stat_card(cards_frame, "👥", "Total Students", str(total_students), COLORS["primary"], 0)
        self._create_stat_card(cards_frame, "✅", "Present Today", str(present_today), COLORS["success"], 1)
        self._create_stat_card(cards_frame, "❌", "Absent Today", str(absent_today), COLORS["error"], 2)
        self._create_stat_card(cards_frame, "📈", "Attendance Rate", f"{attendance_rate:.1f}%", COLORS["warning"], 3)
        
        # Configure grid weights
        for i in range(4):
            cards_frame.grid_columnconfigure(i, weight=1)
        
        # Quick actions section
        actions_label = ctk.CTkLabel(
            self,
            text="⚡ Quick Actions",
            font=ctk.CTkFont(size=20, weight="bold"),
            text_color=COLORS["text"]
        )
        actions_label.pack(pady=(40, 20), padx=30, anchor="w")
        
        actions_frame = ctk.CTkFrame(self, fg_color="transparent")
        actions_frame.pack(fill="x", padx=30)
        
        # Quick action buttons
        mark_btn = ctk.CTkButton(
            actions_frame,
            text="📸  Mark Attendance",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=60,
            width=200,
            corner_radius=15,
            fg_color=COLORS["success"],
            hover_color="#00b359",
            command=self.app._show_mark_attendance
        )
        mark_btn.grid(row=0, column=0, padx=(0, 15), pady=10)
        
        register_btn = ctk.CTkButton(
            actions_frame,
            text="👤  Register Student",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=60,
            width=200,
            corner_radius=15,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self.app._show_register_student
        )
        register_btn.grid(row=0, column=1, padx=15, pady=10)
        
        report_btn = ctk.CTkButton(
            actions_frame,
            text="📄  Generate Report",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=60,
            width=200,
            corner_radius=15,
            fg_color=COLORS["warning"],
            hover_color="#e69500",
            command=self.app._show_reports
        )
        report_btn.grid(row=0, column=2, padx=15, pady=10)
    
    def _create_stat_card(self, parent, icon, title, value, color, column):
        """Create a statistics card with futuristic design"""
        card = ctk.CTkFrame(
            parent,
            fg_color=COLORS["surface"],
            corner_radius=15,
            border_width=2,
            border_color=color
        )
        card.grid(row=0, column=column, padx=10, pady=10, sticky="ew")
        
        # Icon bubble
        icon_frame = ctk.CTkFrame(card, fg_color=color, width=40, height=40, corner_radius=20)
        icon_frame.pack(pady=(15, 5), padx=15, anchor="w")
        icon_frame.pack_propagate(False)
        
        icon_label = ctk.CTkLabel(
            icon_frame,
            text=icon,
            font=ctk.CTkFont(size=20)
        )
        icon_label.place(relx=0.5, rely=0.5, anchor="center")
        
        # Value
        value_label = ctk.CTkLabel(
            card,
            text=value,
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color=COLORS["text"]
        )
        value_label.pack(padx=15, pady=(5, 0), anchor="w")
        
        # Title
        title_label = ctk.CTkLabel(
            card,
            text=title,
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"]
        )
        title_label.pack(padx=15, pady=(0, 15), anchor="w")
