"""
Report Generator Module
Generates daily attendance reports and statistics
"""
import os
import pandas as pd
from datetime import datetime, date
from typing import Dict, List, Tuple
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import ATTENDANCE_DIR


class ReportGenerator:
    """Generates attendance reports and statistics"""
    
    def __init__(self, attendance_manager, face_recognition_module):
        self.attendance_manager = attendance_manager
        self.face_module = face_recognition_module
    
    def get_daily_statistics(self, target_date: date = None) -> Dict:
        """
        Get attendance statistics for a specific date
        
        Returns:
            Dictionary with statistics
        """
        if target_date is None:
            target_date = date.today()
        
        # Get all registered students
        all_students = self.face_module.get_all_students()
        total_students = len(all_students)
        
        # Get attendance for the date
        attendance = self.attendance_manager.get_attendance_by_date(target_date)
        
        # Get IDs of registered students
        registered_ids = set(str(s['id']) for s in all_students)
        
        # Count only registered students who are present
        present_ids = set()
        if not attendance.empty:
            raw_present_ids = set(attendance['StudentID'].astype(str).tolist())
            present_ids = raw_present_ids.intersection(registered_ids)
            
        present_count = len(present_ids)
        absent_count = total_students - present_count
        
        # Calculate percentage
        attendance_percentage = (present_count / total_students * 100) if total_students > 0 else 0
        
        # Get present and absent student lists
        # present_ids is already calculated correctly above
        
        present_students = []
        absent_students = []
        
        for student in all_students:
            if str(student['id']) in present_ids:
                # Find the attendance record for this student
                record = attendance[attendance['StudentID'].astype(str) == str(student['id'])]
                if not record.empty:
                    present_students.append({
                        'id': student['id'],
                        'name': student['name'],
                        'time': record.iloc[0]['Time']
                    })
            else:
                absent_students.append({
                    'id': student['id'],
                    'name': student['name']
                })
        
        return {
            'date': target_date.strftime('%Y-%m-%d'),
            'date_formatted': target_date.strftime('%B %d, %Y'),
            'total_students': total_students,
            'present_count': present_count,
            'absent_count': absent_count,
            'attendance_percentage': round(attendance_percentage, 1),
            'present_students': present_students,
            'absent_students': absent_students
        }
    
    def generate_daily_report(self, target_date: date = None) -> str:
        """
        Generate a formatted daily report as text
        
        Returns:
            Formatted report string
        """
        stats = self.get_daily_statistics(target_date)
        
        report = []
        report.append("=" * 60)
        report.append("         STUDENT ATTENDANCE REPORT")
        report.append("=" * 60)
        report.append(f"\nDate: {stats['date_formatted']}")
        report.append(f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
        report.append("\n" + "-" * 60)
        report.append("SUMMARY")
        report.append("-" * 60)
        report.append(f"Total Students:      {stats['total_students']}")
        report.append(f"Present:             {stats['present_count']}")
        report.append(f"Absent:              {stats['absent_count']}")
        report.append(f"Attendance Rate:     {stats['attendance_percentage']}%")
        
        if stats['present_students']:
            report.append("\n" + "-" * 60)
            report.append("PRESENT STUDENTS")
            report.append("-" * 60)
            report.append(f"{'ID':<10} {'Name':<25} {'Time':<10}")
            report.append("-" * 45)
            for student in stats['present_students']:
                report.append(f"{student['id']:<10} {student['name']:<25} {student['time']:<10}")
        
        if stats['absent_students']:
            report.append("\n" + "-" * 60)
            report.append("ABSENT STUDENTS")
            report.append("-" * 60)
            report.append(f"{'ID':<10} {'Name':<25}")
            report.append("-" * 35)
            for student in stats['absent_students']:
                report.append(f"{student['id']:<10} {student['name']:<25}")
        
        report.append("\n" + "=" * 60)
        report.append("              END OF REPORT")
        report.append("=" * 60)
        
        return "\n".join(report)
    
    def export_to_csv(self, target_date: date = None, include_absent: bool = True) -> Tuple[bool, str]:
        """
        Export attendance report to CSV file
        
        Args:
            target_date: Date for the report
            include_absent: Whether to include absent students
        
        Returns:
            (success, filepath or error message)
        """
        if target_date is None:
            target_date = date.today()
        
        stats = self.get_daily_statistics(target_date)
        
        # Prepare data
        rows = []
        
        for student in stats['present_students']:
            rows.append({
                'StudentID': student['id'],
                'Name': student['name'],
                'Status': 'Present',
                'Time': student['time'],
                'Date': stats['date']
            })
        
        if include_absent:
            for student in stats['absent_students']:
                rows.append({
                    'StudentID': student['id'],
                    'Name': student['name'],
                    'Status': 'Absent',
                    'Time': '-',
                    'Date': stats['date']
                })
        
        # Create DataFrame and export
        df = pd.DataFrame(rows)
        
        filename = f"report_{target_date.strftime('%Y-%m-%d')}.csv"
        filepath = os.path.join(ATTENDANCE_DIR, filename)
        
        try:
            df.to_csv(filepath, index=False)
            return True, filepath
        except Exception as e:
            return False, str(e)
    
    def get_student_attendance_history(self, student_id: str) -> List[Dict]:
        """Get attendance history for a specific student"""
        history = []
        dates = self.attendance_manager.get_available_dates()
        
        for d in dates:
            attendance = self.attendance_manager.get_attendance_by_date(d)
            record = attendance[attendance['StudentID'].astype(str) == str(student_id)]
            
            if not record.empty:
                history.append({
                    'date': d.strftime('%Y-%m-%d'),
                    'status': 'Present',
                    'time': record.iloc[0]['Time']
                })
            else:
                history.append({
                    'date': d.strftime('%Y-%m-%d'),
                    'status': 'Absent',
                    'time': '-'
                })
        
        return history
