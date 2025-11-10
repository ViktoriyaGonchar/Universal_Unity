"""
Code Mentor service - AI assistant for learning programming with interactive tasks and code checking
"""
import json
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings
from openai import OpenAI


class CodeMentorService:
    """Service for AI programming mentor"""
    
    def __init__(self):
        self.mentor_dir = Path(settings.UPLOAD_DIR) / "code_mentor"
        self.mentor_dir.mkdir(parents=True, exist_ok=True)
        self.tasks_file = self.mentor_dir / "tasks.json"
        self.submissions_file = self.mentor_dir / "submissions.json"
        self._tasks = self._load_tasks()
        self._submissions = self._load_submissions()
        self.client = OpenAI(api_key=settings.OPENAI_API_KEY) if hasattr(settings, 'OPENAI_API_KEY') else None
    
    def _load_tasks(self) -> Dict[str, Any]:
        """Load tasks from file"""
        if self.tasks_file.exists():
            try:
                with open(self.tasks_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_tasks(self):
        """Save tasks to file"""
        try:
            with open(self.tasks_file, 'w', encoding='utf-8') as f:
                json.dump(self._tasks, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving tasks: {e}")
    
    def _load_submissions(self) -> Dict[str, Any]:
        """Load submissions from file"""
        if self.submissions_file.exists():
            try:
                with open(self.submissions_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_submissions(self):
        """Save submissions to file"""
        try:
            with open(self.submissions_file, 'w', encoding='utf-8') as f:
                json.dump(self._submissions, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving submissions: {e}")
    
    def create_task(
        self,
        task_title: str,
        description: str,
        language: str,
        difficulty: str,
        test_cases: Optional[List[Dict[str, Any]]] = None,
        hints: Optional[List[str]] = None
    ) -> Dict[str, Any]:
        """
        Create a programming task
        
        Args:
            task_title: Task title
            description: Task description
            language: Programming language
            difficulty: Difficulty level (beginner, intermediate, advanced)
            test_cases: Optional test cases
            hints: Optional hints
        
        Returns:
            Dictionary with task creation result
        """
        try:
            task_id = f"task_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            task_data = {
                "task_id": task_id,
                "task_title": task_title,
                "description": description,
                "language": language,
                "difficulty": difficulty,
                "test_cases": test_cases or [],
                "hints": hints or [],
                "created_at": datetime.now().isoformat()
            }
            
            self._tasks[task_id] = task_data
            self._save_tasks()
            
            return {
                "success": True,
                "message": f"Task '{task_title}' created successfully",
                "task_id": task_id,
                "task": task_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def submit_solution(
        self,
        task_id: str,
        student_id: str,
        code: str,
        language: str
    ) -> Dict[str, Any]:
        """Submit solution for a task"""
        try:
            task = self._tasks.get(task_id)
            if not task:
                return {
                    "success": False,
                    "error": f"Task '{task_id}' not found"
                }
            
            submission_id = f"sub_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            # Check code
            check_result = self._check_code(code, language, task.get("test_cases", []))
            
            # Get AI feedback
            ai_feedback = None
            if self.client:
                ai_feedback = self._get_ai_feedback(code, task, check_result)
            
            submission_data = {
                "submission_id": submission_id,
                "task_id": task_id,
                "student_id": student_id,
                "code": code,
                "language": language,
                "check_result": check_result,
                "ai_feedback": ai_feedback,
                "submitted_at": datetime.now().isoformat()
            }
            
            self._submissions[submission_id] = submission_data
            self._save_submissions()
            
            return {
                "success": True,
                "message": "Solution submitted successfully",
                "submission_id": submission_id,
                "check_result": check_result,
                "ai_feedback": ai_feedback
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _check_code(
        self,
        code: str,
        language: str,
        test_cases: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Check code against test cases"""
        try:
            passed = 0
            failed = 0
            results = []
            
            if language == "python":
                # Create temporary file
                with tempfile.NamedTemporaryFile(mode='w', suffix='.py', delete=False) as f:
                    f.write(code)
                    temp_file = f.name
                
                try:
                    # Run test cases
                    for i, test_case in enumerate(test_cases):
                        input_data = test_case.get("input", "")
                        expected_output = test_case.get("output", "")
                        
                        # Execute code with input
                        process = subprocess.run(
                            ["python", temp_file],
                            input=input_data,
                            capture_output=True,
                            text=True,
                            timeout=5
                        )
                        
                        actual_output = process.stdout.strip()
                        test_passed = actual_output == expected_output
                        
                        if test_passed:
                            passed += 1
                        else:
                            failed += 1
                        
                        results.append({
                            "test_case": i + 1,
                            "input": input_data,
                            "expected": expected_output,
                            "actual": actual_output,
                            "passed": test_passed
                        })
                    
                    # Clean up
                    Path(temp_file).unlink()
                
                except subprocess.TimeoutExpired:
                    return {
                        "success": False,
                        "error": "Code execution timeout",
                        "passed": passed,
                        "failed": failed,
                        "results": results
                    }
                except Exception as e:
                    return {
                        "success": False,
                        "error": f"Code execution error: {str(e)}",
                        "passed": passed,
                        "failed": failed,
                        "results": results
                    }
            
            return {
                "success": True,
                "passed": passed,
                "failed": failed,
                "total": len(test_cases),
                "results": results
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _get_ai_feedback(
        self,
        code: str,
        task: Dict[str, Any],
        check_result: Dict[str, Any]
    ) -> Optional[str]:
        """Get AI feedback on code"""
        try:
            if not self.client:
                return None
            
            prompt = f"""You are a programming mentor. Review this code submission:

Task: {task.get('task_title')}
Description: {task.get('description')}

Code:
{code}

Test Results: {check_result.get('passed', 0)}/{check_result.get('total', 0)} tests passed

Provide constructive feedback on:
1. Code correctness
2. Code quality and style
3. Suggestions for improvement
4. What the student did well

Keep feedback encouraging and educational."""

            response = self.client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": "You are a helpful programming mentor."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500
            )
            
            return response.choices[0].message.content
        
        except Exception as e:
            return f"Error generating feedback: {str(e)}"
    
    def get_task(self, task_id: str) -> Optional[Dict[str, Any]]:
        """Get task information"""
        return self._tasks.get(task_id)
    
    def list_tasks(
        self,
        language: Optional[str] = None,
        difficulty: Optional[str] = None
    ) -> List[Dict[str, Any]]:
        """List tasks with optional filters"""
        tasks = list(self._tasks.values())
        
        if language:
            tasks = [t for t in tasks if t.get("language") == language]
        
        if difficulty:
            tasks = [t for t in tasks if t.get("difficulty") == difficulty]
        
        return [
            {
                "task_id": task["task_id"],
                "task_title": task.get("task_title", ""),
                "language": task.get("language", ""),
                "difficulty": task.get("difficulty", ""),
                "test_case_count": len(task.get("test_cases", [])),
                "created_at": task.get("created_at", "")
            }
            for task in tasks
        ]

