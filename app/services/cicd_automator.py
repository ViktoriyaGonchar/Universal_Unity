"""
CI/CD Automator service - Continuous integration and delivery system
"""
import json
import yaml
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class CICDAutomatorService:
    """Service for CI/CD automation"""
    
    def __init__(self):
        self.pipelines_dir = Path(settings.UPLOAD_DIR) / "cicd_automator"
        self.pipelines_dir.mkdir(parents=True, exist_ok=True)
        self.pipelines_file = self.pipelines_dir / "pipelines.json"
        self._pipelines = self._load_pipelines()
        self._templates = self._load_templates()
    
    def _load_pipelines(self) -> Dict[str, Any]:
        """Load pipeline definitions from file"""
        if self.pipelines_file.exists():
            try:
                with open(self.pipelines_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_pipelines(self):
        """Save pipeline definitions to file"""
        try:
            with open(self.pipelines_file, 'w', encoding='utf-8') as f:
                json.dump(self._pipelines, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving pipelines: {e}")
    
    def _load_templates(self) -> Dict[str, Dict[str, Any]]:
        """Load CI/CD pipeline templates"""
        return {
            "github_actions": {
                "name": "CI/CD Pipeline",
                "on": {
                    "push": {"branches": ["main"]},
                    "pull_request": {"branches": ["main"]}
                },
                "jobs": {
                    "build": {
                        "runs-on": "ubuntu-latest",
                        "steps": [
                            {"uses": "actions/checkout@v3"},
                            {"name": "Set up Python", "uses": "actions/setup-python@v4", "with": {"python-version": "3.9"}},
                            {"name": "Install dependencies", "run": "pip install -r requirements.txt"},
                            {"name": "Run tests", "run": "pytest"}
                        ]
                    }
                }
            },
            "gitlab_ci": {
                "stages": ["build", "test", "deploy"],
                "build": {
                    "stage": "build",
                    "script": ["echo 'Building...'", "pip install -r requirements.txt"]
                },
                "test": {
                    "stage": "test",
                    "script": ["pytest"]
                }
            },
            "jenkins": {
                "pipeline": {
                    "agent": "any",
                    "stages": [
                        {"stage": "Build", "steps": ["sh 'pip install -r requirements.txt'"]},
                        {"stage": "Test", "steps": ["sh 'pytest'"]}
                    ]
                }
            }
        }
    
    def create_pipeline(
        self,
        pipeline_name: str,
        framework: str,
        config: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a CI/CD pipeline
        
        Args:
            pipeline_name: Pipeline name
            framework: CI/CD framework (github_actions, gitlab_ci, jenkins)
            config: Optional custom configuration
        
        Returns:
            Dictionary with pipeline creation result
        """
        try:
            pipeline_id = f"pipeline_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            # Get template
            template = self._templates.get(framework)
            if not template:
                return {
                    "success": False,
                    "error": f"Framework '{framework}' not supported"
                }
            
            # Merge template with custom config
            pipeline_config = template.copy()
            if config:
                pipeline_config.update(config)
            
            # Generate pipeline file
            pipeline_file = self._generate_pipeline_file(
                pipeline_id,
                framework,
                pipeline_config
            )
            
            pipeline_data = {
                "pipeline_id": pipeline_id,
                "pipeline_name": pipeline_name,
                "framework": framework,
                "config": pipeline_config,
                "file": str(pipeline_file),
                "status": "active",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._pipelines[pipeline_id] = pipeline_data
            self._save_pipelines()
            
            return {
                "success": True,
                "message": f"Pipeline '{pipeline_name}' created successfully",
                "pipeline_id": pipeline_id,
                "framework": framework,
                "file": str(pipeline_file)
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_pipeline_file(
        self,
        pipeline_id: str,
        framework: str,
        config: Dict[str, Any]
    ) -> Path:
        """Generate pipeline configuration file"""
        pipeline_dir = self.pipelines_dir / pipeline_id
        pipeline_dir.mkdir(parents=True, exist_ok=True)
        
        if framework == "github_actions":
            file_path = pipeline_dir / ".github" / "workflows" / "ci-cd.yml"
            file_path.parent.mkdir(parents=True, exist_ok=True)
            with open(file_path, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, default_flow_style=False)
        elif framework == "gitlab_ci":
            file_path = pipeline_dir / ".gitlab-ci.yml"
            with open(file_path, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, default_flow_style=False)
        elif framework == "jenkins":
            file_path = pipeline_dir / "Jenkinsfile"
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(f"// Jenkins Pipeline\n")
                f.write(json.dumps(config, indent=2))
        else:
            file_path = pipeline_dir / "pipeline.yml"
            with open(file_path, 'w', encoding='utf-8') as f:
                yaml.dump(config, f, default_flow_style=False)
        
        return file_path
    
    def get_pipeline(self, pipeline_id: str) -> Optional[Dict[str, Any]]:
        """Get pipeline configuration"""
        return self._pipelines.get(pipeline_id)
    
    def list_pipelines(self) -> List[Dict[str, Any]]:
        """List all pipelines"""
        return [
            {
                "pipeline_id": pipeline_id,
                "pipeline_name": pipeline.get("pipeline_name", ""),
                "framework": pipeline.get("framework", ""),
                "status": pipeline.get("status", "unknown"),
                "created_at": pipeline.get("created_at", "")
            }
            for pipeline_id, pipeline in self._pipelines.items()
        ]
    
    def delete_pipeline(self, pipeline_id: str) -> bool:
        """Delete a pipeline"""
        if pipeline_id in self._pipelines:
            # Delete pipeline directory
            pipeline_dir = self.pipelines_dir / pipeline_id
            if pipeline_dir.exists():
                import shutil
                shutil.rmtree(pipeline_dir)
            
            del self._pipelines[pipeline_id]
            self._save_pipelines()
            return True
        return False
    
    def get_available_frameworks(self) -> List[str]:
        """Get available CI/CD frameworks"""
        return list(self._templates.keys())

