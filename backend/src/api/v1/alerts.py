from fastapi import APIRouter, Depends
from typing import Annotated

from src.core import settings
from src.core.schemas import AlertItem
from src.core.services import FileService
from src.core.dependecies import get_file_service

router = APIRouter(prefix=settings.api.v1.alerts, tags=["Alerts"])


@router.get("", response_model=list[AlertItem])
async def list_alerts_view(
    service: Annotated[FileService, Depends(get_file_service)],
):
    return await service.list_alerts()
