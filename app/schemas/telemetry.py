import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class TelemetryCreate(BaseModel):
    vehicle_id: uuid.UUID
    speed_kmh: float = Field(..., ge=0, le=500, description="Current speed in km/h")
    steering_angle: float = Field(0.0, ge=-45, le=45, description="Steering angle in degrees")
    latitude: float = Field(..., ge=-90, le=90)
    longitude: float = Field(..., ge=-180, le=180)
    heading: float = Field(0.0, ge=0, le=360)
    battery_level: float = Field(100.0, ge=0, le=100)
    brake_status: bool = False
    timestamp: datetime | None = None


class TelemetryResponse(BaseModel):
    id: uuid.UUID
    vehicle_id: uuid.UUID
    speed_kmh: float
    steering_angle: float
    latitude: float
    longitude: float
    heading: float
    battery_level: float
    brake_status: bool
    timestamp: datetime

    model_config = {"from_attributes": True}


class TelemetryCache(BaseModel):
    vehicle_id: str
    speed_kmh: float
    battery_level: float
    latitude: float
    longitude: float
    heading: float
