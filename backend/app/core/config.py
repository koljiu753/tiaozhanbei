from __future__ import annotations

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )

    # App
    app_name: str = "民族地区教师辅助教学平台"
    environment: str = "development"
    api_v1_prefix: str = "/api/v1"
    log_level: str = "INFO"

    # CORS
    cors_origins: list[str] = Field(default_factory=list)

    @field_validator("cors_origins", mode="before")
    @classmethod
    def _split_cors(cls, v):
        if v is None:
            return []
        if isinstance(v, str):
            return [x.strip() for x in v.split(",") if x.strip()]
        return v

    # Database
    db_host: str = "127.0.0.1"
    db_port: int = 3306
    db_user: str = "root"
    db_password: str = ""
    db_name: str = "minzu_ai_platform"
    database_url: str = ""

    def resolved_database_url(self) -> str:
        # Prefer explicit DATABASE_URL for flexibility.
        if self.database_url.strip():
            return self.database_url.strip()
        return (
            f"mysql+pymysql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}?charset=utf8mb4"
        )

    # JWT (预留字段；原型阶段可不启用，但保留配置)
    jwt_secret_key: str = "CHANGE_ME"
    jwt_expire_minutes: int = 1440

    # AI Provider (预留/可选)
    ai_provider_type: str = "mock"
    dify_base_url: str | None = None
    dify_api_key: str | None = None
    ragflow_base_url: str | None = None


settings = Settings()

