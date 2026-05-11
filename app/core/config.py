from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    app_name: str = "AutoDrive Intelligence API"
    app_version: str = "1.0.0"
    debug: bool = False

    database_url: str = "postgresql+asyncpg://autodrive:autodrive@localhost:5432/autodrive"
    redis_url: str = "redis://localhost:6379/0"

    speed_limit_kmh: float = 120.0
    pedestrian_brake_distance_m: float = 20.0
    obstacle_emergency_distance_m: float = 10.0
    red_light_stop_distance_m: float = 30.0
    battery_reroute_threshold: float = 15.0
    low_confidence_threshold: float = 0.7

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
