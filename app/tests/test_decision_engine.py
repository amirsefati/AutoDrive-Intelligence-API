import pytest

from app.services.decision_engine import (
    DecisionEngine,
    DetectedObjectInfo,
    TrafficLightInfo,
    VehicleState,
)


def _make_engine(
    speed: float = 50.0,
    battery: float = 80.0,
    objects: list[DetectedObjectInfo] | None = None,
    traffic_lights: list[TrafficLightInfo] | None = None,
    speed_limit: float = 120.0,
) -> DecisionEngine:
    state = VehicleState(
        speed_kmh=speed,
        battery_level=battery,
        latitude=40.7128,
        longitude=-74.0060,
        heading=90.0,
    )
    return DecisionEngine(
        vehicle_state=state,
        objects=objects or [],
        traffic_lights=traffic_lights or [],
        speed_limit=speed_limit,
    )


def test_pedestrian_ahead_should_slow_down():
    engine = _make_engine(
        speed=50,
        objects=[
            DetectedObjectInfo(
                object_type="pedestrian",
                distance_meters=18,
                relative_position="front",
                confidence=0.92,
            )
        ],
    )
    decision = engine.evaluate("test-vehicle")
    assert decision.action == "slow_down"
    assert "pedestrian" in decision.reason.lower()
    assert decision.risk_score >= 80
    assert decision.recommended_speed_kmh <= 20


def test_obstacle_very_close_should_emergency_brake():
    engine = _make_engine(
        speed=40,
        objects=[
            DetectedObjectInfo(
                object_type="obstacle",
                distance_meters=5,
                relative_position="front",
                confidence=0.95,
            )
        ],
    )
    decision = engine.evaluate("test-vehicle")
    assert decision.action == "emergency_brake"
    assert "obstacle" in decision.reason.lower()
    assert decision.risk_score == 100
    assert decision.recommended_speed_kmh == 0
    assert decision.requires_human_review is True


def test_red_light_should_stop():
    engine = _make_engine(
        speed=45,
        traffic_lights=[
            TrafficLightInfo(state="red", distance_meters=25)
        ],
    )
    decision = engine.evaluate("test-vehicle")
    assert decision.action == "stop"
    assert "red" in decision.reason.lower()
    assert decision.recommended_speed_kmh == 0


def test_low_battery_should_suggest_reroute():
    engine = _make_engine(
        speed=60,
        battery=12,
    )
    decision = engine.evaluate("test-vehicle")
    assert decision.action == "reroute"
    assert "battery" in decision.reason.lower()
    assert decision.risk_score >= 90


def test_clear_road_should_keep_lane():
    engine = _make_engine(speed=80, battery=85)
    decision = engine.evaluate("test-vehicle")
    assert decision.action == "keep_lane"
    assert decision.risk_score == 0
    assert decision.requires_human_review is False


def test_speed_exceeds_limit_should_slow_down():
    engine = _make_engine(speed=130, speed_limit=120)
    decision = engine.evaluate("test-vehicle")
    assert decision.action == "slow_down"
    assert "limit" in decision.reason.lower()


def test_cyclist_on_right_should_change_lane_left():
    engine = _make_engine(
        speed=55,
        objects=[
            DetectedObjectInfo(
                object_type="cyclist",
                distance_meters=5,
                relative_position="right",
                confidence=0.85,
            )
        ],
    )
    decision = engine.evaluate("test-vehicle")
    assert decision.action == "change_lane_left"
    assert "cyclist" in decision.reason.lower()


def test_low_confidence_requires_human_review():
    engine = _make_engine(
        speed=50,
        objects=[
            DetectedObjectInfo(
                object_type="car",
                distance_meters=50,
                relative_position="front",
                confidence=0.45,
            )
        ],
    )
    decision = engine.evaluate("test-vehicle")
    assert decision.requires_human_review is True


def test_vehicle_ahead_close_should_slow_down():
    engine = _make_engine(
        speed=80,
        objects=[
            DetectedObjectInfo(
                object_type="car",
                distance_meters=20,
                relative_position="front",
                confidence=0.9,
            )
        ],
    )
    decision = engine.evaluate("test-vehicle")
    assert decision.action == "slow_down"
