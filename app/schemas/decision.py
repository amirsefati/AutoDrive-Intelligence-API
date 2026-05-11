import uuid
from datetime import datetime

from pydantic import BaseModel, Field


class DrivingDecisionResponse(BaseModel):
    id: uuid.UUID | None = None
    vehicle_id: uuid.UUID
    action: str = Field(
        ...,
        pattern=r"^(keep_lane|slow_down|stop|change_lane_left|change_lane_right|emergency_brake|reroute)$",
    )
    reason: str
    risk_score: int = Field(..., ge=0, le=100)
    recommended_speed_kmh: float = Field(..., ge=0)
    requires_human_review: bool = False
    created_at: datetime | None = None

    model_config = {"from_attributes": True}
