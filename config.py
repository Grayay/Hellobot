import os
from pathlib import Path

from dotenv import load_dotenv

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")

SESSION_DIR = BASE_DIR / "session"
SESSION_BASENAME = "sergey_autoreply_session"
SESSION_PATH = str(SESSION_DIR / SESSION_BASENAME)

USERS_FILE = BASE_DIR / "users.json"
LOGS_FILE = BASE_DIR / "logs.csv"


def _require_env(name: str) -> str:
    value = os.environ.get(name)
    if not value:
        raise RuntimeError(f"Missing required environment variable: {name}")
    return value


api_id = int(_require_env("API_ID"))
api_hash = _require_env("API_HASH")

AUTO_REPLY_MESSAGE = """
Привет! Рад знакомству 👋
Я Сергей, cтудент 4 курса НИУ ВШЭ (Экономика и статистика). Интересуюсь аналитикой данных, финансами и tech-проектами.

<b>GitHub:</b> <a href="https://github.com/Grayay">проекты</a>
<b>Резюме:</b> <a href="https://drive.google.com/file/d/1Hg3syFzL3ZSelZRDPja1zMDyiZdemD3O/view?usp=sharing">CV</a>
<b>Модельное портфолио:</b> <a href="https://disk.360.yandex.ru/d/IxarpcIpA8JV7w">фото</a>
<b>Tg-канал:</b> @gray_comedian — здесь опубликую все стажировки и возможности. 

Буду рад пообщаться или обсудить проекты
"""
