"""
K8s Manager service - Visual manager for Kubernetes clusters
"""
import json
import yaml
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class K8sManagerService:
    """Service for managing Kubernetes clusters"""
    
    def __init__(self):
        self.clusters_dir = Path(settings.UPLOAD_DIR) / "k8s_manager"
        self.clusters_dir.mkdir(parents=True, exist_ok=True)
        self.clusters_file = self.clusters_dir / "clusters.json"
        self._clusters = self._load_clusters()
    
    def _load_clusters(self) -> Dict[str, Any]:
        """Load cluster definitions from file"""
        if self.clusters_file.exists():
            try:
                with open(self.clusters_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_clusters(self):
        """Save cluster definitions to file"""
        try:
            with open(self.clusters_file, 'w', encoding='utf-8') as f:
                json.dump(self._clusters, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving clusters: {e}")
    
    def create_cluster(
        self,
        cluster_name: str,
        config: Dict[str, Any],
        namespace: str = "default"
    ) -> Dict[str, Any]:
        """
        Create a Kubernetes cluster configuration
        
        Args:
            cluster_name: Cluster name
            config: Cluster configuration
            namespace: Default namespace
        
        Returns:
            Dictionary with cluster creation result
        """
        try:
            cluster_id = f"cluster_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            cluster_config = {
                "cluster_id": cluster_id,
                "cluster_name": cluster_name,
                "namespace": namespace,
                "config": config,
                "status": "pending",
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._clusters[cluster_id] = cluster_config
            self._save_clusters()
            
            return {
                "success": True,
                "message": f"Cluster '{cluster_name}' created successfully",
                "cluster_id": cluster_id,
                "cluster": cluster_config
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_deployment(
        self,
        cluster_id: str,
        deployment_name: str,
        image: str,
        replicas: int = 1,
        ports: Optional[List[Dict[str, Any]]] = None
    ) -> Dict[str, Any]:
        """Create a Kubernetes deployment"""
        try:
            cluster = self._clusters.get(cluster_id)
            if not cluster:
                return {
                    "success": False,
                    "error": f"Cluster '{cluster_id}' not found"
                }
            
            deployment_config = {
                "apiVersion": "apps/v1",
                "kind": "Deployment",
                "metadata": {
                    "name": deployment_name,
                    "namespace": cluster.get("namespace", "default")
                },
                "spec": {
                    "replicas": replicas,
                    "selector": {
                        "matchLabels": {
                            "app": deployment_name
                        }
                    },
                    "template": {
                        "metadata": {
                            "labels": {
                                "app": deployment_name
                            }
                        },
                        "spec": {
                            "containers": [
                                {
                                    "name": deployment_name,
                                    "image": image,
                                    "ports": ports or [{"containerPort": 80}]
                                }
                            ]
                        }
                    }
                }
            }
            
            # Save deployment YAML
            deployment_file = self.clusters_dir / cluster_id / f"{deployment_name}-deployment.yaml"
            deployment_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(deployment_file, 'w', encoding='utf-8') as f:
                yaml.dump(deployment_config, f, default_flow_style=False)
            
            return {
                "success": True,
                "message": f"Deployment '{deployment_name}' created successfully",
                "deployment": deployment_config,
                "yaml_file": str(deployment_file)
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_service(
        self,
        cluster_id: str,
        service_name: str,
        selector: Dict[str, str],
        ports: List[Dict[str, Any]],
        service_type: str = "ClusterIP"
    ) -> Dict[str, Any]:
        """Create a Kubernetes service"""
        try:
            cluster = self._clusters.get(cluster_id)
            if not cluster:
                return {
                    "success": False,
                    "error": f"Cluster '{cluster_id}' not found"
                }
            
            service_config = {
                "apiVersion": "v1",
                "kind": "Service",
                "metadata": {
                    "name": service_name,
                    "namespace": cluster.get("namespace", "default")
                },
                "spec": {
                    "type": service_type,
                    "selector": selector,
                    "ports": ports
                }
            }
            
            # Save service YAML
            service_file = self.clusters_dir / cluster_id / f"{service_name}-service.yaml"
            service_file.parent.mkdir(parents=True, exist_ok=True)
            
            with open(service_file, 'w', encoding='utf-8') as f:
                yaml.dump(service_config, f, default_flow_style=False)
            
            return {
                "success": True,
                "message": f"Service '{service_name}' created successfully",
                "service": service_config,
                "yaml_file": str(service_file)
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_cluster(self, cluster_id: str) -> Optional[Dict[str, Any]]:
        """Get cluster configuration"""
        return self._clusters.get(cluster_id)
    
    def list_clusters(self) -> List[Dict[str, Any]]:
        """List all clusters"""
        return [
            {
                "cluster_id": cluster_id,
                "cluster_name": cluster.get("cluster_name", ""),
                "namespace": cluster.get("namespace", "default"),
                "status": cluster.get("status", "unknown"),
                "created_at": cluster.get("created_at", "")
            }
            for cluster_id, cluster in self._clusters.items()
        ]
    
    def delete_cluster(self, cluster_id: str) -> bool:
        """Delete a cluster"""
        if cluster_id in self._clusters:
            # Delete cluster directory
            cluster_dir = self.clusters_dir / cluster_id
            if cluster_dir.exists():
                import shutil
                shutil.rmtree(cluster_dir)
            
            del self._clusters[cluster_id]
            self._save_clusters()
            return True
        return False

