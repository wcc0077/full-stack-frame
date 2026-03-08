from pydantic_settings import BaseSettings
from typing import List
import json


class Settings(BaseSettings):
    # 应用配置
    APP_NAME: str = "FastAPI App"
    APP_ENV: str = "development"
    DEBUG: bool = True
    SECRET_KEY: str = "your-super-secret-key-change-in-production"

    # 数据库配置
    DATABASE_URL: str = "postgresql+asyncpg://app_user:app_password@localhost:5432/app_db"

    # Redis 配置
    REDIS_URL: str = "redis://localhost:6379/0"

    # CORS 配置
    CORS_ORIGINS: str = '["http://localhost:5173","http://localhost:5174","http://localhost:5175","http://localhost:3000"]'

    @property
    def cors_origins_list(self) -> List[str]:
        return json.loads(self.CORS_ORIGINS)

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()