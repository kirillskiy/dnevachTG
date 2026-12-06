import asyncio
import logging
from datetime import datetime, timedelta

from aiogram import Bot

from bot.db.storage import Database
from bot.parser.schedule import IstuScheduleParser
from bot.utils.dates import IRKUTSK_TZ, get_day_schedule
from bot.utils.formatter import format_day

logger = logging.getLogger(__name__)


async def send_daily_notifications(
    bot: Bot,
    parser: IstuScheduleParser,
    db: Database,
) -> None:
    subscribers = await db.get_subscribed_users()
    if not subscribers:
        return

    logger.info("Запуск утренней рассылки для %d пользователей", len(subscribers))
    for user in subscribers:
        try:
            schedule = await parser.get_schedule(user["group_id"], force_refresh=True)
            weekday_name, day = get_day_schedule(schedule, offset_days=0)

            header = f"☀️ <b>Доброе утро! Расписание на сегодня ({schedule.group_name})</b>\n"
            if day is None or not day.lessons:
                text = f"{header}\n📅 <b>{weekday_name}</b>\n  <i>Сегодня пар нет 🎉</i>"
            else:
                text = f"{header}\n{format_day(day)}"

            await bot.send_message(chat_id=user["user_id"], text=text)
        except Exception as exc:
            logger.warning(
                "Не удалось отправить рассылку пользователю %s: %s",
                user["user_id"],
                exc,
            )


async def daily_notification_loop(
    bot: Bot,
    parser: IstuScheduleParser,
    db: Database,
    hour: int = 7,
    minute: int = 0,
) -> None:
    while True:
        now = datetime.now(IRKUTSK_TZ)
        target = now.replace(hour=hour, minute=minute, second=0, microsecond=0)
        if now >= target:
            target += timedelta(days=1)

        wait_seconds = (target - now).total_seconds()
        logger.info(
            "Следующая утренняя рассылка запланирована на %s (через %.0f сек)",
            target.strftime("%d.%m.%Y %H:%M"),
            wait_seconds,
        )
        await asyncio.sleep(wait_seconds)
        await send_daily_notifications(bot, parser, db)