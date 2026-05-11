import pytest

from app.schemas.simulation import SimulationRequest
from app.services.simulator import Simulator, SCENARIOS


def test_simulator_pedestrian_crossing():
    request = SimulationRequest(scenario="pedestrian_crossing")
    sim = Simulator()
    result = sim.generate_scenario(request)
    assert result.scenario == "pedestrian_crossing"
    assert result.decision["action"] == "slow_down"
    assert result.decision["risk_score"] >= 80


def test_simulator_obstacle_ahead():
    request = SimulationRequest(scenario="obstacle_ahead")
    sim = Simulator()
    result = sim.generate_scenario(request)
    assert result.scenario == "obstacle_ahead"
    assert result.decision["action"] == "emergency_brake"


def test_simulator_red_light():
    request = SimulationRequest(scenario="red_light")
    sim = Simulator()
    result = sim.generate_scenario(request)
    assert result.scenario == "red_light"
    assert result.decision["action"] == "stop"


def test_simulator_low_battery():
    request = SimulationRequest(scenario="low_battery")
    sim = Simulator()
    result = sim.generate_scenario(request)
    assert result.scenario == "low_battery"
    assert result.decision["action"] == "reroute"


def test_simulator_clear_road():
    request = SimulationRequest(scenario="clear_road")
    sim = Simulator()
    result = sim.generate_scenario(request)
    assert result.scenario == "clear_road"
    assert result.decision["action"] == "keep_lane"


def test_simulator_cyclist_on_right():
    request = SimulationRequest(scenario="cyclist_on_right")
    sim = Simulator()
    result = sim.generate_scenario(request)
    assert result.scenario == "cyclist_on_right"
    assert result.decision["action"] == "change_lane_left"


def test_all_scenarios_have_configs():
    scenarios = [
        "clear_road",
        "pedestrian_crossing",
        "red_light",
        "obstacle_ahead",
        "highway_fast_vehicle",
        "low_battery",
        "cyclist_on_right",
    ]
    for s in scenarios:
        assert s in SCENARIOS, f"Missing scenario config: {s}"
        assert "speed" in SCENARIOS[s]
        assert "battery" in SCENARIOS[s]
