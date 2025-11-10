"""
CrossPlatform Builder service - Framework for cross-platform mobile apps
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class CrossPlatformService:
    """Service for building cross-platform mobile applications"""
    
    def __init__(self):
        self.apps_dir = Path(settings.UPLOAD_DIR) / "crossplatform"
        self.apps_dir.mkdir(parents=True, exist_ok=True)
        self.apps_file = self.apps_dir / "apps.json"
        self._apps = self._load_apps()
    
    def _load_apps(self) -> Dict[str, Any]:
        """Load app definitions from file"""
        if self.apps_file.exists():
            try:
                with open(self.apps_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_apps(self):
        """Save app definitions to file"""
        try:
            with open(self.apps_file, 'w', encoding='utf-8') as f:
                json.dump(self._apps, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving apps: {e}")
    
    def create_app(
        self,
        app_name: str,
        platform: List[str],
        features: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Create a cross-platform mobile app
        
        Args:
            app_name: Application name
            platform: List of target platforms (ios, android, web)
            features: Optional features configuration
        
        Returns:
            Dictionary with app creation result
        """
        try:
            app_id = f"app_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            app_dir = self.apps_dir / app_id
            app_dir.mkdir(parents=True, exist_ok=True)
            
            # Generate app structure
            app_config = {
                "app_id": app_id,
                "app_name": app_name,
                "platform": platform,
                "features": features or {},
                "created_at": datetime.now().isoformat(),
                "updated_at": datetime.now().isoformat(),
                "app_directory": str(app_dir)
            }
            
            # Generate platform-specific code
            if "ios" in platform:
                self._generate_ios_config(app_dir, app_config)
            if "android" in platform:
                self._generate_android_config(app_dir, app_config)
            if "web" in platform:
                self._generate_web_config(app_dir, app_config)
            
            # Generate shared code
            self._generate_shared_code(app_dir, app_config)
            
            self._apps[app_id] = app_config
            self._save_apps()
            
            return {
                "success": True,
                "message": f"Cross-platform app '{app_name}' created successfully",
                "app_id": app_id,
                "platforms": platform,
                "app_directory": str(app_dir)
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _generate_ios_config(self, app_dir: Path, config: Dict[str, Any]):
        """Generate iOS configuration"""
        ios_dir = app_dir / "ios"
        ios_dir.mkdir(exist_ok=True)
        
        # Generate Info.plist template
        info_plist = f"""<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>CFBundleName</key>
    <string>{config['app_name']}</string>
    <key>CFBundleIdentifier</key>
    <string>com.universalunity.{config['app_id']}</string>
    <key>CFBundleVersion</key>
    <string>1.0</string>
</dict>
</plist>"""
        
        (ios_dir / "Info.plist").write_text(info_plist, encoding='utf-8')
    
    def _generate_android_config(self, app_dir: Path, config: Dict[str, Any]):
        """Generate Android configuration"""
        android_dir = app_dir / "android"
        android_dir.mkdir(exist_ok=True)
        
        # Generate AndroidManifest.xml template
        manifest = f"""<?xml version="1.0" encoding="utf-8"?>
<manifest xmlns:android="http://schemas.android.com/apk/res/android"
    package="com.universalunity.{config['app_id']}">
    <application
        android:label="{config['app_name']}"
        android:name=".MainApplication">
        <activity
            android:name=".MainActivity"
            android:label="{config['app_name']}">
        </activity>
    </application>
</manifest>"""
        
        (android_dir / "AndroidManifest.xml").write_text(manifest, encoding='utf-8')
    
    def _generate_web_config(self, app_dir: Path, config: Dict[str, Any]):
        """Generate web configuration"""
        web_dir = app_dir / "web"
        web_dir.mkdir(exist_ok=True)
        
        # Generate index.html
        index_html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{config['app_name']}</title>
</head>
<body>
    <div id="root"></div>
    <script src="app.js"></script>
</body>
</html>"""
        
        (web_dir / "index.html").write_text(index_html, encoding='utf-8')
    
    def _generate_shared_code(self, app_dir: Path, config: Dict[str, Any]):
        """Generate shared code"""
        src_dir = app_dir / "src"
        src_dir.mkdir(exist_ok=True)
        
        # Generate main app component
        app_js = f"""import React from 'react';
import {{ View, Text, StyleSheet }} from 'react-native';

const App = () => {{
  return (
    <View style={{styles.container}}>
      <Text style={{styles.title}}>{config['app_name']}</Text>
      <Text style={{styles.subtitle}}>Cross-platform mobile app</Text>
    </View>
  );
}};

const styles = StyleSheet.create({{
  container: {{
    flex: 1,
    justifyContent: 'center',
    alignItems: 'center',
    backgroundColor: '#fff',
  }},
  title: {{
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 10,
  }},
  subtitle: {{
    fontSize: 16,
    color: '#666',
  }},
}});

export default App;"""
        
        (src_dir / "App.js").write_text(app_js, encoding='utf-8')
    
    def get_app(self, app_id: str) -> Optional[Dict[str, Any]]:
        """Get app configuration"""
        return self._apps.get(app_id)
    
    def list_apps(self) -> List[Dict[str, Any]]:
        """List all apps"""
        return [
            {
                "app_id": app_id,
                "app_name": app.get("app_name", ""),
                "platform": app.get("platform", []),
                "created_at": app.get("created_at", "")
            }
            for app_id, app in self._apps.items()
        ]

