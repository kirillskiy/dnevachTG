from html import escape
from bot.parser.models import DaySchedule, WeekSchedule


def format_day(day: DaySchedule) -> str:
    lines = [f"📅 <b>{escape(day.date_title)}</b>"]
    if not day.lessons:
        lines.append("  <i>Пар нет</i>")
        return "\n".join(lines)

    for lesson in day.lessons:
        part = f"🕒 <b>{escape(lesson.time)}</b> — {escape(lesson.subject)}"
        details = []
        if lesson.lesson_type:
            details.append(lesson.lesson_type.lower())
        if lesson.room:
            details.append(f"ауд. {lesson.room}")
        if lesson.teacher:
            details.append(lesson.teacher)
        if lesson.subgroup:
            details.append(lesson.subgroup)

        if details:
            part += f"\n    <i>{escape(' | '.join(details))}</i>"
        lines.append(part)

    return "\n".join(lines)


def format_week_schedule(schedule: WeekSchedule) -> str:
    header = [f"🎓 <b>Группа {escape(schedule.group_name)}</b>"]
    if schedule.period:
        header.append(f"📆 Период: {escape(schedule.period)}")
    if schedule.week_parity:
        header.append(f"🔄 Неделя: {escape(schedule.week_parity)}")

    if not schedule.days:
        header.append("\nРасписание на текущую неделю не найдено.")
        return "\n".join(header)

    body = [format_day(day) for day in schedule.days]
    return "\n".join(header) + "\n\n" + "\n\n".join(body)


def split_message(text: str, max_len: int = 4000) -> list[str]:
    """Разбивает длинный текст на части по границам абзацев для лимита Telegram."""
    if len(text) <= max_len:
        return [text]

    chunks: list[str] = []
    current = ""
    for block in text.split("\n\n"):
        candidate = f"{current}\n\n{block}" if current else block
        if len(candidate) <= max_len:
            current = candidate
        else:
            if current:
                chunks.append(current)
            current = block[:max_len]

    if current:
        chunks.append(current)
    return chunks