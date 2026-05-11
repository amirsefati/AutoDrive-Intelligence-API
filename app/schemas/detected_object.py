import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class DetectedObjectCreate(BaseModel):
    object_type: str = Field(
        ...,
        pattern=r"^(car|pedestrian|cyclist|traffic_light|obstacle|road_sign)$",
        description="Type of detected object",
    )
    distance_meters: float = Field(..., ge=0, le=500)
    relative_position: str = Field(..., pattern=r"^(front|rear|left|right)$")
    confidence: float = Field(..., ge=0, le=1)
    speed_kmh: float | None = Field(None, ge=0)


class DetectedObjectResponse(BaseModel):
    id: uuid.UUID
    vehicle_id: uuid.UUID
    object_type: str
    distance_meters: float
    relative_position: str
    confidence: float
    speed_kmh: float | None
    created_at: datetime

    model_config = {"from_attributes": True}
