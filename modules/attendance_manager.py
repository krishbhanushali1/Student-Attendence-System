"""
Attendance Manager Module
Handles marking, viewing, and exporting attendance records
"""
import os
import pandas as pd
from datetime import datetime, date
from typing import List, Dict, Optional, Tuple
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import ATTENDANCE_DIR, STUDENTS_CSV


class AttendanceManager:
    """Manages attendance records stored in CSV files"""
    
    def __init__(self):
        self.today = date.today()
        self._ensure_files_exist()
    
    def _ensure_files_exist(self):
        """Ensure necessary directories and files exist"""
        os.makedirs(ATTENDANCE_DIR, exist_ok=True)
    
    def _get_attendance_file(self, target_date: date = None) -> str:
        """Get the attendance file path for a specific date"""
        if target_date is None:
            target_date = date.today()
        filename = f"attendance_{target_date.strftime('%Y-%m-%d')}.csv"
        return os.path.join(ATTENDANCE_DIR, filename)
    
    def _create_attendance_file(self, filepath: str):
        """Create a new attendance file with headers"""
        df = pd.DataFrame(columns=['StudentID', 'Name', 'Time', 'Status', 'Date'])
        df.to_csv(filepath, index=False)
    
    def mark_attendance(self, student_id: str, name: str) -> Tuple[bool, str]:
        """
        Mark attendance for a student
        
        Args:
            student_id: Student's unique ID
            name: Student's name
        
        Returns:
            (success, message) tuple
        """
        today = date.today()
        filepath = self._get_attendance_file(today)
        
        # Create file if doesn't exist
        if not os.path.exists(filepath):
            self._create_attendance_file(filepath)
        
        # Read existing attendance
        df = pd.read_csv(filepath)
        
        # Check if already marked
        if not df[df['StudentID'].astype(str) == str(student_id)].empty:
            return False, f"{name}'s attendance is already marked for today"
        
        # Add new attendance record
        current_time = datetime.now().strftime('%H:%M:%S')
        new_record = pd.DataFrame([{
            'StudentID': student_id,
            'Name': name,
            'Time': current_time,
            'Status': 'Present',
            'Date': today.strftime('%Y-%m-%d')
        }])
        
        df = pd.concat([df, new_record], ignore_index=True)
        df.to_csv(filepath, index=False)
        
        return True, f"Attendance marked for {name}"
    
    def is_already_marked(self, student_id: str, target_date: date = None) -> bool:
        """Check if student's attendance is already marked for a date"""
        if target_date is None:
            target_date = date.today()
        
        filepath = self._get_attendance_file(target_date)
        
        if not os.path.exists(filepath):
            return False
        
        df = pd.read_csv(filepath)
        return not df[df['StudentID'].astype(str) == str(student_id)].empty
    
    def get_today_attendance(self) -> pd.DataFrame:
        """Get today's attendance records"""
        return self.get_attendance_by_date(date.today())
    
    def get_attendance_by_date(self, target_date: date) -> pd.DataFrame:
        """Get attendance records for a specific date"""
        filepath = self._get_attendance_file(target_date)
        
        if not os.path.exists(filepath):
            return pd.DataFrame(columns=['StudentID', 'Name', 'Time', 'Status', 'Date'])
        
        return pd.read_csv(filepath)
    
    def get_present_count(self, target_date: date = None, registered_ids: set = None) -> int:
        """Get count of present students for a date
        
        Args:
            target_date: Date to check (default: today)
            registered_ids: Optional set of registered student IDs to filter by
        """
        if target_date is None:
            target_date = date.today()
        df = self.get_attendance_by_date(target_date)
        if df.empty:
            return 0
        
        # Get unique present student IDs
        present_df = df[df['Status'] == 'Present']
        present_ids = set(present_df['StudentID'].astype(str).unique())
        
        # If registered_ids provided, only count those
        if registered_ids is not None:
            present_ids = present_ids.intersection(registered_ids)
        
        return len(present_ids)
    
    def get_absent_students(self, all_students: List[Dict], target_date: date = None) -> List[Dict]:
        """Get list of absent students for a date"""
        if target_date is None:
            target_date = date.today()
        
        attendance = self.get_attendance_by_date(target_date)
        present_ids = set(attendance['StudentID'].astype(str).tolist())
        
        absent = []
        for student in all_students:
            if str(student['id']) not in present_ids:
                absent.append(student)
        
        return absent
    
    def get_attendance_records(self, start_date: date = None, end_date: date = None) -> pd.DataFrame:
        """Get attendance records for a date range"""
        if start_date is None:
            start_date = date.today()
        if end_date is None:
            end_date = date.today()
        
        all_records = []
        current_date = start_date
        
        while current_date <= end_date:
            df = self.get_attendance_by_date(current_date)
            if not df.empty:
                all_records.append(df)
            current_date = date.fromordinal(current_date.toordinal() + 1)
        
        if all_records:
            return pd.concat(all_records, ignore_index=True)
        return pd.DataFrame(columns=['StudentID', 'Name', 'Time', 'Status', 'Date'])
    
    def get_available_dates(self) -> List[date]:
        """Get list of dates for which attendance records exist"""
        dates = []
        for filename in os.listdir(ATTENDANCE_DIR):
            if filename.startswith('attendance_') and filename.endswith('.csv'):
                date_str = filename.replace('attendance_', '').replace('.csv', '')
                try:
                    d = datetime.strptime(date_str, '%Y-%m-%d').date()
                    dates.append(d)
                except ValueError:
                    continue
        return sorted(dates, reverse=True)
    
    def delete_attendance(self, target_date: date) -> Tuple[bool, str]:
        """Delete attendance records for a specific date"""
        filepath = self._get_attendance_file(target_date)
        
        if not os.path.exists(filepath):
            return False, "No attendance records found for this date"
        
        os.remove(filepath)
        return True, f"Attendance for {target_date.strftime('%Y-%m-%d')} deleted"
