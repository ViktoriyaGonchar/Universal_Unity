"""
Education Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class CreateCourseRequest(BaseModel):
    """Create course request schema"""
    course_name: str = Field(..., description="Course name")
    description: str = Field(..., description="Course description")
    instructor: str = Field(..., description="Instructor name")
    lessons: Optional[List[Dict[str, Any]]] = Field(None, description="Optional list of lessons")


class AddLessonRequest(BaseModel):
    """Add lesson request schema"""
    course_id: str = Field(..., description="Course ID")
    lesson_title: str = Field(..., description="Lesson title")
    lesson_type: str = Field(..., description="Lesson type: video, text, quiz, assignment")
    content: Dict[str, Any] = Field(..., description="Lesson content")


class EnrollStudentRequest(BaseModel):
    """Enroll student request schema"""
    course_id: str = Field(..., description="Course ID")
    student_id: str = Field(..., description="Student ID")
    student_name: str = Field(..., description="Student name")


class UpdateProgressRequest(BaseModel):
    """Update progress request schema"""
    student_id: str = Field(..., description="Student ID")
    course_id: str = Field(..., description="Course ID")
    lesson_id: str = Field(..., description="Lesson ID")
    completed: bool = Field(True, description="Whether lesson is completed")


class CourseInfo(BaseModel):
    """Course information schema"""
    course_id: str
    course_name: str
    instructor: str
    lesson_count: int
    student_count: int
    created_at: str


class CreateTaskRequest(BaseModel):
    """Create task request schema"""
    task_title: str = Field(..., description="Task title")
    description: str = Field(..., description="Task description")
    language: str = Field(..., description="Programming language")
    difficulty: str = Field(..., description="Difficulty: beginner, intermediate, advanced")
    test_cases: Optional[List[Dict[str, Any]]] = Field(None, description="Test cases")
    hints: Optional[List[str]] = Field(None, description="Optional hints")


class SubmitSolutionRequest(BaseModel):
    """Submit solution request schema"""
    task_id: str = Field(..., description="Task ID")
    student_id: str = Field(..., description="Student ID")
    code: str = Field(..., description="Solution code")
    language: str = Field(..., description="Programming language")


class TaskInfo(BaseModel):
    """Task information schema"""
    task_id: str
    task_title: str
    language: str
    difficulty: str
    test_case_count: int
    created_at: str

