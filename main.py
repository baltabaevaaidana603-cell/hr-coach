import os
import threading
import asyncio
import logging
import sys
from http.server import BaseHTTPRequestHandler, HTTPServer

from aiogram import Bot, Dispatcher
from aiogram.fsm.storage.memory import MemoryStorage

from bot.config import Settings, get_settings
from bot.handlers import interview, start

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    stream=sys.stdout,
)
logger = logging.getLogger(__name__)

# --- Код веб-сервера для Render ---
class HealthCheckHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b"Bot is alive!")

def run_health_server():
    port = int(os.getenv("PORT", 8080))
    server = HTTPServer(("0.0.0.0", port), HealthCheckHandler)
    server.serve_forever()
# ----------------------------------

async def main() -> None:
    # 1. Запускаем веб-сервер для Render, чтобы бот работал 24/7
    threading.Thread(target=run_health_server, daemon=True).start()
    logger.info("Фоновый веб-сервер для Render запущен...")

    # 2. Ваша оригинальная логика инициализации бота
    settings = get_settings()
    bot = Bot(token="8771249059:AAFC1TUIdgJK26MMv2au2R6jHzbjAq8wJCo")
    dp = Dispatcher(storage=MemoryStorage())
    dp["settings"] = settings
    dp.include_router(start.router)
    dp.include_router(interview.router)

    # 3. Запуск самого бота
    logger.info("HR AI-Screener bot started (provider: %s)", settings.ai_provider)
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())

