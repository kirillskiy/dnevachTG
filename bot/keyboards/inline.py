import math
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

GROUPS_PER_PAGE = 15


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
            callback_data=CourseCallback(inst_id=inst_id, course_idx=idx, page=0),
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
    page: int = 0,
) -> InlineKeyboardMarkup:
    total_pages = max(1, math.ceil(len(groups) / GROUPS_PER_PAGE))
    page = max(0, min(page, total_pages - 1))

    start = page * GROUPS_PER_PAGE
    end = start + GROUPS_PER_PAGE
    page_groups = groups[start:end]

    builder = InlineKeyboardBuilder()
    for group in page_groups:
        builder.button(
            text=group.name,
            callback_data=GroupCallback(
                inst_id=inst_id,
                course_idx=course_idx,
                group_id=group.id,
            ),
        )
    builder.adjust(3)

    if total_pages > 1:
        nav_row = []
        if page > 0:
            nav_row.append(
                builder.button(
                    text="◀️",
                    callback_data=CourseCallback(
                        inst_id=inst_id,
                        course_idx=course_idx,
                        page=page - 1,
                    ),
                )
            )
        nav_row.append(
            builder.button(
                text=f"{page + 1}/{total_pages}",
                callback_data=NavCallback(target="noop"),
            )
        )
        if page < total_pages - 1:
            nav_row.append(
                builder.button(
                    text="▶️",
                    callback_data=CourseCallback(
                        inst_id=inst_id,
                        course_idx=course_idx,
                        page=page + 1,
                    ),
                )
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
            page=0,
        ),
    )
    builder.button(
        text="🏫 К институтам",
        callback_data=NavCallback(target="institutes"),
    )
    builder.adjust(2, 2)
    return builder.as_markup()