from typing import Optional

import redis.asyncio as redis_async

from app.core.config import settings

_redis_client: Optional[redis_async.Redis] = None


async def get_redis() -> redis_async.Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = redis_async.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


async def close_redis():
    global _redis_client
    if _redis_client:
        await _redis_client.close()
        _redis_client = None
