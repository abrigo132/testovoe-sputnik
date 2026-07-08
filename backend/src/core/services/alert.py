from sqlalchemy.ext.asyncio import AsyncSession

from src.core.models import Alert
from src.repositories import FileRepository
from src.repositories import AlertRepository


class AlertService:
    """Сервис для создания алертов."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.file_repo = FileRepository(session)
        self.alert_repo = AlertRepository(session)

    async def create_alert_for_file(self, file_id: str) -> Alert:
        """Создаёт алерт на основе статуса обработки файла."""
        file_item = await self.file_repo.get(file_id)
        if not file_item:
            raise ValueError(f"File {file_id} not found")

        if file_item.processing_status == "failed":
            alert = Alert(
                file_id=file_id, level="critical", message="File processing failed"
            )
        elif file_item.requires_attention:
            alert = Alert(
                file_id=file_id,
                level="warning",
                message=f"File requires attention: {file_item.scan_details}",
            )
        else:
            alert = Alert(
                file_id=file_id, level="info", message="File processed successfully"
            )

        await self.alert_repo.create(alert)
        await self.session.commit()
        return alert
