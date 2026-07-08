from fastapi import APIRouter

from src.core import settings
from .alerts import router as alerts_router
from .files import router as files_router

router = APIRouter(prefix=settings.api.v1.prefix)

router.include_router(router=alerts_router)
router.include_router(router=files_router)
