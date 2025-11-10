"""
Education endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, List, Dict, Any
from app.schemas.education import (
    CreateCourseRequest,
    AddLessonRequest,
    EnrollStudentRequest,
    UpdateProgressRequest,
    CourseInfo,
    CreateTaskRequest,
    SubmitSolutionRequest,
    TaskInfo
)
from app.services.learn_platform import LearnPlatformService
from app.services.code_mentor import CodeMentorService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize services
learn_platform_service = LearnPlatformService()
code_mentor_service = CodeMentorService()


# Learn Platform
@router.post("/learn-platform/create-course")
async def learn_platform_create_course(request: CreateCourseRequest):
    """
    Learn Platform - Create a new course
    
    Create courses with:
    - Video lectures
    - Text lessons
    - Quizzes
    - Assignments
    - Progress tracking
    """
    try:
        result = learn_platform_service.create_course(
            course_name=request.course_name,
            description=request.description,
            instructor=request.instructor,
            lessons=request.lessons
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create course")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Course creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create course: {str(e)}"
        )


@router.get("/learn-platform/courses", response_model=List[CourseInfo])
async def learn_platform_courses():
    """List all courses"""
    try:
        courses = learn_platform_service.list_courses()
        return [CourseInfo(**course) for course in courses]
    except Exception as e:
        logger.error(f"Error listing courses: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list courses: {str(e)}"
        )


@router.get("/learn-platform/courses/{course_id}")
async def learn_platform_get_course(course_id: str):
    """Get course information"""
    try:
        course = learn_platform_service.get_course(course_id)
        if course:
            return {
                "status": "success",
                "course": course
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Course '{course_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting course: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get course: {str(e)}"
        )


@router.post("/learn-platform/lessons/add")
async def learn_platform_add_lesson(request: AddLessonRequest):
    """Add lesson to course"""
    try:
        result = learn_platform_service.add_lesson(
            course_id=request.course_id,
            lesson_title=request.lesson_title,
            lesson_type=request.lesson_type,
            content=request.content
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to add lesson")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Lesson addition error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add lesson: {str(e)}"
        )


@router.post("/learn-platform/enroll")
async def learn_platform_enroll(request: EnrollStudentRequest):
    """Enroll student in a course"""
    try:
        result = learn_platform_service.enroll_student(
            course_id=request.course_id,
            student_id=request.student_id,
            student_name=request.student_name
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to enroll student")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Enrollment error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to enroll student: {str(e)}"
        )


@router.post("/learn-platform/progress/update")
async def learn_platform_update_progress(request: UpdateProgressRequest):
    """Update student progress"""
    try:
        result = learn_platform_service.update_progress(
            student_id=request.student_id,
            course_id=request.course_id,
            lesson_id=request.lesson_id,
            completed=request.completed
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to update progress")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Progress update error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to update progress: {str(e)}"
        )


@router.get("/learn-platform/progress/{student_id}/{course_id}")
async def learn_platform_get_progress(student_id: str, course_id: str):
    """Get student progress for a course"""
    try:
        progress = learn_platform_service.get_student_progress(student_id, course_id)
        if progress:
            return {
                "status": "success",
                "progress": progress
            }
        else:
            raise HTTPException(
                status_code=404,
                detail="Progress not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting progress: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get progress: {str(e)}"
        )


# Code Mentor
@router.post("/code-mentor/tasks/create")
async def code_mentor_create_task(request: CreateTaskRequest):
    """
    Code Mentor - Create a programming task
    
    Create tasks with:
    - Problem descriptions
    - Test cases
    - Hints
    - Difficulty levels
    """
    try:
        result = code_mentor_service.create_task(
            task_title=request.task_title,
            description=request.description,
            language=request.language,
            difficulty=request.difficulty,
            test_cases=request.test_cases,
            hints=request.hints
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create task")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Task creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create task: {str(e)}"
        )


@router.get("/code-mentor/tasks", response_model=List[TaskInfo])
async def code_mentor_tasks(
    language: Optional[str] = None,
    difficulty: Optional[str] = None
):
    """Get programming tasks with optional filters"""
    try:
        tasks = code_mentor_service.list_tasks(
            language=language,
            difficulty=difficulty
        )
        return [TaskInfo(**task) for task in tasks]
    except Exception as e:
        logger.error(f"Error listing tasks: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list tasks: {str(e)}"
        )


@router.get("/code-mentor/tasks/{task_id}")
async def code_mentor_get_task(task_id: str):
    """Get task information"""
    try:
        task = code_mentor_service.get_task(task_id)
        if task:
            return {
                "status": "success",
                "task": task
            }
        else:
            raise HTTPException(
                status_code=404,
                detail=f"Task '{task_id}' not found"
            )
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error getting task: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get task: {str(e)}"
        )


@router.post("/code-mentor/submit")
async def code_mentor_submit(request: SubmitSolutionRequest):
    """
    Code Mentor - Submit solution for a task
    
    Submit solutions with:
    - Automatic code checking
    - Test case validation
    - AI-powered feedback
    """
    try:
        result = code_mentor_service.submit_solution(
            task_id=request.task_id,
            student_id=request.student_id,
            code=request.code,
            language=request.language
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to submit solution")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Solution submission error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to submit solution: {str(e)}"
        )
