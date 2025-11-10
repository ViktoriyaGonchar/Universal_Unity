"""
SecurityScanner service - Automatic dependency vulnerability scanning
"""
import json
import subprocess
import re
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class SecurityScannerService:
    """Service for scanning project dependencies for vulnerabilities"""
    
    def __init__(self):
        self.reports_dir = Path(settings.UPLOAD_DIR) / "security_scanner"
        self.reports_dir.mkdir(parents=True, exist_ok=True)
        self.reports_file = self.reports_dir / "reports.json"
        self._reports = self._load_reports()
    
    def _load_reports(self) -> Dict[str, Any]:
        """Load scan reports from file"""
        if self.reports_file.exists():
            try:
                with open(self.reports_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_reports(self):
        """Save scan reports to file"""
        try:
            with open(self.reports_file, 'w', encoding='utf-8') as f:
                json.dump(self._reports, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving reports: {e}")
    
    def scan_dependencies(
        self,
        project_path: str,
        scan_type: str = "dependencies"
    ) -> Dict[str, Any]:
        """
        Scan project dependencies for vulnerabilities
        
        Args:
            project_path: Path to project directory
            scan_type: Type of scan (dependencies, code, full)
        
        Returns:
            Dictionary with scan results
        """
        try:
            scan_id = f"scan_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            vulnerabilities = []
            
            if scan_type == "dependencies" or scan_type == "full":
                # Scan using safety (for Python)
                deps_vulns = self._scan_with_safety(project_path)
                vulnerabilities.extend(deps_vulns)
            
            if scan_type == "code" or scan_type == "full":
                # Scan code with bandit
                code_vulns = self._scan_with_bandit(project_path)
                vulnerabilities.extend(code_vulns)
            
            # Calculate security score
            score = self._calculate_security_score(vulnerabilities)
            
            report = {
                "scan_id": scan_id,
                "project_path": project_path,
                "scan_type": scan_type,
                "vulnerabilities": vulnerabilities,
                "vulnerability_count": len(vulnerabilities),
                "security_score": score,
                "scan_date": datetime.now().isoformat(),
                "status": "completed"
            }
            
            self._reports[scan_id] = report
            self._save_reports()
            
            return {
                "success": True,
                "scan_id": scan_id,
                "vulnerabilities": vulnerabilities,
                "vulnerability_count": len(vulnerabilities),
                "security_score": score,
                "scan_type": scan_type
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _scan_with_safety(self, project_path: str) -> List[Dict[str, Any]]:
        """Scan dependencies using safety"""
        vulnerabilities = []
        
        try:
            # Check if requirements.txt exists
            req_file = Path(project_path) / "requirements.txt"
            if not req_file.exists():
                return vulnerabilities
            
            # Run safety check
            result = subprocess.run(
                ["safety", "check", "--json", "--file", str(req_file)],
                capture_output=True,
                text=True,
                timeout=60
            )
            
            if result.returncode == 0 and result.stdout:
                try:
                    safety_data = json.loads(result.stdout)
                    for vuln in safety_data:
                        vulnerabilities.append({
                            "type": "dependency",
                            "package": vuln.get("package", ""),
                            "installed_version": vuln.get("installed_version", ""),
                            "vulnerable_spec": vuln.get("vulnerable_spec", ""),
                            "advisory": vuln.get("advisory", ""),
                            "severity": self._determine_severity(vuln.get("advisory", "")),
                            "scanner": "safety"
                        })
                except json.JSONDecodeError:
                    # Parse text output if JSON fails
                    pass
        
        except FileNotFoundError:
            # Safety not installed
            vulnerabilities.append({
                "type": "info",
                "message": "Safety scanner not installed. Install with: pip install safety",
                "severity": "info"
            })
        except subprocess.TimeoutExpired:
            vulnerabilities.append({
                "type": "error",
                "message": "Safety scan timeout",
                "severity": "warning"
            })
        except Exception as e:
            vulnerabilities.append({
                "type": "error",
                "message": f"Safety scan error: {str(e)}",
                "severity": "warning"
            })
        
        return vulnerabilities
    
    def _scan_with_bandit(self, project_path: str) -> List[Dict[str, Any]]:
        """Scan code using bandit"""
        vulnerabilities = []
        
        try:
            # Run bandit scan
            result = subprocess.run(
                ["bandit", "-r", project_path, "-f", "json"],
                capture_output=True,
                text=True,
                timeout=120
            )
            
            if result.stdout:
                try:
                    bandit_data = json.loads(result.stdout)
                    for result_item in bandit_data.get("results", []):
                        vulnerabilities.append({
                            "type": "code",
                            "test_id": result_item.get("test_id", ""),
                            "test_name": result_item.get("test_name", ""),
                            "severity": result_item.get("issue_severity", "medium").lower(),
                            "confidence": result_item.get("issue_confidence", "medium").lower(),
                            "file": result_item.get("filename", ""),
                            "line": result_item.get("line_number", 0),
                            "description": result_item.get("issue_text", ""),
                            "scanner": "bandit"
                        })
                except json.JSONDecodeError:
                    pass
        
        except FileNotFoundError:
            vulnerabilities.append({
                "type": "info",
                "message": "Bandit scanner not installed. Install with: pip install bandit",
                "severity": "info"
            })
        except subprocess.TimeoutExpired:
            vulnerabilities.append({
                "type": "error",
                "message": "Bandit scan timeout",
                "severity": "warning"
            })
        except Exception as e:
            vulnerabilities.append({
                "type": "error",
                "message": f"Bandit scan error: {str(e)}",
                "severity": "warning"
            })
        
        return vulnerabilities
    
    def _determine_severity(self, advisory: str) -> str:
        """Determine vulnerability severity from advisory"""
        advisory_lower = advisory.lower()
        if any(word in advisory_lower for word in ["critical", "remote code execution", "rce"]):
            return "critical"
        elif any(word in advisory_lower for word in ["high", "sql injection", "xss"]):
            return "high"
        elif any(word in advisory_lower for word in ["medium", "moderate"]):
            return "medium"
        elif any(word in advisory_lower for word in ["low", "information"]):
            return "low"
        return "medium"
    
    def _calculate_security_score(self, vulnerabilities: List[Dict[str, Any]]) -> int:
        """Calculate security score (0-100)"""
        if not vulnerabilities:
            return 100
        
        severity_scores = {
            "critical": 20,
            "high": 10,
            "medium": 5,
            "low": 2,
            "info": 0,
            "warning": 1
        }
        
        total_deduction = 0
        for vuln in vulnerabilities:
            severity = vuln.get("severity", "medium").lower()
            deduction = severity_scores.get(severity, 5)
            total_deduction += deduction
        
        score = max(0, 100 - total_deduction)
        return score
    
    def get_report(self, scan_id: str) -> Optional[Dict[str, Any]]:
        """Get scan report"""
        return self._reports.get(scan_id)
    
    def list_reports(self) -> List[Dict[str, Any]]:
        """List all scan reports"""
        return [
            {
                "scan_id": scan_id,
                "project_path": report.get("project_path", ""),
                "scan_type": report.get("scan_type", ""),
                "vulnerability_count": report.get("vulnerability_count", 0),
                "security_score": report.get("security_score", 100),
                "scan_date": report.get("scan_date", "")
            }
            for scan_id, report in self._reports.items()
        ]

