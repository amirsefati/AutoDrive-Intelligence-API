import random
import uuid
from datetime import datetime, timezone

from app.schemas.decision import DrivingDecisionResponse
from app.schemas.detected_object import DetectedObjectCreate
from app.schemas.simulation import SimulationRequest, SimulationResponse
from app.schemas.telemetry import TelemetryCreate
from app.services.decision_engine import (
    DecisionEngine,
    DetectedObjectInfo,
    TrafficLightInfo,
    VehicleState,
)

SCENARIOS = {
    "clear_road": {
        "description": "No obstacles, normal driving",
        "speed": 80.0,
        "battery": 85.0,
        "objects": [],
        "traffic_lights": [],
    },
    "pedestrian_crossing": {
        "description": "Pedestrian detected ahead",
        "speed": 50.0,
        "battery": 80.0,
        "objects": [
            {"object_type": "pedestrian", "distance_meters": 18, "relative_position": "front", "confidence": 0.92},
        ],
        "traffic_lights": [],
    },
    "red_light": {
        "description": "Red traffic light ahead",
        "speed": 45.0,
        "battery": 75.0,
        "objects": [
            {"object_type": "traffic_light", "distance_meters": 25, "relative_position": "front", "confidence": 0.98},
        ],
        "traffic_lights": [{"state": "red", "distance_meters": 25}],
    },
    "obstacle_ahead": {
        "description": "Obstacle on the road",
        "speed": 40.0,
        "battery": 90.0,
        "objects": [
            {"object_type": "obstacle", "distance_meters": 8, "relative_position": "front", "confidence": 0.95},
        ],
        "traffic_lights": [],
    },
    "highway_fast_vehicle": {
        "description": "Fast vehicle on highway",
        "speed": 110.0,
        "battery": 70.0,
        "objects": [
            {"object_type": "car", "distance_meters": 25, "relative_position": "front", "confidence": 0.88, "speed_kmh": 120},
        ],
        "traffic_lights": [],
    },
    "low_battery": {
        "description": "Battery critically low",
        "speed": 60.0,
        "battery": 12.0,
        "objects": [],
        "traffic_lights": [],
    },
    "cyclist_on_right": {
        "description": "Cyclist detected on right side",
        "speed": 55.0,
        "battery": 80.0,
        "objects": [
            {"object_type": "cyclist", "distance_meters": 5, "relative_position": "right", "confidence": 0.85},
        ],
        "traffic_lights": [],
    },
}


class Simulator:

    def __init__(self, vehicle_id: uuid.UUID | None = None):
        self.vehicle_id = vehicle_id or uuid.uuid4()

    def generate_scenario(self, request: SimulationRequest) -> SimulationResponse:
        scenario_config = SCENARIOS.get(request.scenario)
        if scenario_config is None:
            raise ValueError(f"Unknown scenario: {request.scenario}")

        telemetry = self._build_telemetry(scenario_config)
        objects = [
            DetectedObjectCreate(**obj) for obj in scenario_config["objects"]
        ]

        vehicle_state = VehicleState(
            speed_kmh=telemetry.speed_kmh,
            battery_level=telemetry.battery_level,
            latitude=telemetry.latitude,
            longitude=telemetry.longitude,
            heading=telemetry.heading,
        )

        object_infos = [
            DetectedObjectInfo(
                object_type=obj.object_type,
                distance_meters=obj.distance_meters,
                relative_position=obj.relative_position,
                confidence=obj.confidence,
                speed_kmh=obj.speed_kmh,
            )
            for obj in objects
        ]

        traffic_lights = [
            TrafficLightInfo(state=tl["state"], distance_meters=tl["distance_meters"])
            for tl in scenario_config.get("traffic_lights", [])
        ]

        engine = DecisionEngine(
            vehicle_state=vehicle_state,
            objects=object_infos,
            traffic_lights=traffic_lights,
        )

        decision = engine.evaluate(str(self.vehicle_id))

        return SimulationResponse(
            scenario=request.scenario,
            telemetry=telemetry.model_dump(),
            objects=[obj.model_dump() for obj in objects],
            decision=decision.model_dump(),
        )

    def _build_telemetry(self, config: dict) -> TelemetryCreate:
        return TelemetryCreate(
            vehicle_id=self.vehicle_id,
            speed_kmh=config["speed"],
            steering_angle=random.uniform(-5, 5),
            latitude=random.uniform(40.0, 41.0),
            longitude=random.uniform(-74.0, -73.0),
            heading=random.uniform(0, 360),
            battery_level=config["battery"],
            brake_status=False,
            timestamp=datetime.now(timezone.utc),
        )
