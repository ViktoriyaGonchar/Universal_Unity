"""
Security Auditor service - Automatic code vulnerability scanning
"""
import json
import re
import ast
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class SecurityAuditorService:
    """Service for security auditing"""
    
    def __init__(self):
        self.audits_dir = Path(settings.UPLOAD_DIR) / "security_auditor"
        self.audits_dir.mkdir(parents=True, exist_ok=True)
        self.audits_file = self.audits_dir / "audits.json"
        self._audits = self._load_audits()
        self._vulnerability_patterns = self._load_vulnerability_patterns()
    
    def _load_audits(self) -> Dict[str, Any]:
        """Load audit reports from file"""
        if self.audits_file.exists():
            try:
                with open(self.audits_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_audits(self):
        """Save audit reports to file"""
        try:
            with open(self.audits_file, 'w', encoding='utf-8') as f:
                json.dump(self._audits, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving audits: {e}")
    
    def _load_vulnerability_patterns(self) -> List[Dict[str, Any]]:
        """Load vulnerability detection patterns"""
        return [
            {
                "id": "sql_injection",
                "name": "SQL Injection",
                "severity": "high",
                "pattern": r"(?i)(execute|exec|query|sql).*(\+|\%|\$|'|\")",
                "description": "Potential SQL injection vulnerability"
            },
            {
                "id": "xss",
                "name": "Cross-Site Scripting (XSS)",
                "severity": "high",
                "pattern": r"(?i)(innerHTML|outerHTML|document\.write).*(\+|\%|\$)",
                "description": "Potential XSS vulnerability"
            },
            {
                "id": "hardcoded_secret",
                "name": "Hardcoded Secret",
                "severity": "critical",
                "pattern": r"(?i)(password|secret|api_key|token)\s*=\s*['\"][^'\"]+['\"]",
                "description": "Hardcoded secret found in code"
            },
            {
                "id": "weak_crypto",
                "name": "Weak Cryptography",
                "severity": "medium",
                "pattern": r"(?i)(md5|sha1|des|rc4)",
                "description": "Weak cryptographic algorithm used"
            },
            {
                "id": "command_injection",
                "name": "Command Injection",
                "severity": "high",
                "pattern": r"(?i)(os\.system|subprocess|exec|eval|shell_exec)",
                "description": "Potential command injection vulnerability"
            },
            {
                "id": "path_traversal",
                "name": "Path Traversal",
                "severity": "high",
                "pattern": r"(?i)(\.\.\/|\.\.\\|\.\.\/\.\.)",
                "description": "Potential path traversal vulnerability"
            },
            {
                "id": "insecure_random",
                "name": "Insecure Random",
                "severity": "medium",
                "pattern": r"(?i)(random\.randint|random\.choice|random\.random)",
                "description": "Insecure random number generation"
            }
        ]
    
    def scan_code(
        self,
        code: str,
        language: str = "python",
        file_path: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Scan code for security vulnerabilities
        
        Args:
            code: Source code to scan
            language: Programming language
            file_path: Optional file path
        
        Returns:
            Dictionary with scan results
        """
        try:
            audit_id = f"audit_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            vulnerabilities = []
            
            # Scan for patterns
            for pattern_info in self._vulnerability_patterns:
                matches = re.finditer(pattern_info["pattern"], code)
                for match in matches:
                    line_number = code[:match.start()].count('\n') + 1
                    vulnerabilities.append({
                        "id": pattern_info["id"],
                        "name": pattern_info["name"],
                        "severity": pattern_info["severity"],
                        "description": pattern_info["description"],
                        "line": line_number,
                        "column": match.start() - code.rfind('\n', 0, match.start()) - 1,
                        "code_snippet": code[max(0, match.start()-20):match.end()+20],
                        "file": file_path or "unknown"
                    })
            
            # Language-specific checks
            if language == "python":
                python_vulns = self._scan_python(code, file_path)
                vulnerabilities.extend(python_vulns)
            
            # Calculate security score
            score = self._calculate_security_score(vulnerabilities)
            
            audit_report = {
                "audit_id": audit_id,
                "file_path": file_path,
                "language": language,
                "vulnerabilities": vulnerabilities,
                "vulnerability_count": len(vulnerabilities),
                "security_score": score,
                "scan_date": datetime.now().isoformat(),
                "status": "completed"
            }
            
            self._audits[audit_id] = audit_report
            self._save_audits()
            
            return {
                "success": True,
                "audit_id": audit_id,
                "vulnerabilities": vulnerabilities,
                "vulnerability_count": len(vulnerabilities),
                "security_score": score
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _scan_python(self, code: str, file_path: Optional[str]) -> List[Dict[str, Any]]:
        """Scan Python code for specific vulnerabilities"""
        vulnerabilities = []
        
        try:
            tree = ast.parse(code)
            
            for node in ast.walk(tree):
                # Check for eval usage
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "eval":
                    vulnerabilities.append({
                        "id": "python_eval",
                        "name": "Use of eval()",
                        "severity": "high",
                        "description": "Use of eval() can lead to code injection",
                        "line": node.lineno,
                        "file": file_path or "unknown"
                    })
                
                # Check for pickle usage
                if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute):
                    if isinstance(node.func.value, ast.Name) and node.func.value.id == "pickle":
                        if node.func.attr in ["loads", "load"]:
                            vulnerabilities.append({
                                "id": "python_pickle",
                                "name": "Unsafe Pickle Usage",
                                "severity": "high",
                                "description": "Pickle can execute arbitrary code",
                                "line": node.lineno,
                                "file": file_path or "unknown"
                            })
        
        except SyntaxError:
            # Code has syntax errors, skip AST analysis
            pass
        except Exception:
            pass
        
        return vulnerabilities
    
    def _calculate_security_score(self, vulnerabilities: List[Dict[str, Any]]) -> int:
        """Calculate security score (0-100)"""
        if not vulnerabilities:
            return 100
        
        severity_scores = {
            "critical": 30,
            "high": 15,
            "medium": 8,
            "low": 3
        }
        
        total_deduction = 0
        for vuln in vulnerabilities:
            severity = vuln.get("severity", "medium").lower()
            deduction = severity_scores.get(severity, 5)
            total_deduction += deduction
        
        score = max(0, 100 - total_deduction)
        return score
    
    def get_audit(self, audit_id: str) -> Optional[Dict[str, Any]]:
        """Get audit report"""
        return self._audits.get(audit_id)
    
    def list_audits(self) -> List[Dict[str, Any]]:
        """List all audit reports"""
        return [
            {
                "audit_id": audit_id,
                "file_path": audit.get("file_path", ""),
                "language": audit.get("language", ""),
                "vulnerability_count": audit.get("vulnerability_count", 0),
                "security_score": audit.get("security_score", 100),
                "scan_date": audit.get("scan_date", "")
            }
            for audit_id, audit in self._audits.items()
        ]

