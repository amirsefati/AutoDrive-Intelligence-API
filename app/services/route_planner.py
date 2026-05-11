import json
import math
import random
import uuid

from app.schemas.route import RoutePlanRequest, RoutePlanResponse


class RoutePlanner:

    def __init__(self):
        self._avg_speed_kmh = 60.0

    async def plan_route(self, request: RoutePlanRequest) -> RoutePlanResponse:
        distance = self._haversine(
            request.start_lat, request.start_lng,
            request.destination_lat, request.destination_lng,
        )

        duration = (distance / self._avg_speed_kmh) * 60
        if request.avoid_highways:
            duration *= 1.3
            distance *= 1.15
        if request.avoid_tolls:
            duration *= 1.1
            distance *= 1.05

        route_points = self._generate_route_points(
            request.start_lat, request.start_lng,
            request.destination_lat, request.destination_lng,
        )

        return RoutePlanResponse(
            route_id=uuid.uuid4(),
            start_lat=request.start_lat,
            start_lng=request.start_lng,
            destination_lat=request.destination_lat,
            destination_lng=request.destination_lng,
            estimated_distance_km=round(distance, 2),
            estimated_duration_minutes=round(duration, 1),
            route_points=route_points,
            avoid_highways=request.avoid_highways,
            avoid_tolls=request.avoid_tolls,
            status="planned",
        )

    def _haversine(self, lat1: float, lng1: float, lat2: float, lng2: float) -> float:
        R = 6371.0
        phi1, phi2 = math.radians(lat1), math.radians(lat2)
        dphi = math.radians(lat2 - lat1)
        dlambda = math.radians(lng2 - lng1)
        a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
        return R * 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))

    def _generate_route_points(
        self, start_lat: float, start_lng: float,
        dest_lat: float, dest_lng: float,
    ) -> list[dict]:
        points: list[dict] = []
        steps = random.randint(5, 10)
        for i in range(steps + 1):
            fraction = i / steps
            lat = start_lat + (dest_lat - start_lat) * fraction + random.uniform(-0.005, 0.005)
            lng = start_lng + (dest_lng - start_lng) * fraction + random.uniform(-0.005, 0.005)
            points.append({"lat": round(lat, 6), "lng": round(lng, 6)})
        return points
