"""
Single entry point: Telegram userbot (auto-reply). Run: python app.py
"""

import csv
import json
import logging
import time
from datetime import datetime

from telethon import TelegramClient, events

from config import (
    AUTO_REPLY_MESSAGE,
    LOGS_FILE,
    SESSION_DIR,
    SESSION_PATH,
    USERS_FILE,
    api_hash,
    api_id,
)

logger = logging.getLogger(__name__)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)


def load_known_users():
    if not USERS_FILE.exists():
        return set()
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            return set(data)
    except Exception:
        logger.exception("failed to load users file")
        return set()


def save_known_users(users_set):
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(list(users_set), f, ensure_ascii=False, indent=2)


def ensure_logs_file():
    file_exists = LOGS_FILE.exists()
    is_empty = (not file_exists) or LOGS_FILE.stat().st_size == 0
    if is_empty:
        with open(LOGS_FILE, "w", newline="", encoding="utf-8") as f:
            writer = csv.writer(f)
            writer.writerow([
                "timestamp",
                "user_id",
                "username",
                "first_name",
                "last_name",
                "phone",
                "message_text",
            ])


def log_new_user(sender, message_text):
    with open(LOGS_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            datetime.now().isoformat(timespec="seconds"),
            getattr(sender, "id", ""),
            getattr(sender, "username", "") or "",
            getattr(sender, "first_name", "") or "",
            getattr(sender, "last_name", "") or "",
            getattr(sender, "phone", "") or "",
            message_text.replace("\n", " ").strip() if message_text else "",
        ])


known_users = load_known_users()
ensure_logs_file()

client = TelegramClient(
    SESSION_PATH,
    api_id,
    api_hash,
    connection_retries=5,
    retry_delay=5,
    auto_reconnect=True,
    request_retries=5,
)


@client.on(events.NewMessage(incoming=True))
async def handler(event):
    if event.is_group or event.is_channel:
        return

    sender = await event.get_sender()
    if sender is None:
        return

    user_id = sender.id
    incoming_text = event.raw_text or ""

    if user_id in known_users:
        return

    messages = await client.get_messages(sender.id, limit=2)

    if len(messages) > 1:
        known_users.add(user_id)
        save_known_users(known_users)
        logger.info("skip_old_chat user=%s", sender.username or sender.id)
        return

    log_new_user(sender, incoming_text)

    try:
        await event.reply(AUTO_REPLY_MESSAGE, parse_mode="html")
    except Exception:
        logger.exception("auto_reply failed user=%s", getattr(sender, "id", ""))
        return

    known_users.add(user_id)
    save_known_users(known_users)
    logger.info("auto_replied user=%s", sender.username or sender.id)


def run_forever():
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    logger.info("startup session_dir=%s", SESSION_DIR)
    while True:
        try:
            client.start()
            logger.info("connection established")
            client.run_until_disconnected()
            logger.warning("disconnected; reconnecting")
        except KeyboardInterrupt:
            logger.info("shutdown requested")
            break
        except Exception:
            logger.exception("connection error; retry in 10s")
            time.sleep(10)


if __name__ == "__main__":
    run_forever()
