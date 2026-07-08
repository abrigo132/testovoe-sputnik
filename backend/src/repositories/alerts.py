from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import Sequence

from src.core.models import Alert


class AlertRepository:
    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(self) -> Sequence[Alert]:
        result = await self.session.execute(
            select(Alert).order_by(Alert.created_at.desc())
        )
        return result.scalars().all()

    async def create(self, alert: Alert) -> Alert:
        self.session.add(alert)
        await self.session.flush([alert])
        return alert

    async def delete_by_file_id(self, file_id: str) -> None:
        stmt = delete(Alert).where(Alert.file_id == file_id)
        await self.session.execute(stmt)
