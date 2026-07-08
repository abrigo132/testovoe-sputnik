import asyncio
from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker

from src.core.celery_app import celery_app
from src.core.services import ScanService
from src.core import settings


@celery_app.task(name="scan_file_for_threats")
def scan_file_for_threats(file_id: str) -> str:
    """Сканирует файл."""

    async def _run():
        engine = create_async_engine(settings.db.url)
        session_maker = async_sessionmaker(engine, expire_on_commit=False)

        async with session_maker() as session:
            service = ScanService(session=session)
            await service.scan_file(file_id)

        await engine.dispose()
        return file_id

    return asyncio.run(_run())
