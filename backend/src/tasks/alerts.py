from sqlalchemy.ext.asyncio import create_async_engine, async_sessionmaker
import asyncio

from src.core.celery_app import celery_app
from src.core.services import AlertService
from src.tasks.base import async_to_sync
from src.core import settings


@celery_app.task(name="send_file_alert")
def send_file_alert(file_id: str) -> None:
    """Создаёт алерт."""

    async def _run():
        engine = create_async_engine(settings.db.url)
        session_maker = async_sessionmaker(engine, expire_on_commit=False)

        async with session_maker() as session:
            service = AlertService(session=session)
            await service.create_alert_for_file(file_id)

        await engine.dispose()

    asyncio.run(_run())
