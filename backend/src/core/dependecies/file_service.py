from fastapi import Depends
from typing import Annotated
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.services import FileService
from src.core import db_helper


async def get_file_service(
    session: Annotated[AsyncSession, Depends(db_helper.session_getter)],
) -> FileService:
    return FileService(db_session=session)
