import logging
import aiohttp
from aiogram import Router
from aiogram.types import ErrorEvent

logger = logging.getLogger(__name__)
router = Router()


@router.errors()
async def global_error_handler(event: ErrorEvent) -> bool:
    exc = event.exception
    logger.exception("Ошибка при обработке обновления: %s", exc)

    if isinstance(exc, (aiohttp.ClientError, TimeoutError)):
        text = "⚠️ Сайт расписания ИРНИТУ временно не отвечает. Попробуй через минуту."
    else:
        text = "⚠️ Произошла внутренняя ошибка. Попробуй повторить действие."

    update = event.update
    if update.callback_query:
        await update.callback_query.answer(text, show_alert=True)
    elif update.message:
        await update.message.answer(text)

    return True