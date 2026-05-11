import json
import logging
import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import get_db
from app.core.redis import get_redis
from app.repositories.telemetry_repository import TelemetryRepository
from app.schemas.telemetry import TelemetryCache, TelemetryCreate, TelemetryResponse

logger = logging.getLogger(__name__)
router = APIRouter(prefix="/api/v1", tags=["Telemetry"])


@router.post(
    "/telemetry",
    response_model=TelemetryResponse,
    summary="Receive vehicle telemetry",
    description="Store telemetry data from a vehicle and cache the latest state in Redis.",
)
async def receive_telemetry(
    payload: TelemetryCreate,
    db: AsyncSession = Depends(get_db),
) -> TelemetryResponse:
    repo = TelemetryRepository(db)
    telemetry = await repo.create(**payload.model_dump())

    redis = await get_redis()
    cache_key = f"vehicle:{payload.vehicle_id}:latest"
    cache_data = TelemetryCache(
        vehicle_id=str(payload.vehicle_id),
        speed_kmh=payload.speed_kmh,
        battery_level=payload.battery_level,
        latitude=payload.latitude,
        longitude=payload.longitude,
        heading=payload.heading,
    )
    await redis.setex(cache_key, 300, cache_data.model_dump_json())

    logger.info("Telemetry stored for vehicle %s", payload.vehicle_id)
    return TelemetryResponse.model_validate(telemetry)
