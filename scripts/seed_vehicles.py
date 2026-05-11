#!/usr/bin/env python3
"""Seed script: inserts sample vehicles into the database."""

import asyncio

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.database import async_session_factory, init_db
from app.models.vehicle import Vehicle


SAMPLE_VEHICLES = [
    {"name": "AutoDrive-01", "model": "Luxury Sedan", "license_plate": "AD-001"},
    {"name": "AutoDrive-02", "model": "Electric SUV", "license_plate": "AD-002"},
    {"name": "AutoDrive-03", "model": "Compact Hatchback", "license_plate": "AD-003"},
    {"name": "AutoDrive-04", "model": "Sports Coupe", "license_plate": "AD-004"},
    {"name": "AutoDrive-05", "model": "Autonomous Shuttle", "license_plate": "AD-005"},
]


async def seed():
    await init_db()
    async with async_session_factory() as session:
        for data in SAMPLE_VEHICLES:
            vehicle = Vehicle(**data)
            session.add(vehicle)
        await session.commit()
        print(f"Seeded {len(SAMPLE_VEHICLES)} vehicles.")


if __name__ == "__main__":
    asyncio.run(seed())
