# [COMMIT 32] Расширенная конфигурация приложения из переменных окружения
import os
from dataclasses import dataclass
from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Config:
    bot_token: str
    db_path: str = "bot_data.db"
    cache_ttl: int = 600
    log_level: str = "INFO"
    base_url: str = "https://www.istu.edu/raspisanie"


def load_config() -> Config:
    token = os.getenv("BOT_TOKEN")
    if not token:
        raise ValueError("Переменная окружения BOT_TOKEN не задана в файле .env")

    return Config(
        bot_token=token,
        db_path=os.getenv("DB_PATH", "bot_data.db"),
        cache_ttl=int(os.getenv("CACHE_TTL", "600")),
        log_level=os.getenv("LOG_LEVEL", "INFO"),
    )