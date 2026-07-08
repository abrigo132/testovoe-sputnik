from fastapi import APIRouter

from src.core import settings
from .v1 import router as v1_router

router = APIRouter(prefix=settings.api.prefix)

router.include_router(router=v1_router)
