from fastapi import APIRouter, Depends, Form, UploadFile, File
from fastapi.responses import FileResponse
from typing import Annotated
from celery import chain

from src.core import settings
from src.core.schemas import FileItem, FileUpdate
from src.core.services import FileService
from src.core.dependecies import get_file_service
from src.tasks import (
    scan_file_for_threats,
    send_file_alert,
    extract_file_metadata,
)

router = APIRouter(prefix=settings.api.v1.files, tags=["Files"])


@router.get("", response_model=list[FileItem])
async def list_files_view(
    service: Annotated[FileService, Depends(get_file_service)],
):
    return await service.list_files()


@router.post("", response_model=FileItem, status_code=201)
async def create_file_view(
    service: Annotated[FileService, Depends(get_file_service)],
    title: str = Form(...),
    file: UploadFile = File(...),
):
    file_item = await service.create_file(title=title, upload_file=file)
    workflow = chain(
        scan_file_for_threats.si(file_id=file_item.id),
        extract_file_metadata.si(file_id=file_item.id),
        send_file_alert.si(file_id=file_item.id),
    )
    workflow()
    return file_item


@router.get("/{file_id}", response_model=FileItem)
async def get_file_view(
    file_id: str,
    service: Annotated[FileService, Depends(get_file_service)],
):
    return await service.get_file(file_id=file_id)


@router.patch("/{file_id}", response_model=FileItem)
async def update_file_view(
    file_id: str,
    payload: FileUpdate,
    service: Annotated[FileService, Depends(get_file_service)],
):
    return await service.update_file(file_id=file_id, title=payload.title)


@router.get("/{file_id}/download")
async def download_file(
    file_id: str,
    service: Annotated[FileService, Depends(get_file_service)],
):

    file_item, stored_path = await service.get_file_path(file_id=file_id)
    return FileResponse(
        path=stored_path,
        media_type=file_item.mime_type,
        filename=file_item.original_name,
    )


@router.delete("/{file_id}", status_code=204)
async def delete_file_view(
    file_id: str,
    service: Annotated[FileService, Depends(get_file_service)],
):
    await service.delete_file(file_id=file_id)
