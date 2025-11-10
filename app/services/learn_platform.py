"""
Learn Platform service - Online learning platform with video lectures, tests and progress tracking
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class LearnPlatformService:
    """Service for online learning platform"""
    
    def __init__(self):
        self.platform_dir = Path(settings.UPLOAD_DIR) / "learn_platform"
        self.platform_dir.mkdir(parents=True, exist_ok=True)
        self.courses_file = self.platform_dir / "courses.json"
        self.students_file = self.platform_dir / "students.json"
        self._courses = self._load_courses()
        self._students = self._load_students()
    
    def _load_courses(self) -> Dict[str, Any]:
        """Load courses from file"""
        if self.courses_file.exists():
            try:
                with open(self.courses_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_courses(self):
        """Save courses to file"""
        try:
            with open(self.courses_file, 'w', encoding='utf-8') as f:
                json.dump(self._courses, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving courses: {e}")
    
    def _load_students(self) -> Dict[str, Any]:
        """Load students from file"""
        if self.students_file.exists():
            try:
                with open(self.students_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_students(self):
        """Save students to file"""
        try:
            with open(self.students_file, 'w', encoding='utf-8') as f:
                json.dump(self._students, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving students: {e}")
    
    def create_course(
        self,
        course_name: str,
        description: str,
        instructor: str,
        lessons: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Create a new course
        
        Args:
            course_name: Course name
            description: Course description
            instructor: Instructor name
            lessons: Optional list of lessons
        
        Returns:
            Dictionary with course creation result
        """
        try:
            course_id = f"course_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            course_data = {
                "course_id": course_id,
                "course_name": course_name,
                "description": description,
                "instructor": instructor,
                "lessons": lessons or [],
                "students": [],
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._courses[course_id] = course_data
            self._save_courses()
            
            return {
                "success": True,
                "message": f"Course '{course_name}' created successfully",
                "course_id": course_id,
                "course": course_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_lesson(
        self,
        course_id: str,
        lesson_title: str,
        lesson_type: str,
        content: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Add lesson to course"""
        try:
            course = self._courses.get(course_id)
            if not course:
                return {
                    "success": False,
                    "error": f"Course '{course_id}' not found"
                }
            
            lesson_id = f"lesson_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            lesson_data = {
                "lesson_id": lesson_id,
                "lesson_title": lesson_title,
                "lesson_type": lesson_type,  # video, text, quiz, assignment
                "content": content,
                "created_at": datetime.now().isoformat()
            }
            
            course["lessons"].append(lesson_data)
            course["updated_at"] = datetime.now().isoformat()
            self._save_courses()
            
            return {
                "success": True,
                "message": "Lesson added successfully",
                "lesson_id": lesson_id,
                "lesson": lesson_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def enroll_student(
        self,
        course_id: str,
        student_id: str,
        student_name: str
    ) -> Dict[str, Any]:
        """Enroll student in course"""
        try:
            course = self._courses.get(course_id)
            if not course:
                return {
                    "success": False,
                    "error": f"Course '{course_id}' not found"
                }
            
            # Add to course students
            if student_id not in course["students"]:
                course["students"].append(student_id)
                course["updated_at"] = datetime.now().isoformat()
                self._save_courses()
            
            # Create or update student record
            if student_id not in self._students:
                self._students[student_id] = {
                    "student_id": student_id,
                    "student_name": student_name,
                    "courses": [],
                    "progress": {},
                    "created_at": datetime.now().isoformat()
                }
            
            # Add course to student
            if course_id not in self._students[student_id]["courses"]:
                self._students[student_id]["courses"].append(course_id)
                self._students[student_id]["progress"][course_id] = {
                    "completed_lessons": [],
                    "current_lesson": None,
                    "progress_percentage": 0,
                    "last_accessed": datetime.now().isoformat()
                }
                self._save_students()
            
            return {
                "success": True,
                "message": f"Student '{student_name}' enrolled successfully"
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def update_progress(
        self,
        student_id: str,
        course_id: str,
        lesson_id: str,
        completed: bool = True
    ) -> Dict[str, Any]:
        """Update student progress"""
        try:
            student = self._students.get(student_id)
            if not student:
                return {
                    "success": False,
                    "error": f"Student '{student_id}' not found"
                }
            
            if course_id not in student["progress"]:
                return {
                    "success": False,
                    "error": f"Student not enrolled in course '{course_id}'"
                }
            
            progress = student["progress"][course_id]
            
            if completed and lesson_id not in progress["completed_lessons"]:
                progress["completed_lessons"].append(lesson_id)
            
            # Calculate progress percentage
            course = self._courses.get(course_id)
            if course:
                total_lessons = len(course.get("lessons", []))
                completed_count = len(progress["completed_lessons"])
                progress["progress_percentage"] = int((completed_count / total_lessons * 100) if total_lessons > 0 else 0)
            
            progress["last_accessed"] = datetime.now().isoformat()
            self._save_students()
            
            return {
                "success": True,
                "message": "Progress updated successfully",
                "progress": progress
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_course(self, course_id: str) -> Optional[Dict[str, Any]]:
        """Get course information"""
        return self._courses.get(course_id)
    
    def list_courses(self) -> List[Dict[str, Any]]:
        """List all courses"""
        return [
            {
                "course_id": course_id,
                "course_name": course.get("course_name", ""),
                "instructor": course.get("instructor", ""),
                "lesson_count": len(course.get("lessons", [])),
                "student_count": len(course.get("students", [])),
                "created_at": course.get("created_at", "")
            }
            for course_id, course in self._courses.items()
        ]
    
    def get_student_progress(self, student_id: str, course_id: str) -> Optional[Dict[str, Any]]:
        """Get student progress for a course"""
        student = self._students.get(student_id)
        if student and course_id in student.get("progress", {}):
            return student["progress"][course_id]
        return None

