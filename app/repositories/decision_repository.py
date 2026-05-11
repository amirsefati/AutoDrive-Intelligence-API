from sqlalchemy.ext.asyncio import AsyncSession

from app.models.decision import DrivingDecision
from app.repositories.base import BaseRepository


class DecisionRepository(BaseRepository[DrivingDecision]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, DrivingDecision)
