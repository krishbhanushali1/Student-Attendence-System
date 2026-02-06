"""
Report Page
Generate and export daily attendance reports
"""
import customtkinter as ctk
from datetime import date, datetime, timedelta
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import COLORS, ATTENDANCE_DIR


class ReportPage(ctk.CTkFrame):
    """Page for generating attendance reports"""
    
    def __init__(self, parent, app):
        super().__init__(parent, fg_color="transparent")
        self.app = app
        self.selected_date = date.today()
        
        self._create_widgets()
    
    def _create_widgets(self):
        """Create page widgets"""
        # Header
        header = ctk.CTkLabel(
            self,
            text="📄 Generate Report",
            font=ctk.CTkFont(size=28, weight="bold"),
            text_color=COLORS["text"]
        )
        header.pack(pady=(30, 5), padx=30, anchor="w")
        
        instruction = ctk.CTkLabel(
            self,
            text="Generate and export daily attendance reports.",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text_secondary"]
        )
        instruction.pack(pady=(0, 20), padx=30, anchor="w")
        
        # Main content
        content_frame = ctk.CTkFrame(self, fg_color="transparent")
        content_frame.pack(fill="both", expand=True, padx=30, pady=10)
        content_frame.grid_columnconfigure(0, weight=1)
        content_frame.grid_columnconfigure(1, weight=2)
        content_frame.grid_rowconfigure(0, weight=1)
        
        # Left side - Controls
        controls_frame = ctk.CTkFrame(content_frame, fg_color=COLORS["surface"], corner_radius=15)
        controls_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 15))
        
        controls_title = ctk.CTkLabel(
            controls_frame,
            text="⚙️ Report Options",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text"]
        )
        controls_title.pack(pady=(20, 20), padx=20, anchor="w")
        
        # Date selection
        date_label = ctk.CTkLabel(
            controls_frame,
            text="Select Date:",
            font=ctk.CTkFont(size=14),
            text_color=COLORS["text"]
        )
        date_label.pack(pady=(10, 5), padx=20, anchor="w")
        
        self.date_entry = ctk.CTkEntry(
            controls_frame,
            height=40,
            font=ctk.CTkFont(size=14),
            placeholder_text="YYYY-MM-DD",
            fg_color=COLORS["background"],
            border_color=COLORS["accent"]
        )
        self.date_entry.pack(fill="x", pady=(0, 10), padx=20)
        self.date_entry.insert(0, self.selected_date.strftime("%Y-%m-%d"))
        
        # Quick date buttons
        quick_frame = ctk.CTkFrame(controls_frame, fg_color="transparent")
        quick_frame.pack(fill="x", padx=20, pady=5)
        
        today_btn = ctk.CTkButton(
            quick_frame,
            text="Today",
            font=ctk.CTkFont(size=12),
            height=30,
            corner_radius=8,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=lambda: self._set_date(date.today())
        )
        today_btn.pack(side="left", expand=True, fill="x", padx=(0, 5))
        
        yesterday_btn = ctk.CTkButton(
            quick_frame,
            text="Yesterday",
            font=ctk.CTkFont(size=12),
            height=30,
            corner_radius=8,
            fg_color=COLORS["accent"],
            hover_color=COLORS["primary_hover"],
            command=lambda: self._set_date(date.today() - timedelta(days=1))
        )
        yesterday_btn.pack(side="left", expand=True, fill="x", padx=(5, 0))
        
        # Include absent checkbox
        self.include_absent_var = ctk.BooleanVar(value=True)
        include_absent_cb = ctk.CTkCheckBox(
            controls_frame,
            text="Include absent students",
            font=ctk.CTkFont(size=13),
            variable=self.include_absent_var,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"]
        )
        include_absent_cb.pack(pady=(20, 10), padx=20, anchor="w")
        
        # Generate button
        generate_btn = ctk.CTkButton(
            controls_frame,
            text="📊 Generate Report",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=45,
            corner_radius=10,
            fg_color=COLORS["primary"],
            hover_color=COLORS["primary_hover"],
            command=self._generate_report
        )
        generate_btn.pack(fill="x", pady=(30, 10), padx=20)
        
        # Export button
        export_btn = ctk.CTkButton(
            controls_frame,
            text="💾 Export to CSV",
            font=ctk.CTkFont(size=14, weight="bold"),
            height=45,
            corner_radius=10,
            fg_color=COLORS["success"],
            hover_color="#00b359",
            command=self._export_report
        )
        export_btn.pack(fill="x", pady=10, padx=20)
        
        # Status
        self.status_label = ctk.CTkLabel(
            controls_frame,
            text="",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text_secondary"],
            wraplength=200
        )
        self.status_label.pack(pady=10, padx=20)
        
        # Statistics summary
        stats_frame = ctk.CTkFrame(controls_frame, fg_color=COLORS["accent"], corner_radius=10)
        stats_frame.pack(fill="x", pady=(20, 20), padx=20)
        
        stats_title = ctk.CTkLabel(
            stats_frame,
            text="📈 Quick Stats",
            font=ctk.CTkFont(size=14, weight="bold"),
            text_color=COLORS["text"]
        )
        stats_title.pack(pady=(10, 5))
        
        self.total_label = ctk.CTkLabel(
            stats_frame,
            text="Total Students: -",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["text"]
        )
        self.total_label.pack(pady=2)
        
        self.present_label = ctk.CTkLabel(
            stats_frame,
            text="Present: -",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["success"]
        )
        self.present_label.pack(pady=2)
        
        self.absent_label = ctk.CTkLabel(
            stats_frame,
            text="Absent: -",
            font=ctk.CTkFont(size=12),
            text_color=COLORS["error"]
        )
        self.absent_label.pack(pady=2)
        
        self.rate_label = ctk.CTkLabel(
            stats_frame,
            text="Attendance Rate: -",
            font=ctk.CTkFont(size=12, weight="bold"),
            text_color=COLORS["warning"]
        )
        self.rate_label.pack(pady=(2, 10))
        
        # Right side - Report preview
        preview_frame = ctk.CTkFrame(content_frame, fg_color=COLORS["surface"], corner_radius=15)
        preview_frame.grid(row=0, column=1, sticky="nsew")
        
        preview_title = ctk.CTkLabel(
            preview_frame,
            text="📋 Report Preview",
            font=ctk.CTkFont(size=18, weight="bold"),
            text_color=COLORS["text"]
        )
        preview_title.pack(pady=(20, 10), padx=20, anchor="w")
        
        # Report text area
        self.report_text = ctk.CTkTextbox(
            preview_frame,
            font=ctk.CTkFont(family="Consolas", size=12),
            fg_color=COLORS["background"],
            text_color=COLORS["text"],
            corner_radius=10
        )
        self.report_text.pack(fill="both", expand=True, padx=20, pady=(0, 20))
        
        # Default message
        self.report_text.insert("1.0", "Click 'Generate Report' to preview the attendance report.\n\n"
                                       "The report will show:\n"
                                       "  • Summary statistics\n"
                                       "  • List of present students with time\n"
                                       "  • List of absent students")
    
    def _set_date(self, new_date):
        """Set selected date"""
        self.selected_date = new_date
        self.date_entry.delete(0, 'end')
        self.date_entry.insert(0, new_date.strftime("%Y-%m-%d"))
    
    def _parse_date(self):
        """Parse date from entry"""
        date_str = self.date_entry.get().strip()
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        except ValueError:
            self.status_label.configure(
                text="❌ Invalid date format",
                text_color=COLORS["error"]
            )
            return None
    
    def _generate_report(self):
        """Generate and display the report"""
        target_date = self._parse_date()
        if not target_date:
            return
        
        self.selected_date = target_date
        
        # Get statistics
        stats = self.app.report_generator.get_daily_statistics(target_date)
        
        # Update stats labels
        self.total_label.configure(text=f"Total Students: {stats['total_students']}")
        self.present_label.configure(text=f"Present: {stats['present_count']}")
        self.absent_label.configure(text=f"Absent: {stats['absent_count']}")
        self.rate_label.configure(text=f"Attendance Rate: {stats['attendance_percentage']}%")
        
        # Generate report text
        report = self.app.report_generator.generate_daily_report(target_date)
        
        # Display report
        self.report_text.delete("1.0", "end")
        self.report_text.insert("1.0", report)
        
        self.status_label.configure(
            text=f"✅ Report generated for {target_date.strftime('%Y-%m-%d')}",
            text_color=COLORS["success"]
        )
    
    def _export_report(self):
        """Export report to CSV"""
        target_date = self._parse_date()
        if not target_date:
            return
        
        include_absent = self.include_absent_var.get()
        
        success, result = self.app.report_generator.export_to_csv(target_date, include_absent)
        
        if success:
            self.status_label.configure(
                text=f"✅ Exported to:\n{os.path.basename(result)}",
                text_color=COLORS["success"]
            )
            
            # Voice announcement
            self.app.voice_announcer.speak("Report exported successfully")
            
            # Try to open the folder
            try:
                os.startfile(ATTENDANCE_DIR)
            except:
                pass
        else:
            self.status_label.configure(
                text=f"❌ Export failed: {result}",
                text_color=COLORS["error"]
            )
