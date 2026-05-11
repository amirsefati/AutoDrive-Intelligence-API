.PHONY: dev seed test lint format docker-up docker-down

dev:
	uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

seed:
	python scripts/seed_vehicles.py

test:
	pytest -v

lint:
	ruff check .

format:
	ruff format .

docker-up:
	docker compose up --build -d

docker-down:
	docker compose down
