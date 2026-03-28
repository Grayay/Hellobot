import asyncio
import logging

import qrcode
from telethon import TelegramClient
from telethon.errors import SessionPasswordNeededError

from config import SESSION_DIR, SESSION_PATH, api_hash, api_id

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S",
)
logger = logging.getLogger(__name__)


async def main():
    SESSION_DIR.mkdir(parents=True, exist_ok=True)
    client = TelegramClient(
        SESSION_PATH,
        api_id,
        api_hash,
        connection_retries=5,
        retry_delay=5,
        auto_reconnect=True,
    )
    await client.connect()

    if await client.is_user_authorized():
        logger.info("already authorized")
        me = await client.get_me()
        logger.info("logged in as %s (@%s)", me.first_name, me.username)
        await client.disconnect()
        return

    qr_login = await client.qr_login()
    img = qrcode.make(qr_login.url)
    img.save("telegram_qr_login.png")

    logger.info("qr saved to telegram_qr_login.png — scan with Telegram app")
    try:
        user = await qr_login.wait()
        logger.info("authorization ok: %s (@%s)", user.first_name, user.username)
    except SessionPasswordNeededError:
        password = input("2FA password: ")
        user = await client.sign_in(password=password)
        logger.info("authorization ok (2fa): %s (@%s)", user.first_name, user.username)
    finally:
        await client.disconnect()


if __name__ == "__main__":
    asyncio.run(main())
