from aiogram.types import InlineKeyboardMarkup
from aiogram.utils.keyboard import InlineKeyboardBuilder

from bot.keyboards.callbacks import (
    CourseCallback,
    GroupCallback,
    InstituteCallback,
    NavCallback,
    RefreshScheduleCallback,
    SaveGroupCallback,
)
from bot.parser.models import Group, Institute


def institutes_keyboard(institutes: list[Institute]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for inst in institutes:
        builder.button(
            text=inst.name,
            callback_data=InstituteCallback(inst_id=inst.id),
        )
    builder.adjust(1)
    return builder.as_markup()


def courses_keyboard(inst_id: str, course_names: list[str]) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for idx, course_name in enumerate(course_names):
        builder.button(
            text=course_name,
            callback_data=CourseCallback(inst_id=inst_id, course_idx=idx),
        )
    builder.adjust(2)
    builder.row()
    builder.button(
        text="⬅️ К институтам",
        callback_data=NavCallback(target="institutes"),
    )
    return builder.as_markup()


def groups_keyboard(
    inst_id: str,
    course_idx: int,
    groups: list[Group],
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    for group in groups:
        builder.button(
            text=group.name,
            callback_data=GroupCallback(
                inst_id=inst_id,
                course_idx=course_idx,
                group_id=group.id,
            ),
        )
    builder.adjust(3)
    builder.row()
    builder.button(
        text="⬅️ К курсам",
        callback_data=NavCallback(target="courses", inst_id=inst_id),
    )
    return builder.as_markup()


def schedule_actions_keyboard(
    inst_id: str,
    course_idx: int,
    group_id: str,
) -> InlineKeyboardMarkup:
    builder = InlineKeyboardBuilder()
    builder.button(
        text="⭐ Моя группа",
        callback_data=SaveGroupCallback(
            inst_id=inst_id,
            course_idx=course_idx,
            group_id=group_id,
        ),
    )
    builder.button(
        text="🔄 Обновить",
        callback_data=RefreshScheduleCallback(
            inst_id=inst_id,
            course_idx=course_idx,
            group_id=group_id,
        ),
    )
    builder.button(
        text="⬅️ К группам",
        callback_data=NavCallback(
            target="groups",
            inst_id=inst_id,
            course_idx=course_idx,
        ),
    )
    builder.button(
        text="🏫 К институтам",
        callback_data=NavCallback(target="institutes"),
    )
    builder.adjust(2, 2)
    return builder.as_markup()