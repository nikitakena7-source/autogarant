import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic_settings import BaseSettings
from pydantic import AnyHttpUrl, PositiveInt, field_validator

BASE_DIR = Path(__file__).resolve().parent.parent.parent
load_dotenv(dotenv_path=BASE_DIR / ".env")

class Settings(BaseSettings):
    BOT_TOKEN: str = os.getenv("BOT_TOKEN", "123:test")
    ADMIN_IDS: str = os.getenv("ADMIN_IDS", "123456789")
    DATABASE_URL: str = os.getenv("DATABASE_URL", "postgresql+asyncpg://user:pass@localhost:5432/autogarant")
    TELEGRAM_API_URL: str = "https://api.telegram.org"
    HOST: str = "0.0.0.0"
    PORT: PositiveInt = 8000

    admin_ids_list: list[int] = []

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.admin_ids_list = [int(i.strip()) for i in self.ADMIN_IDS.split(",") if i.strip()]

settings = Settings()
