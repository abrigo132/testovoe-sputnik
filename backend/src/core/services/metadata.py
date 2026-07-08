from pathlib import Path
from sqlalchemy.ext.asyncio import AsyncSession


from src.repositories import FileRepository
from src.core.models import StoredFile


class MetaDataService:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session
        self.file_repo = FileRepository(session)

    async def extract_metadata(self, file_id: str) -> StoredFile:

        file_item = await self.file_repo.get(file_id=file_id)
        if file_item is None:
            return
        file_item.processing_status = "processing"
        reasons: list[str] = []
        extension = Path(file_item.original_name).suffix.lower()
        if extension in {".exe", ".bat", ".cmd", ".sh", ".js"}:
            reasons.append(f"suspicious extension {extension}")
        if file_item.size > 10 * 1024 * 1024:
            reasons.append("file is larger than 10 MB")
        if extension == ".pdf" and file_item.mime_type not in {
            "application/pdf",
            "application/octet-stream",
        }:
            reasons.append("pdf extension does not match mime type")
        file_item.scan_status = "suspicious" if reasons else "clean"
        file_item.scan_details = ", ".join(reasons) if reasons else "no threats found"
        file_item.requires_attention = bool(reasons)
        await self.session.commit()

        return file_item
