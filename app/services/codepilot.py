"""
CodePilot Assistant service - AI assistant for code generation, testing and deployment
"""
import json
import subprocess
import tempfile
import os
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from langchain_openai import ChatOpenAI
from langchain.schema import HumanMessage, SystemMessage
from app.core.config import settings


class CodePilotService:
    """Service for AI-powered code generation, testing and deployment"""
    
    def __init__(self):
        self.projects_dir = Path(settings.UPLOAD_DIR) / "codepilot"
        self.projects_dir.mkdir(parents=True, exist_ok=True)
        self.projects_file = self.projects_dir / "projects.json"
        self._projects = self._load_projects()
    
    def _load_projects(self) -> Dict[str, Any]:
        """Load projects from file"""
        if self.projects_file.exists():
            try:
                with open(self.projects_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_projects(self):
        """Save projects to file"""
        try:
            with open(self.projects_file, 'w', encoding='utf-8') as f:
                json.dump(self._projects, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving projects: {e}")
    
    def generate_code(
        self,
        prompt: str,
        language: str = "python",
        context: Optional[str] = None,
        model: str = "gpt-3.5-turbo",
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        Generate code based on prompt
        
        Args:
            prompt: Description of what code to generate
            language: Programming language
            context: Additional context or existing code
            model: OpenAI model to use
            temperature: Model temperature
        
        Returns:
            Dictionary with generated code and metadata
        """
        try:
            if not settings.OPENAI_API_KEY:
                return {
                    "success": False,
                    "error": "OpenAI API key not configured"
                }
            
            # Build system prompt based on language
            system_prompts = {
                "python": "You are an expert Python developer. Generate clean, well-documented, production-ready Python code. Include proper error handling and type hints where appropriate.",
                "javascript": "You are an expert JavaScript developer. Generate clean, well-documented, production-ready JavaScript code. Use modern ES6+ syntax.",
                "typescript": "You are an expert TypeScript developer. Generate clean, well-documented, production-ready TypeScript code with proper types.",
                "java": "You are an expert Java developer. Generate clean, well-documented, production-ready Java code following best practices.",
                "go": "You are an expert Go developer. Generate clean, well-documented, production-ready Go code following Go conventions.",
                "rust": "You are an expert Rust developer. Generate clean, well-documented, production-ready Rust code with proper error handling.",
                "cpp": "You are an expert C++ developer. Generate clean, well-documented, production-ready C++ code following modern C++ standards.",
                "c": "You are an expert C developer. Generate clean, well-documented, production-ready C code.",
            }
            
            system_prompt = system_prompts.get(language.lower(), "You are an expert programmer. Generate clean, well-documented, production-ready code.")
            
            # Add context if provided
            if context:
                system_prompt += f"\n\nContext/Existing code:\n{context}"
            
            # Initialize LLM
            llm = ChatOpenAI(
                model=model,
                temperature=temperature,
                openai_api_key=settings.OPENAI_API_KEY
            )
            
            # Build messages
            messages = [
                SystemMessage(content=system_prompt),
                HumanMessage(content=f"Generate {language} code for: {prompt}")
            ]
            
            # Generate code
            response = llm(messages)
            generated_code = response.content
            
            # Extract code from markdown code blocks if present
            if "```" in generated_code:
                lines = generated_code.split("\n")
                code_lines = []
                in_code_block = False
                for line in lines:
                    if line.strip().startswith("```"):
                        if in_code_block:
                            break
                        in_code_block = True
                        continue
                    if in_code_block:
                        code_lines.append(line)
                if code_lines:
                    generated_code = "\n".join(code_lines)
            
            # Generate project ID
            project_id = f"proj_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            return {
                "success": True,
                "code": generated_code,
                "language": language,
                "prompt": prompt,
                "project_id": project_id,
                "model": model,
                "timestamp": datetime.now().isoformat()
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def test_code(
        self,
        code: str,
        language: str = "python",
        test_cases: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """
        Test generated code
        
        Args:
            code: Code to test
            language: Programming language
            test_cases: Optional test cases
        
        Returns:
            Dictionary with test results
        """
        try:
            test_results = {
                "success": False,
                "language": language,
                "tests_passed": 0,
                "tests_failed": 0,
                "errors": [],
                "output": None
            }
            
            if language.lower() == "python":
                return self._test_python_code(code, test_cases)
            elif language.lower() == "javascript":
                return self._test_javascript_code(code, test_cases)
            elif language.lower() == "java":
                return self._test_java_code(code, test_cases)
            elif language.lower() == "go":
                return self._test_go_code(code, test_cases)
            else:
                return {
                    "success": False,
                    "error": f"Testing not yet implemented for {language}",
                    "language": language
                }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "language": language
            }
    
    def _test_python_code(self, code: str, test_cases: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Test Python code"""
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                # Write code to file
                code_file = Path(tmpdir) / "code.py"
                code_file.write_text(code, encoding='utf-8')
                
                # Run code
                result = subprocess.run(
                    ["python", str(code_file)],
                    capture_output=True,
                    text=True,
                    timeout=10,
                    cwd=tmpdir
                )
                
                return {
                    "success": result.returncode == 0,
                    "language": "python",
                    "output": result.stdout,
                    "errors": [result.stderr] if result.stderr else [],
                    "return_code": result.returncode,
                    "tests_passed": 1 if result.returncode == 0 else 0,
                    "tests_failed": 1 if result.returncode != 0 else 0
                }
        
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Code execution timeout",
                "language": "python"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "language": "python"
            }
    
    def _test_javascript_code(self, code: str, test_cases: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Test JavaScript code"""
        try:
            with tempfile.TemporaryDirectory() as tmpdir:
                # Write code to file
                code_file = Path(tmpdir) / "code.js"
                code_file.write_text(code, encoding='utf-8')
                
                # Run code with Node.js
                result = subprocess.run(
                    ["node", str(code_file)],
                    capture_output=True,
                    text=True,
                    timeout=10,
                    cwd=tmpdir
                )
                
                return {
                    "success": result.returncode == 0,
                    "language": "javascript",
                    "output": result.stdout,
                    "errors": [result.stderr] if result.stderr else [],
                    "return_code": result.returncode,
                    "tests_passed": 1 if result.returncode == 0 else 0,
                    "tests_failed": 1 if result.returncode != 0 else 0
                }
        
        except subprocess.TimeoutExpired:
            return {
                "success": False,
                "error": "Code execution timeout",
                "language": "javascript"
            }
        except FileNotFoundError:
            return {
                "success": False,
                "error": "Node.js not installed",
                "language": "javascript"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e),
                "language": "javascript"
            }
    
    def _test_java_code(self, code: str, test_cases: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Test Java code"""
        return {
            "success": False,
            "error": "Java testing requires compilation - not yet fully implemented",
            "language": "java"
        }
    
    def _test_go_code(self, code: str, test_cases: Optional[List[Dict[str, Any]]]) -> Dict[str, Any]:
        """Test Go code"""
        return {
            "success": False,
            "error": "Go testing requires compilation - not yet fully implemented",
            "language": "go"
        }
    
    def deploy_code(
        self,
        code: str,
        language: str,
        project_name: str,
        deployment_type: str = "local"
    ) -> Dict[str, Any]:
        """
        Deploy generated code
        
        Args:
            code: Code to deploy
            language: Programming language
            project_name: Project name
            deployment_type: Type of deployment (local, docker, cloud)
        
        Returns:
            Dictionary with deployment result
        """
        try:
            project_id = f"proj_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            project_dir = self.projects_dir / project_id
            project_dir.mkdir(parents=True, exist_ok=True)
            
            # Save code to file
            file_extensions = {
                "python": ".py",
                "javascript": ".js",
                "typescript": ".ts",
                "java": ".java",
                "go": ".go",
                "rust": ".rs",
                "cpp": ".cpp",
                "c": ".c"
            }
            
            ext = file_extensions.get(language.lower(), ".txt")
            code_file = project_dir / f"main{ext}"
            code_file.write_text(code, encoding='utf-8')
            
            # Create deployment configuration
            deployment_config = {
                "project_id": project_id,
                "project_name": project_name,
                "language": language,
                "deployment_type": deployment_type,
                "created_at": datetime.now().isoformat(),
                "status": "created"
            }
            
            # Save project
            self._projects[project_id] = {
                **deployment_config,
                "code_file": str(code_file),
                "code": code
            }
            self._save_projects()
            
            # Perform deployment based on type
            if deployment_type == "local":
                deployment_config["status"] = "deployed"
                deployment_config["deployment_path"] = str(project_dir)
            elif deployment_type == "docker":
                # Create Dockerfile
                dockerfile = self._generate_dockerfile(language)
                dockerfile_path = project_dir / "Dockerfile"
                dockerfile_path.write_text(dockerfile, encoding='utf-8')
                deployment_config["status"] = "docker_ready"
                deployment_config["dockerfile"] = str(dockerfile_path)
            else:
                deployment_config["status"] = "pending"
            
            return {
                "success": True,
                "project_id": project_id,
                "deployment": deployment_config
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_dockerfile(self, language: str) -> str:
        """Generate Dockerfile for language"""
        dockerfiles = {
            "python": """FROM python:3.11-slim
WORKDIR /app
COPY main.py .
CMD ["python", "main.py"]
""",
            "javascript": """FROM node:18-alpine
WORKDIR /app
COPY main.js .
CMD ["node", "main.js"]
""",
            "go": """FROM golang:1.21-alpine
WORKDIR /app
COPY main.go .
RUN go build -o app main.go
CMD ["./app"]
"""
        }
        return dockerfiles.get(language.lower(), f"# Dockerfile for {language}\n# Customize as needed\n")
    
    def get_project(self, project_id: str) -> Optional[Dict[str, Any]]:
        """Get project information"""
        return self._projects.get(project_id)
    
    def list_projects(self) -> List[Dict[str, Any]]:
        """List all projects"""
        return [
            {
                "project_id": project_id,
                "project_name": project.get("project_name", ""),
                "language": project.get("language", ""),
                "deployment_type": project.get("deployment_type", ""),
                "status": project.get("status", ""),
                "created_at": project.get("created_at", "")
            }
            for project_id, project in self._projects.items()
        ]

