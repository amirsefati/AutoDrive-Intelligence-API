import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class RoutePlanRequest(BaseModel):
    start_lat: float = Field(..., ge=-90, le=90)
    start_lng: float = Field(..., ge=-180, le=180)
    destination_lat: float = Field(..., ge=-90, le=90)
    destination_lng: float = Field(..., ge=-180, le=180)
    avoid_highways: bool = False
    avoid_tolls: bool = False


class RoutePlanResponse(BaseModel):
    route_id: uuid.UUID | None = None
    start_lat: float
    start_lng: float
    destination_lat: float
    destination_lng: float
    estimated_distance_km: float
    estimated_duration_minutes: float
    route_points: list[dict]
    avoid_highways: bool
    avoid_tolls: bool
    status: str
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
