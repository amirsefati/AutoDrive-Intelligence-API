from dataclasses import dataclass

from app.core.config import settings
from app.schemas.decision import DrivingDecisionResponse


@dataclass
class VehicleState:
    speed_kmh: float
    battery_level: float
    latitude: float
    longitude: float
    heading: float


@dataclass
class DetectedObjectInfo:
    object_type: str
    distance_meters: float
    relative_position: str
    confidence: float
    speed_kmh: float | None = None


@dataclass
class TrafficLightInfo:
    state: str
    distance_meters: float


class DecisionEngine:

    def __init__(
        self,
        vehicle_state: VehicleState,
        objects: list[DetectedObjectInfo],
        traffic_lights: list[TrafficLightInfo] | None = None,
        speed_limit: float | None = None,
    ):
        self.vehicle_state = vehicle_state
        self.objects = objects
        self.traffic_lights = traffic_lights or []
        self.speed_limit = speed_limit or settings.speed_limit_kmh

    def evaluate(self, vehicle_id: str) -> DrivingDecisionResponse:
        checks: list[tuple[int, str, str, float, bool]] = []

        checks.append(self._check_battery())
        checks.append(self._check_speed_limit())
        checks.append(self._check_traffic_lights())
        checks.append(self._check_obstacles())

        for obj in self.objects:
            checks.append(self._check_object(obj))

        checks = [c for c in checks if c is not None]

        if not checks:
            return DrivingDecisionResponse(
                vehicle_id=vehicle_id,
                action="keep_lane",
                reason="Clear road ahead, no hazards detected",
                risk_score=0,
                recommended_speed_kmh=min(self.vehicle_state.speed_kmh, self.speed_limit),
                requires_human_review=False,
            )

        checks.sort(key=lambda x: x[0], reverse=True)
        risk_score = max(c[0] for c in checks)
        priority_check = checks[0]

        requires_review = any(c[4] for c in checks)

        return DrivingDecisionResponse(
            vehicle_id=vehicle_id,
            action=priority_check[1],
            reason=priority_check[2],
            risk_score=risk_score,
            recommended_speed_kmh=priority_check[3],
            requires_human_review=requires_review,
        )

    def _check_battery(self) -> tuple[int, str, str, float, bool] | None:
        if self.vehicle_state.battery_level < settings.battery_reroute_threshold:
            return (
                90,
                "reroute",
                f"Low battery ({self.vehicle_state.battery_level:.1f}%): rerouting to charging station",
                0,
                True,
            )
        return None

    def _check_speed_limit(self) -> tuple[int, str, str, float, bool] | None:
        if self.vehicle_state.speed_kmh > self.speed_limit:
            return (
                60,
                "slow_down",
                f"Speed {self.vehicle_state.speed_kmh:.0f} km/h exceeds limit of {self.speed_limit:.0f} km/h",
                self.speed_limit,
                False,
            )
        return None

    def _check_traffic_lights(self) -> tuple[int, str, str, float, bool] | None:
        for tl in self.traffic_lights:
            if tl.state == "red" and tl.distance_meters <= settings.red_light_stop_distance_m:
                return (
                    95,
                    "stop",
                    f"Red traffic light {tl.distance_meters:.0f}m ahead",
                    0,
                    False,
                )
        return None

    def _check_obstacles(self) -> tuple[int, str, str, float, bool] | None:
        for obj in self.objects:
            if obj.object_type == "obstacle" and obj.relative_position == "front":
                if obj.distance_meters <= settings.obstacle_emergency_distance_m:
                    return (
                        100,
                        "emergency_brake",
                        f"Obstacle detected {obj.distance_meters:.0f}m ahead — emergency braking",
                        0,
                        True,
                    )
        return None

    def _check_object(self, obj: DetectedObjectInfo) -> tuple[int, str, str, float, bool] | None:
        low_confidence = obj.confidence < settings.low_confidence_threshold

        if obj.object_type == "pedestrian" and obj.relative_position == "front":
            if obj.distance_meters <= settings.pedestrian_brake_distance_m:
                return (
                    82,
                    "slow_down",
                    f"Pedestrian detected {obj.distance_meters:.0f}m ahead",
                    max(15, self.vehicle_state.speed_kmh * 0.3),
                    low_confidence or False,
                )

        if obj.object_type == "cyclist" and obj.relative_position == "right":
            return (
                55,
                "change_lane_left",
                f"Cyclist detected {obj.distance_meters:.0f}m to the right",
                self.vehicle_state.speed_kmh,
                low_confidence,
            )

        if obj.object_type == "car" and obj.relative_position == "front":
            if obj.distance_meters < 30:
                return (
                    50,
                    "slow_down",
                    f"Vehicle ahead at {obj.distance_meters:.0f}m, reducing speed",
                    max(30, self.vehicle_state.speed_kmh * 0.6),
                    False,
                )

        if obj.object_type == "traffic_light" and obj.relative_position == "front":
            return (
                10,
                "keep_lane",
                f"Traffic light ahead at {obj.distance_meters:.0f}m",
                self.vehicle_state.speed_kmh,
                False,
            )

        if low_confidence:
            return (
                40,
                "keep_lane",
                f"Low confidence detection ({obj.confidence:.0%}) for {obj.object_type} — monitoring",
                self.vehicle_state.speed_kmh * 0.8,
                True,
            )

        return None
