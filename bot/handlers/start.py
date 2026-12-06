from aiogram import Router
from aiogram.filters import CommandStart
from aiogram.types import Message

from bot.db.storage import Database
from bot.keyboards.inline import institutes_keyboard
from bot.keyboards.reply import main_reply_keyboard
from bot.parser.schedule import IstuScheduleParser

router = Router()


@router.message(CommandStart())
async def cmd_start(
    message: Message,
    parser: IstuScheduleParser,
    db: Database,
) -> None:
    user_name = message.from_user.first_name if message.from_user else "студент"
    user_group = await db.get_user_group(message.from_user.id) if message.from_user else None

    if user_group:
        await message.answer(
            f"С возвращением, {user_name}! 👋\n"
            f"Твоя сохранённая группа: <b>{user_group['group_name']}</b>.\n\n"
            "Пользуйся кнопками внизу для быстрого просмотра расписания.",
            reply_markup=main_reply_keyboard(),
        )
        return

    institutes = await parser.get_institutes()
    await message.answer(
        f"Привет, {user_name}! 👋\n"
        "Я бот с расписанием занятий ИРНИТУ.",
        reply_markup=main_reply_keyboard(),
    )
    await message.answer(
        "🏫 Выбери институт:",
        reply_markup=institutes_keyboard(institutes),
    )