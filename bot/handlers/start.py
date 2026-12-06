from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.keyboards.inline import institutes_keyboard
from bot.parser.schedule import IstuScheduleParser

router = Router()


@router.message(CommandStart())
async def cmd_start(message: Message, parser: IstuScheduleParser) -> None:
    user_name = message.from_user.first_name if message.from_user else "студент"
    institutes = await parser.get_institutes()
    await message.answer(
        f"Привет, {user_name}! 👋\n"
        "Я бот с расписанием занятий ИРНИТУ.\n\n"
        "🏫 Выбери институт:",
        reply_markup=institutes_keyboard(institutes),
    )