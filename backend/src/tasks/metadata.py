from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
import asyncio

from src.core.celery_app import celery_app
from src.core.services import MetaDataService
from src.core import settings


@celery_app.task(name="extract_file_metadata")
def extract_file_metadata(file_id: str) -> str:
    """Извлекает метаданные."""

    async def _run():
        engine = create_async_engine(settings.db.url)
        session_maker = async_sessionmaker(engine, expire_on_commit=False)

        async with session_maker() as session:
            service = MetaDataService(session=session)
            file_item = await service.extract_metadata(file_id)

            if file_item.processing_status == "failed":
                raise Exception("File not found on disk")

        await engine.dispose()
        return file_id

    return asyncio.run(_run())
