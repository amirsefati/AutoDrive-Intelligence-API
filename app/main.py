import logging
import time
from contextlib import asynccontextmanager

import prometheus_client
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response
from prometheus_client import Counter, Histogram

from app.api.v1 import routes as routes_router
from app.api.v1 import simulation as simulation_router
from app.api.v1 import telemetry as telemetry_router
from app.api.v1 import vehicles as vehicles_router
from app.core.config import settings
from app.core.database import init_db
from app.core.redis import close_redis

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)

REQUEST_COUNT = Counter("http_requests_total", "Total HTTP requests", ["method", "endpoint", "status"])
REQUEST_DURATION = Histogram("http_request_duration_seconds", "HTTP request duration", ["method", "endpoint"])


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Starting AutoDrive Intelligence API")
    await init_db()
    yield
    await close_redis()
    logger.info("Shutdown complete")


app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A simulation-only autonomous driving backend API. "
    "Processes telemetry, road objects, and route data to return driving decisions. "
    "Not for real autonomous vehicles.",
    lifespan=lifespan,
)


@app.middleware("http")
async def request_logging_middleware(request: Request, call_next):
    start = time.time()
    response = await call_next(request)
    duration = time.time() - start

    logger.info(
        "%s %s -> %d (%.3fs)",
        request.method,
        request.url.path,
        response.status_code,
        duration,
    )

    REQUEST_COUNT.labels(method=request.method, endpoint=request.url.path, status=response.status_code).inc()
    REQUEST_DURATION.labels(method=request.method, endpoint=request.url.path).observe(duration)

    return response


app.include_router(telemetry_router.router)
app.include_router(vehicles_router.router)
app.include_router(routes_router.router)
app.include_router(simulation_router.router)


@app.get("/health", tags=["Health"])
async def health():
    return {"status": "healthy", "service": settings.app_name, "version": settings.app_version}


@app.get("/metrics", tags=["Metrics"])
async def metrics():
    return Response(
        content=prometheus_client.generate_latest(),
        media_type="text/plain",
    )


@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.exception("Unhandled exception: %s", exc)
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"},
    )
