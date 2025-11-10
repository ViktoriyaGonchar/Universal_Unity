"""
IoT Commander service - Platform for managing IoT devices with sensors, notifications and automation
"""
import json
from datetime import datetime
from pathlib import Path
from typing import Optional, Dict, Any, List
from app.core.config import settings


class IoTCommanderService:
    """Service for IoT device management"""
    
    def __init__(self):
        self.iot_dir = Path(settings.UPLOAD_DIR) / "iot_commander"
        self.iot_dir.mkdir(parents=True, exist_ok=True)
        self.devices_file = self.iot_dir / "devices.json"
        self.sensors_file = self.iot_dir / "sensors.json"
        self.automations_file = self.iot_dir / "automations.json"
        self._devices = self._load_devices()
        self._sensors = self._load_sensors()
        self._automations = self._load_automations()
    
    def _load_devices(self) -> Dict[str, Any]:
        """Load devices from file"""
        if self.devices_file.exists():
            try:
                with open(self.devices_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_devices(self):
        """Save devices to file"""
        try:
            with open(self.devices_file, 'w', encoding='utf-8') as f:
                json.dump(self._devices, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving devices: {e}")
    
    def _load_sensors(self) -> Dict[str, Any]:
        """Load sensors from file"""
        if self.sensors_file.exists():
            try:
                with open(self.sensors_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_sensors(self):
        """Save sensors to file"""
        try:
            with open(self.sensors_file, 'w', encoding='utf-8') as f:
                json.dump(self._sensors, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving sensors: {e}")
    
    def _load_automations(self) -> Dict[str, Any]:
        """Load automations from file"""
        if self.automations_file.exists():
            try:
                with open(self.automations_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def _save_automations(self):
        """Save automations to file"""
        try:
            with open(self.automations_file, 'w', encoding='utf-8') as f:
                json.dump(self._automations, f, indent=2, ensure_ascii=False)
        except Exception as e:
            print(f"Error saving automations: {e}")
    
    def register_device(
        self,
        device_name: str,
        device_type: str,
        device_id: Optional[str] = None,
        location: Optional[str] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> Dict[str, Any]:
        """
        Register an IoT device
        
        Args:
            device_name: Device name
            device_type: Device type (sensor, actuator, gateway, etc.)
            device_id: Optional device ID (auto-generated if not provided)
            location: Optional device location
            metadata: Optional device metadata
        
        Returns:
            Dictionary with device registration result
        """
        try:
            if not device_id:
                device_id = f"device_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            device_data = {
                "device_id": device_id,
                "device_name": device_name,
                "device_type": device_type,
                "location": location,
                "metadata": metadata or {},
                "status": "online",
                "sensors": [],
                "last_seen": datetime.now().isoformat(),
                "created_at": datetime.now().isoformat()
            }
            
            self._devices[device_id] = device_data
            self._save_devices()
            
            return {
                "success": True,
                "message": f"Device '{device_name}' registered successfully",
                "device_id": device_id,
                "device": device_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def add_sensor(
        self,
        device_id: str,
        sensor_name: str,
        sensor_type: str,
        unit: Optional[str] = None
    ) -> Dict[str, Any]:
        """Add sensor to device"""
        try:
            device = self._devices.get(device_id)
            if not device:
                return {
                    "success": False,
                    "error": f"Device '{device_id}' not found"
                }
            
            sensor_id = f"sensor_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            sensor_data = {
                "sensor_id": sensor_id,
                "device_id": device_id,
                "sensor_name": sensor_name,
                "sensor_type": sensor_type,  # temperature, humidity, motion, light, etc.
                "unit": unit,
                "readings": [],
                "created_at": datetime.now().isoformat()
            }
            
            self._sensors[sensor_id] = sensor_data
            device["sensors"].append(sensor_id)
            device["last_seen"] = datetime.now().isoformat()
            self._save_sensors()
            self._save_devices()
            
            return {
                "success": True,
                "message": "Sensor added successfully",
                "sensor_id": sensor_id,
                "sensor": sensor_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def record_sensor_reading(
        self,
        sensor_id: str,
        value: float,
        timestamp: Optional[str] = None
    ) -> Dict[str, Any]:
        """Record sensor reading"""
        try:
            sensor = self._sensors.get(sensor_id)
            if not sensor:
                return {
                    "success": False,
                    "error": f"Sensor '{sensor_id}' not found"
                }
            
            reading = {
                "value": value,
                "timestamp": timestamp or datetime.now().isoformat()
            }
            
            sensor["readings"].append(reading)
            
            # Keep only last 1000 readings
            if len(sensor["readings"]) > 1000:
                sensor["readings"] = sensor["readings"][-1000:]
            
            self._save_sensors()
            
            # Check automations
            self._check_automations(sensor_id, value)
            
            return {
                "success": True,
                "message": "Reading recorded successfully",
                "reading": reading
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _check_automations(self, sensor_id: str, value: float):
        """Check if any automations should be triggered"""
        for automation in self._automations.values():
            if automation.get("sensor_id") == sensor_id:
                condition = automation.get("condition", {})
                condition_type = condition.get("type")
                threshold = condition.get("threshold")
                
                triggered = False
                if condition_type == "greater_than" and value > threshold:
                    triggered = True
                elif condition_type == "less_than" and value < threshold:
                    triggered = True
                elif condition_type == "equals" and value == threshold:
                    triggered = True
                
                if triggered:
                    # Execute action
                    action = automation.get("action", {})
                    automation["last_triggered"] = datetime.now().isoformat()
                    automation["trigger_count"] = automation.get("trigger_count", 0) + 1
                    self._save_automations()
    
    def create_automation(
        self,
        name: str,
        sensor_id: str,
        condition: Dict[str, Any],
        action: Dict[str, Any],
        enabled: bool = True
    ) -> Dict[str, Any]:
        """Create an automation rule"""
        try:
            automation_id = f"auto_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            automation_data = {
                "automation_id": automation_id,
                "name": name,
                "sensor_id": sensor_id,
                "condition": condition,
                "action": action,
                "enabled": enabled,
                "trigger_count": 0,
                "last_triggered": None,
                "created_at": datetime.now().isoformat()
            }
            
            self._automations[automation_id] = automation_data
            self._save_automations()
            
            return {
                "success": True,
                "message": f"Automation '{name}' created successfully",
                "automation_id": automation_id,
                "automation": automation_data
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def send_notification(
        self,
        device_id: str,
        message: str,
        notification_type: str = "alert"
    ) -> Dict[str, Any]:
        """Send notification for device"""
        try:
            device = self._devices.get(device_id)
            if not device:
                return {
                    "success": False,
                    "error": f"Device '{device_id}' not found"
                }
            
            notification_id = f"notif_{datetime.now().strftime('%Y%m%d_%H%M%S_%f')}"
            
            notification = {
                "notification_id": notification_id,
                "device_id": device_id,
                "device_name": device.get("device_name", ""),
                "message": message,
                "notification_type": notification_type,
                "timestamp": datetime.now().isoformat()
            }
            
            return {
                "success": True,
                "message": "Notification sent successfully",
                "notification": notification
            }
        
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def list_devices(self) -> List[Dict[str, Any]]:
        """List all devices"""
        return [
            {
                "device_id": device["device_id"],
                "device_name": device.get("device_name", ""),
                "device_type": device.get("device_type", ""),
                "location": device.get("location", ""),
                "status": device.get("status", ""),
                "sensor_count": len(device.get("sensors", [])),
                "last_seen": device.get("last_seen", ""),
                "created_at": device.get("created_at", "")
            }
            for device in self._devices.values()
        ]
    
    def get_device_sensors(self, device_id: str) -> List[Dict[str, Any]]:
        """Get sensors for a device"""
        device = self._devices.get(device_id)
        if not device:
            return []
        
        sensors = []
        for sensor_id in device.get("sensors", []):
            sensor = self._sensors.get(sensor_id)
            if sensor:
                sensors.append(sensor)
        
        return sensors

