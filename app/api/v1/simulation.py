import logging

from fastapi import APIRouter

from app.schemas.simulation import SimulationRequest, SimulationResponse
from app.services.simulator import Simulator

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/simulation", tags=["Simulation"])


@router.post(
    "/scenario",
    response_model=SimulationResponse,
    summary="Generate a simulated driving scenario",
    description="Generate fake telemetry, road objects, and return a driving decision for a given scenario.",
)
async def run_scenario(payload: SimulationRequest) -> SimulationResponse:
    simulator = Simulator(vehicle_id=payload.vehicle_id)
    result = simulator.generate_scenario(payload)
    logger.info("Simulated scenario: %s", payload.scenario)
    return result
