from aiogram import Dispatcher, Bot
import asyncio
import logging
import os
from dotenv import load_dotenv
from aiogram.fsm.storage.memory import MemoryStorage

from src.handlers import router_main

load_dotenv()

token_my = os.getenv("BOT_TOKEN")


async def main():
    bot = Bot(token=token_my)
    dp = Dispatcher(storage=MemoryStorage())
    dp.include_router(router=router_main)
    await dp.start_polling(bot)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    asyncio.run(main())
