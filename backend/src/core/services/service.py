import mimetypes
from pathlib import Path
from uuid import uuid4

from fastapi import HTTPException, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.core.models import Alert, StoredFile
from src.repositories import AlertRepository, FileRepository
from src.core import settings


STORAGE_DIR = Path(settings.storage.path)
STORAGE_DIR.mkdir(parents=True, exist_ok=True)


class FileService:

    def __init__(self, db_session: AsyncSession):
        self.db_session = db_session
        self.file_repo = FileRepository(db_session)
        self.alert_repo = AlertRepository(db_session)

    async def list_files(self) -> list[StoredFile]:
        files = await self.file_repo.get_list()
        return list(files)

    async def list_alerts(self) -> list[Alert]:
        alerts = await self.alert_repo.get_list()
        return list(alerts)

    async def get_file(self, file_id: str) -> StoredFile:

        file_item = await self.file_repo.get(file_id=file_id)
        if file_item is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="File not found"
            )
        return file_item

    async def create_file(self, title: str, upload_file: UploadFile) -> StoredFile:
        content = await upload_file.read()
        if not content:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST, detail="File is empty"
            )

        file_id = str(uuid4())
        suffix = Path(upload_file.filename or "").suffix
        stored_name = f"{file_id}{suffix}"
        stored_path = STORAGE_DIR / stored_name

        file_item = StoredFile(
            id=file_id,
            title=title,
            original_name=upload_file.filename or stored_name,
            stored_name=stored_name,
            mime_type=upload_file.content_type
            or mimetypes.guess_type(stored_name)[0]
            or "application/octet-stream",
            size=len(content),
            processing_status="uploaded",
        )

        await self.file_repo.create(file_item)
        await self.db_session.commit()

        try:
            stored_path.write_bytes(content)
        except Exception:
            await self.file_repo.delete(file_item)
            await self.db_session.commit()
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="Failed to save file to disk",
            )

        return file_item

    async def update_file(self, file_id: str, title: str) -> StoredFile:
        file_item = await self.file_repo.get(file_id=file_id)
        if file_item is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="File not found"
            )
        file_item.title = title
        await self.db_session.commit()
        await self.db_session.refresh(file_item)
        return file_item

    async def delete_file(self, file_id: str) -> None:
        file_item = await self.file_repo.get(file_id=file_id)
        if file_item is None:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="File not found"
            )
        stored_path = STORAGE_DIR / file_item.stored_name
        await self.alert_repo.delete_by_file_id(file_id=file_id)
        await self.file_repo.delete(file_item)
        await self.db_session.commit()

        if stored_path.exists():
            stored_path.unlink()

    async def get_file_path(self, file_id: str) -> tuple[StoredFile, Path]:
        file_item = await self.get_file(file_id)
        stored_path = STORAGE_DIR / file_item.stored_name

        if not stored_path.exists():
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND, detail="Stored file not found"
            )
        return file_item, stored_path

    async def create_alert(self, file_id: str, level: str, message: str) -> Alert:
        alert = Alert(file_id=file_id, level=level, message=message)
        await self.alert_repo.create(alert=alert)
        await self.db_session.commit()
        return alert
