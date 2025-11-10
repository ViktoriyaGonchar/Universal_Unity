"""
DataDashboard Maker service - Framework for creating interactive dashboards
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class DashboardMakerService:
    """Service for creating interactive dashboards"""
    
    def __init__(self):
        self.dashboards_dir = Path(settings.UPLOAD_DIR) / "dashboard_maker"
        self.dashboards_dir.mkdir(parents=True, exist_ok=True)
        self.dashboards_file = self.dashboards_dir / "dashboards.json"
        self._dashboards = self._load_dashboards()
        self._widget_types = self._get_widget_types()
    
    def _load_dashboards(self) -> Dict[str, Any]:
        """Load dashboard definitions from file"""
        if self.dashboards_file.exists():
            try:
                with open(self.dashboards_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_dashboards(self):
        """Save dashboard definitions to file"""
        try:
            with open(self.dashboards_file, 'w', encoding='utf-8') as f:
                json.dump(self._dashboards, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving dashboards: {e}")
    
    def _get_widget_types(self) -> List[str]:
        """Get available widget types"""
        return [
            "line_chart",
            "bar_chart",
            "pie_chart",
            "area_chart",
            "scatter_chart",
            "table",
            "metric",
            "gauge",
            "heatmap",
            "map",
            "text",
            "image"
        ]
    
    def create_dashboard(
        self,
        name: str,
        widgets: List[Dict[str, Any]],
        data_source: Optional[str] = None,
        layout: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a new dashboard
        
        Args:
            name: Dashboard name
            widgets: List of widget configurations
            data_source: Optional data source URL
            layout: Optional layout configuration
        
        Returns:
            Dictionary with dashboard creation result
        """
        try:
            dashboard_id = f"dashboard_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            dashboard_config = {
                "dashboard_id": dashboard_id,
                "name": name,
                "widgets": widgets,
                "data_source": data_source,
                "layout": layout or self._default_layout(),
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat()
            }
            
            self._dashboards[dashboard_id] = dashboard_config
            self._save_dashboards()
            
            return {
                "success": True,
                "message": f"Dashboard '{name}' created successfully",
                "dashboard_id": dashboard_id,
                "url": f"/dashboard/{dashboard_id}",
                "dashboard": dashboard_config
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _default_layout(self) -> Dict[str, Any]:
        """Get default dashboard layout"""
        return {
            "type": "grid",
            "columns": 12,
            "rowHeight": 100,
            "margin": [10, 10]
        }
    
    def get_dashboard(self, dashboard_id: str) -> Optional[Dict[str, Any]]:
        """Get dashboard configuration"""
        return self._dashboards.get(dashboard_id)
    
    def list_dashboards(self) -> List[Dict[str, Any]]:
        """List all dashboards"""
        return [
            {
                "dashboard_id": dashboard_id,
                "name": dashboard.get("name", ""),
                "widget_count": len(dashboard.get("widgets", [])),
                "created_at": dashboard.get("created_at", "")
            }
            for dashboard_id, dashboard in self._dashboards.items()
        ]
    
    def delete_dashboard(self, dashboard_id: str) -> bool:
        """Delete a dashboard"""
        if dashboard_id in self._dashboards:
            del self._dashboards[dashboard_id]
            self._save_dashboards()
            return True
        return False
    
    def update_dashboard(
        self,
        dashboard_id: str,
        updates: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Update dashboard configuration"""
        if dashboard_id not in self._dashboards:
            return {
                "success": False,
                "error": f"Dashboard '{dashboard_id}' not found"
            }
        
        try:
            self._dashboards[dashboard_id].update(updates)
            self._dashboards[dashboard_id]["updated_at"] = datetime.now().isoformat()
            self._save_dashboards()
            
            return {
                "success": True,
                "message": f"Dashboard '{dashboard_id}' updated successfully",
                "dashboard": self._dashboards[dashboard_id]
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_widget_types(self) -> List[str]:
        """Get available widget types"""
        return self._widget_types
    
    def generate_dashboard_code(self, dashboard_id: str) -> Optional[str]:
        """Generate React code for dashboard"""
        dashboard = self._dashboards.get(dashboard_id)
        if not dashboard:
            return None
        
        # Generate React component code
        widgets_code = []
        for widget in dashboard.get("widgets", []):
            widget_code = self._generate_widget_code(widget)
            widgets_code.append(widget_code)
        
        dashboard_code = f"""import React from 'react';
import {{ LineChart, BarChart, PieChart, AreaChart }} from 'recharts';

const Dashboard = () => {{
  return (
    <div className="dashboard">
      {chr(10).join(widgets_code)}
    </div>
  );
}};

export default Dashboard;"""
        
        return dashboard_code
    
    def _generate_widget_code(self, widget: Dict[str, Any]) -> str:
        """Generate code for a single widget"""
        widget_type = widget.get("type", "metric")
        widget_id = widget.get("id", "widget")
        
        if widget_type == "line_chart":
            return f"""      <div className="widget widget-{widget_id}">
        <LineChart data={{{widget.get('data', [])}}}>
          {/* Chart configuration */}
        </LineChart>
      </div>"""
        elif widget_type == "metric":
            return f"""      <div className="widget widget-{widget_id}">
        <div className="metric-value">{widget.get('value', 0)}</div>
        <div className="metric-label">{widget.get('label', '')}</div>
      </div>"""
        else:
            return f"""      <div className="widget widget-{widget_id}">
        {/* {widget_type} widget */}
      </div>"""

