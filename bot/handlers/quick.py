from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.db.storage import Database
from bot.keyboards.callbacks import GroupCallback
from bot.keyboards.inline import institutes_keyboard
from bot.parser.schedule import IstuScheduleParser
from bot.utils.dates import get_day_schedule
from bot.utils.formatter import format_day, format_week_schedule, split_message

router = Router()


async def _send_day_schedule(
    message: Message,
    parser: IstuScheduleParser,
    db: Database,
    offset_days: int,
    label: str,
) -> None:
    if not message.from_user:
        return

    user_group = await db.get_user_group(message.from_user.id)
    if not user_group:
        await message.answer(
            "У тебя ещё не сохранена группа.\n"
            "Нажми «🏫 Сменить группу», выбери свою группу и нажми «⭐ Моя группа»."
        )
        return

    schedule = await parser.get_schedule(user_group["group_id"])
    weekday_name, day = get_day_schedule(schedule, offset_days=offset_days)

    header = f"🎓 <b>Группа {schedule.group_name}</b> ({label})\n"
    if day is None:
        await message.answer(f"{header}\n📅 <b>{weekday_name}</b>\n  <i>Пар нет 🎉</i>")
        return

    await message.answer(f"{header}\n{format_day(day)}")


@router.message(Command("today"))
@router.message(F.text == "📅 Сегодня")
async def cmd_today(
    message: Message,
    parser: IstuScheduleParser,
    db: Database,
) -> None:
    await _send_day_schedule(message, parser, db, offset_days=0, label="сегодня")


@router.message(Command("tomorrow"))
@router.message(F.text == "📆 Завтра")
async def cmd_tomorrow(
    message: Message,
    parser: IstuScheduleParser,
    db: Database,
) -> None:
    await _send_day_schedule(message, parser, db, offset_days=1, label="завтра")


@router.message(Command("week"))
@router.message(F.text == "🗓 Вся неделя")
async def cmd_week(
    message: Message,
    parser: IstuScheduleParser,
    db: Database,
) -> None:
    if not message.from_user:
        return

    user_group = await db.get_user_group(message.from_user.id)
    if not user_group:
        await message.answer(
            "У тебя ещё не сохранена группа.\n"
            "Нажми «🏫 Сменить группу», выбери свою группу и нажми «⭐ Моя группа»."
        )
        return

    schedule = await parser.get_schedule(user_group["group_id"])
    text = format_week_schedule(schedule)
    for chunk in split_message(text):
        await message.answer(chunk)


@router.message(Command("notify"))
@router.message(F.text == "🔔 Уведомления (7:00)")
async def cmd_toggle_notify(
    message: Message,
    db: Database,
) -> None:
    if not message.from_user:
        return

    new_state = await db.toggle_notifications(message.from_user.id)
    if new_state is None:
        await message.answer(
            "Сначала сохрани свою группу.\n"
            "Нажми «🏫 Сменить группу», выбери группу и нажми «⭐ Моя группа»."
        )
        return

    if new_state:
        await message.answer(
            "🔔 <b>Уведомления включены!</b>\n"
            "Каждый день в <b>07:00</b> (по Иркутску) я буду присылать расписание на сегодня."
        )
    else:
        await message.answer(
            "🔕 <b>Уведомления выключены.</b>\n"
            "Чтобы снова включить рассылку, нажми на кнопку ещё раз."
        )


@router.message(Command("find"))
async def cmd_find(
    message: Message,
    command: CommandObject,
    parser: IstuScheduleParser,
) -> None:
    query = (command.args or "").strip()
    if len(query) < 2:
        await message.answer(
            "🔎 Укажи название или часть названия группы.\n"
            "Пример: <code>/find АСУб-26</code>"
        )
        return

    wait_msg = await message.answer("🔎 Ищу группы...")
    results = await parser.find_groups(query)

    if not results:
        await wait_msg.edit_text(f"По запросу <b>{query}</b> ничего не найдено.")
        return

    builder = InlineKeyboardBuilder()
    for inst_id, course_idx, group in results:
        builder.button(
            text=group.name,
            callback_data=GroupCallback(
                inst_id=inst_id,
                course_idx=course_idx,
                group_id=group.id,
            ),
        )
    builder.adjust(3)

    await wait_msg.edit_text(
        f"🔎 Найденные группы по запросу <b>{query}</b>:",
        reply_markup=builder.as_markup(),
    )


@router.message(Command("mygroup"))
async def cmd_mygroup(
    message: Message,
    db: Database,
) -> None:
    if not message.from_user:
        return

    user_group = await db.get_user_group(message.from_user.id)
    if not user_group:
        await message.answer(
            "Группа ещё не сохранена.\n"
            "Выбери её через /start и нажми «⭐ Моя группа»."
        )
        return

    status = "включены (07:00) 🔔" if user_group["notify_enabled"] else "выключены 🔕"
    group_url = f"https://www.istu.edu/raspisanie/grup/{user_group['group_id']}"
    await message.answer(
        f"⭐ <b>Твоя группа:</b> {user_group['group_name']}\n"
        f"⏰ <b>Уведомления:</b> {status}\n"
        f"🔗 <a href=\"{group_url}\">Открыть на сайте ИРНИТУ</a>",
        disable_web_page_preview=True,
    )


@router.message(F.text == "🏫 Сменить группу")
async def cmd_change_group(
    message: Message,
    parser: IstuScheduleParser,
) -> None:
    institutes = await parser.get_institutes()
    await message.answer(
        "🏫 Выбери институт:",
        reply_markup=institutes_keyboard(institutes),
    )