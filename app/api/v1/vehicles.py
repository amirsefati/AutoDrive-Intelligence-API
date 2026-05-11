import logging
import uuid

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import get_redis
from app.repositories.decision_repository import DecisionRepository
from app.repositories.detected_object_repository import DetectedObjectRepository
from app.repositories.telemetry_repository import TelemetryRepository
from app.repositories.vehicle_repository import VehicleRepository
from app.schemas.decision import DrivingDecisionResponse
from app.schemas.detected_object import DetectedObjectCreate, DetectedObjectResponse
from app.schemas.telemetry import TelemetryCache
from app.services.decision_engine import (
    DecisionEngine,
    DetectedObjectInfo,
    TrafficLightInfo,
    VehicleState,
)

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1/vehicles", tags=["Vehicles"])


@router.post(
    "/{vehicle_id}/objects",
    response_model=DetectedObjectResponse,
    summary="Submit detected road objects",
    description="Receive detected road objects from vehicle sensors.",
)
async def submit_detected_object(
    vehicle_id: uuid.UUID,
    payload: DetectedObjectCreate,
    db: AsyncSession = Depends(get_db),
) -> DetectedObjectResponse:
    repo = DetectedObjectRepository(db)
    obj = await repo.create(vehicle_id=vehicle_id, **payload.model_dump())
    logger.info("Object detected for vehicle %s: %s", vehicle_id, payload.object_type)
    return DetectedObjectResponse.model_validate(obj)


@router.get(
    "/{vehicle_id}/decision",
    response_model=DrivingDecisionResponse,
    summary="Get driving decision",
    description="Analyze vehicle state and detected objects to return a driving decision.",
)
async def get_decision(
    vehicle_id: uuid.UUID,
    db: AsyncSession = Depends(get_db),
) -> DrivingDecisionResponse:
    vehicle_repo = VehicleRepository(db)
    vehicle = await vehicle_repo.get(vehicle_id)
    if vehicle is None:
        raise HTTPException(status_code=404, detail="Vehicle not found")

    redis = await get_redis()
    cache_key = f"vehicle:{vehicle_id}:latest"
    cached = await redis.get(cache_key)

    if cached:
        state_data = TelemetryCache.model_validate_json(cached)
        vehicle_state = VehicleState(
            speed_kmh=state_data.speed_kmh,
            battery_level=state_data.battery_level,
            latitude=state_data.latitude,
            longitude=state_data.longitude,
            heading=state_data.heading,
        )
    else:
        telemetry_repo = TelemetryRepository(db)
        recent = await telemetry_repo.list(vehicle_id=vehicle_id)
        if not recent:
            raise HTTPException(status_code=404, detail="No telemetry data for vehicle")
        latest = recent[-1]
        vehicle_state = VehicleState(
            speed_kmh=latest.speed_kmh,
            battery_level=latest.battery_level,
            latitude=latest.latitude,
            longitude=latest.longitude,
            heading=latest.heading,
        )

    obj_repo = DetectedObjectRepository(db)
    detected_objects = await obj_repo.list(vehicle_id=vehicle_id)

    object_infos = [
        DetectedObjectInfo(
            object_type=obj.object_type,
            distance_meters=obj.distance_meters,
            relative_position=obj.relative_position,
            confidence=obj.confidence,
            speed_kmh=obj.speed_kmh,
        )
        for obj in detected_objects
    ]

    engine = DecisionEngine(vehicle_state=vehicle_state, objects=object_infos)
    decision = engine.evaluate(str(vehicle_id))

    decision_repo = DecisionRepository(db)
    await decision_repo.create(
        vehicle_id=vehicle_id,
        action=decision.action,
        reason=decision.reason,
        risk_score=decision.risk_score,
        recommended_speed_kmh=decision.recommended_speed_kmh,
        requires_human_review=decision.requires_human_review,
    )

    return decision
