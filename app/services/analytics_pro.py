"""
Analytics Pro service - Web analytics platform with dashboards, heatmaps and A/B testing
"""
import json
from datetime import datetime, timedelta
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class AnalyticsProService:
    """Service for web analytics"""
    
    def __init__(self):
        self.analytics_dir = Path(settings.UPLOAD_DIR) / "analytics_pro"
        self.analytics_dir.mkdir(parents=True, exist_ok=True)
        self.sites_file = self.analytics_dir / "sites.json"
        self.events_file = self.analytics_dir / "events.json"
        self.ab_tests_file = self.analytics_dir / "ab_tests.json"
        self._sites = self._load_sites()
        self._events = self._load_events()
        self._ab_tests = self._load_ab_tests()
    
    def _load_sites(self) -> Dict[str, Any]:
        """Load sites from file"""
        if self.sites_file.exists():
            try:
                with open(self.sites_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_sites(self):
        """Save sites to file"""
        try:
            with open(self.sites_file, 'w', encoding='utf-8') as f:
                json.dump(self._sites, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving sites: {e}")
    
    def _load_events(self) -> Dict[str, Any]:
        """Load events from file"""
        if self.events_file.exists():
            try:
                with open(self.events_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_events(self):
        """Save events to file"""
        try:
            with open(self.events_file, 'w', encoding='utf-8') as f:
                json.dump(self._events, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving events: {e}")
    
    def _load_ab_tests(self) -> Dict[str, Any]:
        """Load A/B tests from file"""
        if self.ab_tests_file.exists():
            try:
                with open(self.ab_tests_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_ab_tests(self):
        """Save A/B tests to file"""
        try:
            with open(self.ab_tests_file, 'w', encoding='utf-8') as f:
                json.dump(self._ab_tests, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving A/B tests: {e}")
    
    def register_site(
        self,
        site_name: str,
        site_url: str,
        description: Optional[str] = None
    ) -> Dict[str, Any]:
        """Register a website for analytics"""
        try:
            site_id = f"site_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            site_data = {
                "site_id": site_id,
                "site_name": site_name,
                "site_url": site_url,
                "description": description or "",
                "tracking_code": f"ANALYTICS_{site_id}",
                "created_at": datetime.now().isoformat(),
                "stats": {
                    "total_visits": 0,
                    "unique_visitors": 0,
                    "page_views": 0,
                    "bounce_rate": 0.0
                }
            }
            
            self._sites[site_id] = site_data
            self._save_sites()
            
            return {
                "success": True,
                "message": f"Site '{site_name}' registered successfully",
                "site_id": site_id,
                "tracking_code": site_data["tracking_code"],
                "site": site_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def track_event(
        self,
        site_id: str,
        event_type: str,
        event_data: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Track an analytics event"""
        try:
            event_id = f"event_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            event_record = {
                "event_id": event_id,
                "site_id": site_id,
                "event_type": event_type,  # pageview, click, scroll, conversion
                "event_data": event_data,
                "timestamp": datetime.now().isoformat()
            }
            
            if site_id not in self._events:
                self._events[site_id] = []
            
            self._events[site_id].append(event_record)
            self._save_events()
            
            # Update site stats
            site = self._sites.get(site_id)
            if site:
                if event_type == "pageview":
                    site["stats"]["page_views"] += 1
                site["stats"]["total_visits"] += 1
                self._save_sites()
            
            return {
                "success": True,
                "message": "Event tracked successfully",
                "event_id": event_id
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_heatmap_data(
        self,
        site_id: str,
        page_url: str,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get heatmap data for a page"""
        try:
            events = self._events.get(site_id, [])
            
            # Filter by page and date
            filtered_events = []
            for event in events:
                if event.get("event_type") == "click":
                    event_data = event.get("event_data", {})
                    if event_data.get("page_url") == page_url:
                        if date_from and event.get("timestamp") < date_from:
                            continue
                        if date_to and event.get("timestamp") > date_to:
                            continue
                        filtered_events.append(event)
            
            # Generate heatmap data (simplified)
            heatmap_data = []
            for event in filtered_events:
                event_data = event.get("event_data", {})
                heatmap_data.append({
                    "x": event_data.get("x", 0),
                    "y": event_data.get("y", 0),
                    "intensity": 1
                })
            
            return {
                "success": True,
                "page_url": page_url,
                "data_points": len(heatmap_data),
                "heatmap_data": heatmap_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def create_ab_test(
        self,
        site_id: str,
        test_name: str,
        variants: List[Dict[str, Any]],
        traffic_split: Optional[Dict[str, float]] = None
    ) -> Dict[str, Any]:
        """Create an A/B test"""
        try:
            test_id = f"abtest_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            # Default traffic split (50/50)
            if not traffic_split:
                traffic_split = {variant["name"]: 1.0 / len(variants) for variant in variants}
            
            test_data = {
                "test_id": test_id,
                "site_id": site_id,
                "test_name": test_name,
                "variants": variants,
                "traffic_split": traffic_split,
                "status": "active",
                "results": {variant["name"]: {"conversions": 0, "visitors": 0} for variant in variants},
                "created_at": datetime.now().isoformat(),
                "started_at": datetime.now().isoformat()
            }
            
            self._ab_tests[test_id] = test_data
            self._save_ab_tests()
            
            return {
                "success": True,
                "message": f"A/B test '{test_name}' created successfully",
                "test_id": test_id,
                "test": test_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def get_analytics_dashboard(
        self,
        site_id: str,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None
    ) -> Dict[str, Any]:
        """Get analytics dashboard data"""
        try:
            site = self._sites.get(site_id)
            if not site:
                return {
                    "success": False,
                    "error": f"Site '{site_id}' not found"
                }
            
            events = self._events.get(site_id, [])
            
            # Filter by date range
            if date_from or date_to:
                filtered_events = []
                for event in events:
                    timestamp = event.get("timestamp", "")
                    if date_from and timestamp < date_from:
                        continue
                    if date_to and timestamp > date_to:
                        continue
                    filtered_events.append(event)
                events = filtered_events
            
            # Calculate metrics
            pageviews = len([e for e in events if e.get("event_type") == "pageview"])
            clicks = len([e for e in events if e.get("event_type") == "click"])
            conversions = len([e for e in events if e.get("event_type") == "conversion"])
            
            # Get unique visitors (simplified)
            unique_visitors = len(set(e.get("event_data", {}).get("visitor_id", "") for e in events))
            
            dashboard_data = {
                "site_id": site_id,
                "site_name": site.get("site_name", ""),
                "period": {
                    "from": date_from or (datetime.now() - timedelta(days=30)).isoformat(),
                    "to": date_to or datetime.now().isoformat()
                },
                "metrics": {
                    "pageviews": pageviews,
                    "unique_visitors": unique_visitors,
                    "clicks": clicks,
                    "conversions": conversions,
                    "conversion_rate": (conversions / pageviews * 100) if pageviews > 0 else 0
                },
                "events": events[-100:]  # Last 100 events
            }
            
            return {
                "success": True,
                "dashboard": dashboard_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_sites(self) -> List[Dict[str, Any]]:
        """List all registered sites"""
        return [
            {
                "site_id": site["site_id"],
                "site_name": site.get("site_name", ""),
                "site_url": site.get("site_url", ""),
                "stats": site.get("stats", {}),
                "created_at": site.get("created_at", "")
            }
            for site in self._sites.values()
        ]

