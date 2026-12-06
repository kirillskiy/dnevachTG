from aiogram import F, Router
from aiogram.exceptions import TelegramBadRequest
from aiogram.types import CallbackQuery

from bot.db.storage import Database
from bot.keyboards.callbacks import (
    CourseCallback,
    GroupCallback,
    InstituteCallback,
    NavCallback,
    RefreshScheduleCallback,
    SaveGroupCallback,
)
from bot.keyboards.inline import (
    courses_keyboard,
    groups_keyboard,
    institutes_keyboard,
    schedule_actions_keyboard,
)
from bot.parser.schedule import IstuScheduleParser
from bot.utils.formatter import format_week_schedule

router = Router()


async def _find_institute_url(parser: IstuScheduleParser, inst_id: str) -> tuple[str, str] | None:
    institutes = await parser.get_institutes()
    for inst in institutes:
        if inst.id == inst_id:
            return inst.name, inst.url
    return None


@router.callback_query(NavCallback.filter(F.target == "noop"))
async def cb_noop(callback: CallbackQuery) -> None:
    await callback.answer()


@router.callback_query(NavCallback.filter(F.target == "institutes"))
async def cb_show_institutes(
    callback: CallbackQuery,
    parser: IstuScheduleParser,
) -> None:
    institutes = await parser.get_institutes()
    if callback.message:
        await callback.message.edit_text(
            "🏫 Выбери институт:",
            reply_markup=institutes_keyboard(institutes),
        )
    await callback.answer()


@router.callback_query(InstituteCallback.filter())
async def cb_select_institute(
    callback: CallbackQuery,
    callback_data: InstituteCallback,
    parser: IstuScheduleParser,
) -> None:
    inst_info = await _find_institute_url(parser, callback_data.inst_id)
    if not inst_info:
        await callback.answer("Институт не найден", show_alert=True)
        return

    inst_name, inst_url = inst_info
    courses = await parser.get_groups(inst_url)
    course_names = list(courses.keys())

    if callback.message:
        await callback.message.edit_text(
            f"🏛 <b>{inst_name}</b>\n\nВыбери курс:",
            reply_markup=courses_keyboard(callback_data.inst_id, course_names),
        )
    await callback.answer()


@router.callback_query(NavCallback.filter(F.target == "courses"))
async def cb_back_to_courses(
    callback: CallbackQuery,
    callback_data: NavCallback,
    parser: IstuScheduleParser,
) -> None:
    await cb_select_institute(
        callback,
        InstituteCallback(inst_id=callback_data.inst_id),
        parser,
    )


@router.callback_query(CourseCallback.filter())
async def cb_select_course(
    callback: CallbackQuery,
    callback_data: CourseCallback,
    parser: IstuScheduleParser,
) -> None:
    inst_info = await _find_institute_url(parser, callback_data.inst_id)
    if not inst_info:
        await callback.answer("Институт не найден", show_alert=True)
        return

    inst_name, inst_url = inst_info
    courses = await parser.get_groups(inst_url)
    course_names = list(courses.keys())

    if callback_data.course_idx >= len(course_names):
        await callback.answer("Курс не найден", show_alert=True)
        return

    course_name = course_names[callback_data.course_idx]
    groups = courses[course_name]

    if callback.message:
        await callback.message.edit_text(
            f"🏛 <b>{inst_name}</b>\n📚 <b>{course_name}</b>\n\nВыбери группу:",
            reply_markup=groups_keyboard(
                callback_data.inst_id,
                callback_data.course_idx,
                groups,
                page=callback_data.page,
            ),
        )
    await callback.answer()


@router.callback_query(NavCallback.filter(F.target == "groups"))
async def cb_back_to_groups(
    callback: CallbackQuery,
    callback_data: NavCallback,
    parser: IstuScheduleParser,
) -> None:
    await cb_select_course(
        callback,
        CourseCallback(
            inst_id=callback_data.inst_id,
            course_idx=callback_data.course_idx,
            page=callback_data.page,
        ),
        parser,
    )


@router.callback_query(GroupCallback.filter())
async def cb_select_group(
    callback: CallbackQuery,
    callback_data: GroupCallback,
    parser: IstuScheduleParser,
) -> None:
    await callback.answer("Загружаю расписание...")
    schedule = await parser.get_schedule(callback_data.group_id)
    text = format_week_schedule(schedule)

    if len(text) > 4000:
        text = text[:3990] + "\n..."

    if callback.message:
        await callback.message.edit_text(
            text,
            reply_markup=schedule_actions_keyboard(
                callback_data.inst_id,
                callback_data.course_idx,
                callback_data.group_id,
            ),
        )


@router.callback_query(RefreshScheduleCallback.filter())
async def cb_refresh_schedule(
    callback: CallbackQuery,
    callback_data: RefreshScheduleCallback,
    parser: IstuScheduleParser,
) -> None:
    schedule = await parser.get_schedule(callback_data.group_id, force_refresh=True)
    text = format_week_schedule(schedule)
    if len(text) > 4000:
        text = text[:3990] + "\n..."

    if callback.message:
        try:
            await callback.message.edit_text(
                text,
                reply_markup=schedule_actions_keyboard(
                    callback_data.inst_id,
                    callback_data.course_idx,
                    callback_data.group_id,
                ),
            )
            await callback.answer("Расписание обновлено ✅")
        except TelegramBadRequest:
            await callback.answer("Расписание уже актуально 👌")


@router.callback_query(SaveGroupCallback.filter())
async def cb_save_group(
    callback: CallbackQuery,
    callback_data: SaveGroupCallback,
    parser: IstuScheduleParser,
    db: Database,
) -> None:
    schedule = await parser.get_schedule(callback_data.group_id)
    await db.save_user_group(
        user_id=callback.from_user.id,
        group_id=callback_data.group_id,
        group_name=schedule.group_name,
        inst_id=callback_data.inst_id,
        course_idx=callback_data.course_idx,
    )
    await callback.answer(f"Группа {schedule.group_name} сохранена ⭐", show_alert=True)