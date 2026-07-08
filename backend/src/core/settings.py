from encodings.latin_1 import StreamConverter

from pydantic import BaseModel, PostgresDsn, RedisDsn
from pydantic_settings import BaseSettings, SettingsConfigDict
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent


class Db(BaseModel):
    url: str

    echo: bool = False
    echo_pool: bool = False
    pool_size: int = 30
    max_overflow: int = 10


class ApiV1Prefix(BaseModel):
    prefix: str = "/v1"
    files: str = "/files"
    alerts: str = "/alerts"


class ApiPrefix(BaseModel):
    prefix: str = "/api"
    v1: ApiV1Prefix = ApiV1Prefix()


class Redis(BaseModel):
    celery_broker_url: str


class Storage(BaseModel):
    path: str


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=BASE_DIR / ".env.dev",
        env_nested_delimiter="__",
        env_prefix="APP_CONFIG__",
        case_sensitive=False,
    )
    db: Db
    redis: Redis
    api: ApiPrefix = ApiPrefix()
    storage: Storage


settings = Settings()
