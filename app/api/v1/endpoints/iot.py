"""
IoT endpoints
"""
from fastapi import APIRouter, HTTPException
from typing import Optional, Dict, Any, List
from app.schemas.iot import (
    RegisterDeviceRequest,
    AddSensorRequest,
    RecordReadingRequest,
    CreateAutomationRequest,
    DeviceInfo
)
from app.services.iot_commander import IoTCommanderService
import logging

router = APIRouter()
logger = logging.getLogger(__name__)

# Initialize service
iot_commander_service = IoTCommanderService()


# IoT Commander
@router.post("/iot-commander/devices/register")
async def iot_commander_register(request: RegisterDeviceRequest):
    """
    IoT Commander - Register an IoT device
    
    Register devices with:
    - Sensor management
    - Location tracking
    - Status monitoring
    """
    try:
        result = iot_commander_service.register_device(
            device_name=request.device_name,
            device_type=request.device_type,
            device_id=request.device_id,
            location=request.location,
            metadata=request.metadata
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to register device")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Device registration error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to register device: {str(e)}"
        )


@router.get("/iot-commander/devices", response_model=List[DeviceInfo])
async def iot_commander_list():
    """List all IoT devices"""
    try:
        devices = iot_commander_service.list_devices()
        return [DeviceInfo(**device) for device in devices]
    except Exception as e:
        logger.error(f"Error listing devices: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to list devices: {str(e)}"
        )


@router.post("/iot-commander/sensors/add")
async def iot_commander_add_sensor(request: AddSensorRequest):
    """Add sensor to device"""
    try:
        result = iot_commander_service.add_sensor(
            device_id=request.device_id,
            sensor_name=request.sensor_name,
            sensor_type=request.sensor_type,
            unit=request.unit
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to add sensor")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Sensor addition error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to add sensor: {str(e)}"
        )


@router.post("/iot-commander/sensors/readings/record")
async def iot_commander_record_reading(request: RecordReadingRequest):
    """Record sensor reading"""
    try:
        result = iot_commander_service.record_sensor_reading(
            sensor_id=request.sensor_id,
            value=request.value,
            timestamp=request.timestamp
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to record reading")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Reading recording error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to record reading: {str(e)}"
        )


@router.get("/iot-commander/devices/{device_id}/sensors")
async def iot_commander_get_sensors(device_id: str):
    """Get sensors for a device"""
    try:
        sensors = iot_commander_service.get_device_sensors(device_id)
        return {
            "status": "success",
            "sensors": sensors,
            "count": len(sensors)
        }
    except Exception as e:
        logger.error(f"Error getting sensors: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to get sensors: {str(e)}"
        )


@router.post("/iot-commander/automations/create")
async def iot_commander_create_automation(request: CreateAutomationRequest):
    """Create an automation rule"""
    try:
        result = iot_commander_service.create_automation(
            name=request.name,
            sensor_id=request.sensor_id,
            condition=request.condition,
            action=request.action,
            enabled=request.enabled
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to create automation")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Automation creation error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to create automation: {str(e)}"
        )


@router.post("/iot-commander/notifications/send")
async def iot_commander_send_notification(
    device_id: str,
    message: str,
    notification_type: str = "alert"
):
    """Send notification for device"""
    try:
        result = iot_commander_service.send_notification(
            device_id=device_id,
            message=message,
            notification_type=notification_type
        )
        
        if result.get("success"):
            return result
        else:
            raise HTTPException(
                status_code=400,
                detail=result.get("error", "Failed to send notification")
            )
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Notification error: {str(e)}", exc_info=True)
        raise HTTPException(
            status_code=500,
            detail=f"Failed to send notification: {str(e)}"
        )
