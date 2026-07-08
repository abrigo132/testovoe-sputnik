from celery import Celery

from src.core import settings

REDIS_URL = settings.redis.celery_broker_url

celery_app = Celery(
    "file_tasks",
    broker=REDIS_URL,
    backend=REDIS_URL,
)

celery_app.autodiscover_tasks(["src.tasks"])
