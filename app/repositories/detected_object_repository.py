from sqlalchemy.ext.asyncio import AsyncSession

from app.models.detected_object import DetectedObject
from app.repositories.base import BaseRepository


class DetectedObjectRepository(BaseRepository[DetectedObject]):
    def __init__(self, session: AsyncSession):
        super().__init__(session, DetectedObject)
