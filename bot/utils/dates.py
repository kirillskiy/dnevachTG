from datetime import datetime, timedelta, timezone

from bot.parser.models import DaySchedule, WeekSchedule

IRKUTSK_TZ = timezone(timedelta(hours=8))

WEEKDAY_NAMES = (
    "понедельник",
    "вторник",
    "среда",
    "четверг",
    "пятница",
    "суббота",
    "воскресенье",
)


def get_day_schedule(schedule: WeekSchedule, offset_days: int = 0) -> tuple[str, DaySchedule | None]:
    """Возвращает (название_дня_недели, DaySchedule | None) со сдвигом от сегодня."""
    target_dt = datetime.now(IRKUTSK_TZ) + timedelta(days=offset_days)
    weekday_name = WEEKDAY_NAMES[target_dt.weekday()]

    for day in schedule.days:
        if day.date_title.lower().startswith(weekday_name):
            return weekday_name.capitalize(), day

    return weekday_name.capitalize(), None