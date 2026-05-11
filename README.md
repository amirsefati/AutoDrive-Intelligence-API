# AutoDrive Intelligence API

AutoDrive Intelligence API is a FastAPI backend that simulates decision-making for autonomous vehicles. It accepts vehicle telemetry, stores detected road objects, plans mock routes, and returns driving decisions such as `keep_lane`, `slow_down`, `stop`, `emergency_brake`, or `reroute`.

This project is designed for backend exercises, demos, and simulation workflows only. It is not intended for real vehicle control or production autonomous driving systems.

## What the project does

The API models a simple autonomous driving backend pipeline:

1. A vehicle sends telemetry such as speed, heading, battery level, and coordinates.
2. Sensors submit detected road objects like pedestrians, cyclists, cars, traffic lights, or obstacles.
3. A decision engine evaluates the latest vehicle state and hazards.
4. The API returns a driving action with a reason, a risk score, and a recommended speed.
5. Routes can be planned between coordinates using a mocked route planner.
6. Predefined simulation scenarios can generate sample telemetry, objects, and decisions without needing live data.

## Features

- FastAPI application with automatic OpenAPI docs
- Async PostgreSQL access with SQLAlchemy
- Redis caching for the latest telemetry per vehicle
- Rule-based driving decision engine
- Mock route planning with generated path points
- Simulation endpoint for predefined traffic scenarios
- Health and Prometheus metrics endpoints
- Docker and Docker Compose setup

## Tech stack

- Python 3.11+
- FastAPI
- Uvicorn
- SQLAlchemy asyncio
- PostgreSQL
- Redis
- Pydantic
- Prometheus client

## Project structure

```text
app/
  api/v1/          # HTTP endpoints
  core/            # config, database, redis
  models/          # SQLAlchemy models
  repositories/    # database access layer
  schemas/         # request/response models
  services/        # decision engine, simulator, route planner
  tests/           # unit tests
scripts/
  seed_vehicles.py # sample vehicle seeding script
```

## Main API flows

### 1. Telemetry ingestion

`POST /api/v1/telemetry`

Stores incoming telemetry in PostgreSQL and caches the latest state in Redis for quick decision lookup.

### 2. Detected objects

`POST /api/v1/vehicles/{vehicle_id}/objects`

Stores detected road objects for a specific vehicle.

### 3. Driving decision

`GET /api/v1/vehicles/{vehicle_id}/decision`

Builds the latest vehicle state from Redis or the database, loads detected objects, runs the decision engine, and returns a decision.

### 4. Route planning

`POST /api/v1/routes/plan`

Generates a mocked route between two points, including estimated distance, duration, and route points.

### 5. Scenario simulation

`POST /api/v1/simulation/scenario`

Runs one of the built-in scenarios and returns synthetic telemetry, detected objects, and the resulting decision.

## Decision engine behavior

The decision engine is rule-based and currently handles cases such as:

- Low battery triggering a reroute recommendation
- Speed above the configured limit triggering `slow_down`
- Red traffic lights within stopping distance triggering `stop`
- Obstacles very close in front triggering `emergency_brake`
- Pedestrians ahead triggering `slow_down`
- Cyclists on the right triggering `change_lane_left`
- Low-confidence detections triggering human review

Each decision includes:

- `action`
- `reason`
- `risk_score`
- `recommended_speed_kmh`
- `requires_human_review`

## Built-in simulation scenarios

The simulation service supports these scenarios:

- `clear_road`
- `pedestrian_crossing`
- `red_light`
- `obstacle_ahead`
- `highway_fast_vehicle`
- `low_battery`
- `cyclist_on_right`

## Running locally

### Prerequisites

- Python 3.11 or newer
- PostgreSQL
- Redis

### Install dependencies

```bash
pip install -r requirements.txt
```

### Start the API

```bash
make dev
```

This runs:

```bash
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

### Seed sample vehicles

```bash
make seed
```

## Running with Docker

The repository includes:

- `Dockerfile` for the API container
- `docker-compose.yml` for the API, PostgreSQL, and Redis

### Start services

```bash
make docker-up
```

### Stop services

```bash
make docker-down
```

When started with Docker Compose, the API is available at:

- `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- Health: `http://localhost:8000/health`
- Metrics: `http://localhost:8000/metrics`

## Configuration

Application settings are defined in `app/core/config.py` and can be overridden with environment variables or a local `.env` file.

Important settings include:

- `DATABASE_URL`
- `REDIS_URL`
- `APP_NAME`
- `APP_VERSION`
- `DEBUG`
- `SPEED_LIMIT_KMH`
- `PEDESTRIAN_BRAKE_DISTANCE_M`
- `OBSTACLE_EMERGENCY_DISTANCE_M`
- `RED_LIGHT_STOP_DISTANCE_M`
- `BATTERY_REROUTE_THRESHOLD`
- `LOW_CONFIDENCE_THRESHOLD`

Default local values:

- PostgreSQL: `postgresql+asyncpg://autodrive:autodrive@localhost:5432/autodrive`
- Redis: `redis://localhost:6379/0`

## Example requests

### Submit telemetry

```bash
curl -X POST http://localhost:8000/api/v1/telemetry \
  -H "Content-Type: application/json" \
  -d '{
    "vehicle_id": "11111111-1111-1111-1111-111111111111",
    "speed_kmh": 52,
    "steering_angle": 2.5,
    "latitude": 40.7128,
    "longitude": -74.0060,
    "heading": 90,
    "battery_level": 82,
    "brake_status": false
  }'
```

### Submit a detected object

```bash
curl -X POST http://localhost:8000/api/v1/vehicles/11111111-1111-1111-1111-111111111111/objects \
  -H "Content-Type: application/json" \
  -d '{
    "object_type": "pedestrian",
    "distance_meters": 18,
    "relative_position": "front",
    "confidence": 0.92
  }'
```

### Get a driving decision

```bash
curl http://localhost:8000/api/v1/vehicles/11111111-1111-1111-1111-111111111111/decision
```

### Plan a route

```bash
curl -X POST http://localhost:8000/api/v1/routes/plan \
  -H "Content-Type: application/json" \
  -d '{
    "start_lat": 40.7128,
    "start_lng": -74.0060,
    "destination_lat": 40.7580,
    "destination_lng": -73.9855,
    "avoid_highways": false,
    "avoid_tolls": true
  }'
```

### Run a simulation scenario

```bash
curl -X POST http://localhost:8000/api/v1/simulation/scenario \
  -H "Content-Type: application/json" \
  -d '{
    "scenario": "obstacle_ahead"
  }'
```

## Development commands

```bash
make dev       # run local API server
make seed      # seed sample vehicles
make test      # run tests
make lint      # run Ruff checks
make format    # format code with Ruff
make docker-up
make docker-down
```

## Testing

Tests live under `app/tests` and currently cover:

- decision engine rules
- simulator scenario behavior

Run them with:

```bash
make test
```

## Notes and limitations

- Route planning is mocked and does not use a real mapping provider.
- The simulation endpoint does not persist generated scenario data.
- The decision engine is deterministic and rule-based, not ML-based.
- The API is explicitly simulation-only and should not be used for real-world vehicle operations.

## License

Add a project license here if you plan to distribute or open-source the repository.
