import asyncio
import logging

from aiogram import Bot, Dispatcher
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.types import BotCommand

from bot.config import load_config
from bot.db.storage import Database
from bot.handlers.errors import router as errors_router
from bot.handlers.quick import router as quick_router
from bot.handlers.schedule import router as schedule_router
from bot.handlers.start import router as start_router
from bot.parser.schedule import IstuScheduleParser


async def set_bot_commands(bot: Bot) -> None:
    commands = [
        BotCommand(command="start", description="Главное меню / выбор института"),
        BotCommand(command="today", description="Расписание на сегодня"),
        BotCommand(command="tomorrow", description="Расписание на завтра"),
        BotCommand(command="week", description="Расписание на всю неделю"),
        BotCommand(command="mygroup", description="Моя сохранённая группа"),
        BotCommand(command="help", description="Справка по боту"),
    ]
    await bot.set_my_commands(commands)


async def main() -> None:
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(name)s - %(message)s",
    )

    config = load_config()
    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    db = Database()
    await db.init()

    dp["parser"] = IstuScheduleParser()
    dp["db"] = db
    dp.include_router(errors_router)
    dp.include_router(start_router)
    dp.include_router(quick_router)
    dp.include_router(schedule_router)

    await set_bot_commands(bot)
    logging.info("Бот запущен...")
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())