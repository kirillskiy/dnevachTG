from aiogram.types import KeyboardButton, ReplyKeyboardMarkup


def main_reply_keyboard() -> ReplyKeyboardMarkup:
    return ReplyKeyboardMarkup(
        keyboard=[
            [
                KeyboardButton(text="📅 Сегодня"),
                KeyboardButton(text="📆 Завтра"),
            ],
            [
                KeyboardButton(text="🗓 Вся неделя"),
                KeyboardButton(text="🏫 Сменить группу"),
            ],
            [
                KeyboardButton(text="🔔 Уведомления (7:00)"),
            ],
        ],
        resize_keyboard=True,
        input_field_placeholder="Выбери действие...",
    )