# Hello_bot (Telethon userbot)

Автоответ в личных сообщениях Telegram.

## Требования

- Python 3.10+
- Ubuntu Linux (или другая ОС с Python)

## Установка

```bash
cd Hello_bot
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

Скопируйте переменные окружения и заполните `API_ID` / `API_HASH` (с [my.telegram.org](https://my.telegram.org)):

```bash
cp .env.example .env
nano .env
```

Первый вход (QR) при необходимости:

```bash
python qr_login.py
```

Сессия сохраняется в каталоге `session/` рядом с проектом.

## Запуск бота

```bash
python app.py
```

Клиент подключается, после установки связи бот работает до остановки (Ctrl+C). При обрыве соединения выполняется повторная попытка.
