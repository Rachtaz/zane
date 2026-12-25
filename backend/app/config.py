from functools import lru_cache
from pathlib import Path
from pydantic import Field
from pydantic_settings import BaseSettings, SettingsConfigDict
# 找项目地址
BACKEND_DIR = Path(__file__).resolve().parents[1]


class Settings(BaseSettings):
    mimo_api_key: str = ""
    database_url: str
    jwt_secret_key: str = Field(min_length=32)
    access_token_minutes: int = 15
    refresh_token_days: int = 7
    upload_dir: str = "uploads"
    max_file_size: int = 20 * 1024 * 1024
    model_config = SettingsConfigDict(env_file=BACKEND_DIR / ".env", extra="ignore")

# 实例化并且只执行一次下次从缓存拿
@lru_cache()
def get_settings() -> Settings:
    return Settings()

settings = get_settings()
UPLOAD_ROOT = (BACKEND_DIR / settings.upload_dir).resolve()
#进config就可以执行
