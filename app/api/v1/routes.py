import logging

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.repositories.route_repository import RouteRepository
from app.schemas.route import RoutePlanRequest, RoutePlanResponse
from app.services.route_planner import RoutePlanner

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/routes", tags=["Routes"])


@router.post(
    "/plan",
    response_model=RoutePlanResponse,
    summary="Plan a route",
    description="Generate a mocked route between two coordinates.",
)
async def plan_route(
    payload: RoutePlanRequest,
    db: AsyncSession = Depends(get_db),
) -> RoutePlanResponse:
    planner = RoutePlanner()
    route = await planner.plan_route(payload)

    repo = RouteRepository(db)
    db_route = await repo.create(
        start_lat=route.start_lat,
        start_lng=route.start_lng,
        destination_lat=route.destination_lat,
        destination_lng=route.destination_lng,
        estimated_distance_km=route.estimated_distance_km,
        estimated_duration_minutes=route.estimated_duration_minutes,
        route_points=str(route.route_points),
        avoid_highways=route.avoid_highways,
        avoid_tolls=route.avoid_tolls,
        status=route.status,
    )

    route.route_id = db_route.id
    route.created_at = db_route.created_at
    return route
