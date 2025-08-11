from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl
from typing import List

class Settings(BaseSettings):
    POSTGRES_USER: str
    POSTGRES_PASSWORD: str
    POSTGRES_DB: str
    POSTGRES_HOST: str = "postgres"
    POSTGRES_PORT: int = 5432

    JWT_SECRET: str
    JWT_EXPIRE_DAYS: int = 30

    STORAGE_DIR: str = "/data/files"
    MAX_TEST_FILE_MB: int = 3
    TEST_FILE_TTL_DAYS: int = 3

    PLAN_LITE_MAX_MB: int = 10
    PLAN_PRO_MAX_MB: int = 100

    PRICE_MONTH_LITE: int = 39
    PRICE_YEAR_LITE: int = 290
    PRICE_MONTH_PRO: int = 78
    PRICE_YEAR_PRO: int = 580

    PUBLIC_APP_DOMAIN: str
    PUBLIC_LANDING_DOMAIN: str
    PUBLIC_SHORT_DOMAIN: str
    CORS_ALLOW_ORIGINS: List[str] = []

    YOOKASSA_SHOP_ID: str
    YOOKASSA_SECRET_KEY: str
    YOOKASSA_RETURN_URL: str
    YOOKASSA_WEBHOOK_SECRET: str

    CRON_INTERNAL_TOKEN: str

    class Config:
        env_file = ".env"

settings = Settings()
