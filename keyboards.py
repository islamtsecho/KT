"""Reusable keyboard layouts."""

from telebot.types import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    ReplyKeyboardMarkup,
)

from config import MOOD_LABELS, QUICK_HOURS_SLEEP, QUICK_HOURS_WORK


def main_menu() -> ReplyKeyboardMarkup:
    kb = ReplyKeyboardMarkup(resize_keyboard=True)
    kb.row("➕ Записать день", "📊 Статистика")
    kb.row("📜 История", "⚙️ Настройки")
    return kb


def mood_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    buttons = [
        InlineKeyboardButton(
            f"{k} {v.split()[0]}", callback_data=f"mood:{k}"
        )
        for k, v in MOOD_LABELS.items()
    ]
    kb.row(*buttons)
    return kb


def _hours_keyboard(prefix: str, options: list) -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    buttons = [
        InlineKeyboardButton(f"{h} ч", callback_data=f"{prefix}:{h}")
        for h in options
    ]
    buttons.append(
        InlineKeyboardButton("✏️ Другое", callback_data=f"{prefix}:other")
    )
    kb.row(*buttons)
    return kb


def work_keyboard() -> InlineKeyboardMarkup:
    return _hours_keyboard("work", QUICK_HOURS_WORK)


def sleep_keyboard() -> InlineKeyboardMarkup:
    return _hours_keyboard("sleep", QUICK_HOURS_SLEEP)


def skip_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    kb.add(InlineKeyboardButton("⏭ Пропустить", callback_data="comment:skip"))
    return kb


def stats_menu() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("📅 Неделя", callback_data="stats:7"),
        InlineKeyboardButton("🗓 Месяц", callback_data="stats:30"),
    )
    kb.add(InlineKeyboardButton("🔍 Инсайты", callback_data="stats:insights"))
    return kb


def confirm_clear_keyboard() -> InlineKeyboardMarkup:
    kb = InlineKeyboardMarkup()
    kb.row(
        InlineKeyboardButton("✅ Да, удалить", callback_data="clear:yes"),
        InlineKeyboardButton("❌ Отмена", callback_data="clear:no"),
    )
    return kb
