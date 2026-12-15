from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    APP_NAME: str = "HPMS — HR & Payroll Management System"
    APP_ENV: str = "development"
    API_V1_PREFIX: str = "/api/v1"

    DATABASE_URL: str = "postgresql+asyncpg://hpms:hpms_secret@postgres:5432/hpms"
    SYNC_DATABASE_URL: str = "postgresql://hpms:hpms_secret@postgres:5432/hpms"
    REDIS_URL: str = "redis://redis:6379/0"

    JWT_SECRET: str = "hpms-enterprise-jwt-secret-change-in-prod-2026"
    JWT_ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 30
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    # Fernet-compatible base64 32-byte key for NFR-SEC-010 field-level encryption (bank & ID numbers)
    FIELD_ENCRYPTION_KEY: str = "m4z6q8Y0w2E4r6T8y0U2i4O6p8A0s2D4f6G8h0J2k4M="

    MINIO_ENDPOINT: str = "http://minio:9000"
    MINIO_PUBLIC_ENDPOINT: str = "http://localhost:9000"
    MINIO_ACCESS_KEY: str = "hpmsadmin"
    MINIO_SECRET_KEY: str = "hpmsadmin123"
    MINIO_BUCKET: str = "hpms-documents"
    MINIO_REGION: str = "us-east-1"

    BACKUP_DIR: str = "/backups"
    LOCAL_STORAGE_DIR: str = "/tmp/hpms_storage"
    TIMEZONE: str = "Asia/Phnom_Penh"
    DEFAULT_EXCHANGE_RATE_KHR: int = 4100

    LOCKOUT_MAX_ATTEMPTS: int = 5
    LOCKOUT_MINUTES: int = 15
    REDUCED_SOD_MODE: bool = False

    CORS_ORIGINS: list[str] = [
        "http://localhost:3000",
        "http://localhost:3001",
        "http://localhost:8080",
        "http://localhost:8081",
    ]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()
