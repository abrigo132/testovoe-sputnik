from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, delete
from typing import Sequence

from src.core.models import StoredFile, Alert


class FileRepository:

    def __init__(self, session: AsyncSession):
        self.session = session

    async def get_list(self) -> Sequence[StoredFile]:
        result = await self.session.execute(
            select(StoredFile).order_by(StoredFile.created_at.desc())
        )
        return result.scalars().all()

    async def get(self, file_id: str) -> StoredFile | None:
        stmt = select(StoredFile).where(StoredFile.id == file_id)
        result = await self.session.execute(stmt)
        return result.scalars().one_or_none()

    async def create(self, file: StoredFile) -> StoredFile:
        self.session.add(file)
        await self.session.flush([file])
        return file

    async def delete(self, file: StoredFile) -> None:
        await self.session.delete(file)
