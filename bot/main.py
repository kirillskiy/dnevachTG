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
from bot.parser.cache import TTLCache
from bot.parser.schedule import IstuScheduleParser
from bot.utils.logger import setup_logging
from bot.utils.scheduler import daily_notification_loop


async def set_bot_commands(bot: Bot) -> None:
    commands = [
        BotCommand(command="start", description="Главное меню / выбор института"),
        BotCommand(command="today", description="Расписание на сегодня"),
        BotCommand(command="tomorrow", description="Расписание на завтра"),
        BotCommand(command="week", description="Расписание на всю неделю"),
        BotCommand(command="notify", description="Вкл/выкл уведомления в 07:00"),
        BotCommand(command="find", description="Поиск группы по названию"),
        BotCommand(command="mygroup", description="Моя сохранённая группа"),
        BotCommand(command="help", description="Справка по боту"),
    ]
    await bot.set_my_commands(commands)


async def main() -> None:
    config = load_config()
    setup_logging(level=config.log_level)

    bot = Bot(
        token=config.bot_token,
        default=DefaultBotProperties(parse_mode=ParseMode.HTML),
    )
    dp = Dispatcher()

    db = Database(db_path=config.db_path)
    await db.init()

    cache = TTLCache(default_ttl=config.cache_ttl)
    parser = IstuScheduleParser(cache=cache)
    dp["parser"] = parser
    dp["db"] = db

    dp.include_router(errors_router)
    dp.include_router(start_router)
    dp.include_router(quick_router)
    dp.include_router(schedule_router)

    await set_bot_commands(bot)
    scheduler_task = asyncio.create_task(daily_notification_loop(bot, parser, db))

    logging.info("Бот запущен...")
    try:
        await bot.delete_webhook(drop_pending_updates=True)
        await dp.start_polling(bot)
    finally:
        scheduler_task.cancel()


if __name__ == "__main__":
    asyncio.run(main())