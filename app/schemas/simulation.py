import uuid

from pydantic import BaseModel, Field


class SimulationRequest(BaseModel):
    vehicle_id: uuid.UUID | None = None
    scenario: str = Field(
        ...,
        pattern=r"^(clear_road|pedestrian_crossing|red_light|obstacle_ahead|highway_fast_vehicle|low_battery|cyclist_on_right)$",
    )


class SimulationResponse(BaseModel):
    scenario: str
    telemetry: dict
    objects: list[dict]
    decision: dict
