"""
IoT Commander Pydantic schemas
"""
from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List


class RegisterDeviceRequest(BaseModel):
    """Register device request schema"""
    device_name: str = Field(..., description="Device name")
    device_type: str = Field(..., description="Device type: sensor, actuator, gateway, etc.")
    device_id: Optional[str] = Field(None, description="Device ID (auto-generated if not provided)")
    location: Optional[str] = Field(None, description="Device location")
    metadata: Optional[Dict[str, Any]] = Field(None, description="Device metadata")


class AddSensorRequest(BaseModel):
    """Add sensor request schema"""
    device_id: str = Field(..., description="Device ID")
    sensor_name: str = Field(..., description="Sensor name")
    sensor_type: str = Field(..., description="Sensor type: temperature, humidity, motion, etc.")
    unit: Optional[str] = Field(None, description="Measurement unit")


class RecordReadingRequest(BaseModel):
    """Record reading request schema"""
    sensor_id: str = Field(..., description="Sensor ID")
    value: float = Field(..., description="Sensor reading value")
    timestamp: Optional[str] = Field(None, description="Timestamp (ISO format)")


class CreateAutomationRequest(BaseModel):
    """Create automation request schema"""
    name: str = Field(..., description="Automation name")
    sensor_id: str = Field(..., description="Sensor ID")
    condition: Dict[str, Any] = Field(..., description="Condition (type, threshold)")
    action: Dict[str, Any] = Field(..., description="Action to perform")
    enabled: bool = Field(True, description="Whether automation is enabled")


class DeviceInfo(BaseModel):
    """Device information schema"""
    device_id: str
    device_name: str
    device_type: str
    location: Optional[str]
    status: str
    sensor_count: int
    last_seen: str
    created_at: str

