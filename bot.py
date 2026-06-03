"""
Mood & Productivity Tracker Bot
================================
Запуск:
    python bot.py
или задай токен через переменную окружения:
    BOT_TOKEN=ВАШ_ТОКЕН python bot.py
"""

import re
import sys

import telebot

import analyzer
import db_handler as db
import keyboards as kb
from config import BOT_TOKEN, MOOD_LABELS

# ── Token guard ───────────────────────────────────────────────────────────────

if BOT_TOKEN == "YOUR_BOT_TOKEN_HERE" or ":" not in BOT_TOKEN:
    sys.exit(
        "❌ Укажи токен бота!\n"
        "   Вариант 1: измени BOT_TOKEN в config.py\n"
        "   Вариант 2: BOT_TOKEN=ВАШ_ТОКЕН python bot.py"
    )

bot = telebot.TeleBot(BOT_TOKEN, parse_mode="Markdown")

# ── In-memory dialog state  {user_id: {key: value}} ──────────────────────────
_state: dict = {}


def _reset(uid: int) -> None:
    _state.pop(uid, None)


def _set(uid: int, **kwargs) -> None:
    _state.setdefault(uid, {}).update(kwargs)


def _get(uid: int, key: str):
    return _state.get(uid, {}).get(key)


# ── /start ────────────────────────────────────────────────────────────────────

@bot.message_handler(commands=["start"])
def cmd_start(msg: telebot.types.Message) -> None:
    bot.send_message(
        msg.chat.id,
        "👋 Привет! Я *трекер настроения и продуктивности*.\n\n"
        "Каждый день записывай настроение, часы работы и сна — "
        "и я найду скрытые закономерности.\n\n"
        "Выбери действие 👇",
        reply_markup=kb.main_menu(),
    )


# ── /help ─────────────────────────────────────────────────────────────────────

@bot.message_handler(commands=["help"])
def cmd_help(msg: telebot.types.Message) -> None:
    bot.send_message(
        msg.chat.id,
        "📋 *Команды:*\n"
        "/add — записать сегодняшний день\n"
        "/stats — статистика\n"
        "/history — последние 7 записей\n"
        "/settings — время напоминания\n"
        "/clear — удалить все данные\n",
    )


# ── /add ──────────────────────────────────────────────────────────────────────

@bot.message_handler(commands=["add"])
@bot.message_handler(func=lambda m: m.text == "➕ Записать день")
def cmd_add(msg: telebot.types.Message) -> None:
    _reset(msg.from_user.id)
    bot.send_message(
        msg.chat.id,
        "Шаг 1/4 — *Оцени настроение сегодня:*",
        reply_markup=kb.mood_keyboard(),
    )


# ── /stats ────────────────────────────────────────────────────────────────────

@bot.message_handler(commands=["stats"])
@bot.message_handler(func=lambda m: m.text == "📊 Статистика")
def cmd_stats(msg: telebot.types.Message) -> None:
    bot.send_message(
        msg.chat.id,
        "Что хочешь узнать?",
        reply_markup=kb.stats_menu(),
    )


# ── /history ──────────────────────────────────────────────────────────────────

@bot.message_handler(commands=["history"])
@bot.message_handler(func=lambda m: m.text == "📜 История")
def cmd_history(msg: telebot.types.Message) -> None:
    rows = db.get_entries(msg.from_user.id, 7)
    if not rows:
        bot.send_message(msg.chat.id, "📭 Записей пока нет.")
        return

    lines = ["📜 *Последние записи:*\n"]
    for entry_date, mood, work, sleep, comment in rows:
        label = MOOD_LABELS.get(mood, str(mood))
        line = f"*{entry_date}* — {label}, 📚 {work}ч, 😴 {sleep}ч"
        if comment:
            line += f"\n   💬 _{comment}_"
        lines.append(line)

    bot.send_message(msg.chat.id, "\n".join(lines))


# ── /settings ─────────────────────────────────────────────────────────────────

@bot.message_handler(commands=["settings"])
@bot.message_handler(func=lambda m: m.text == "⚙️ Настройки")
def cmd_settings(msg: telebot.types.Message) -> None:
    current = db.get_reminder(msg.from_user.id) or "не установлено"
    _set(msg.from_user.id, step="awaiting_reminder")
    bot.send_message(
        msg.chat.id,
        f"⏰ Текущее время напоминания: *{current}*\n\n"
        "Введи новое время в формате *ЧЧ:ММ* (например, `21:00`):",
    )


# ── /clear ────────────────────────────────────────────────────────────────────

@bot.message_handler(commands=["clear"])
def cmd_clear(msg: telebot.types.Message) -> None:
    bot.send_message(
        msg.chat.id,
        "⚠️ Удалить *все* данные? Это действие необратимо.",
        reply_markup=kb.confirm_clear_keyboard(),
    )


# ── Callback: mood selection ──────────────────────────────────────────────────

@bot.callback_query_handler(func=lambda c: c.data.startswith("mood:"))
def cb_mood(call: telebot.types.CallbackQuery) -> None:
    uid = call.from_user.id
    mood = int(call.data.split(":")[1])
    _set(uid, mood=mood)
    bot.edit_message_text(
        f"Настроение: {MOOD_LABELS[mood]} ✅",
        call.message.chat.id,
        call.message.message_id,
    )
    bot.send_message(
        call.message.chat.id,
        "Шаг 2/4 — *Сколько часов ты работал / учился?*",
        reply_markup=kb.work_keyboard(),
    )
    bot.answer_callback_query(call.id)


# ── Callback: work hours ──────────────────────────────────────────────────────

@bot.callback_query_handler(func=lambda c: c.data.startswith("work:"))
def cb_work(call: telebot.types.CallbackQuery) -> None:
    uid = call.from_user.id
    value = call.data.split(":")[1]

    if value == "other":
        _set(uid, step="awaiting_work")
        bot.edit_message_text(
            "Введи количество часов работы числом (например, `3.5`):",
            call.message.chat.id,
            call.message.message_id,
        )
        bot.answer_callback_query(call.id)
        return

    _set(uid, work=float(value))
    bot.edit_message_text(
        f"Работа / учёба: {value} ч ✅",
        call.message.chat.id,
        call.message.message_id,
    )
    bot.send_message(
        call.message.chat.id,
        "Шаг 3/4 — *Сколько часов ты спал?*",
        reply_markup=kb.sleep_keyboard(),
    )
    bot.answer_callback_query(call.id)


# ── Callback: sleep hours ─────────────────────────────────────────────────────

@bot.callback_query_handler(func=lambda c: c.data.startswith("sleep:"))
def cb_sleep(call: telebot.types.CallbackQuery) -> None:
    uid = call.from_user.id
    value = call.data.split(":")[1]

    if value == "other":
        _set(uid, step="awaiting_sleep")
        bot.edit_message_text(
            "Введи количество часов сна числом (например, `7.5`):",
            call.message.chat.id,
            call.message.message_id,
        )
        bot.answer_callback_query(call.id)
        return

    _set(uid, sleep=float(value))
    bot.edit_message_text(
        f"Сон: {value} ч ✅",
        call.message.chat.id,
        call.message.message_id,
    )
    bot.send_message(
        call.message.chat.id,
        "Шаг 4/4 — *Хочешь добавить комментарий?*\n"
        "Напиши текст или нажми «Пропустить».",
        reply_markup=kb.skip_keyboard(),
    )
    bot.answer_callback_query(call.id)


# ── Callback: skip comment ────────────────────────────────────────────────────

@bot.callback_query_handler(func=lambda c: c.data == "comment:skip")
def cb_comment_skip(call: telebot.types.CallbackQuery) -> None:
    uid = call.from_user.id
    _set(uid, comment="")
    bot.edit_message_text(
        "Комментарий пропущен ✅",
        call.message.chat.id,
        call.message.message_id,
    )
    _save_entry(uid, call.message.chat.id)
    bot.answer_callback_query(call.id)


# ── Callback: stats ───────────────────────────────────────────────────────────

@bot.callback_query_handler(func=lambda c: c.data.startswith("stats:"))
def cb_stats(call: telebot.types.CallbackQuery) -> None:
    uid = call.from_user.id
    value = call.data.split(":")[1]

    if value == "insights":
        text = analyzer.build_insights(uid)
    else:
        text = analyzer.build_stats(uid, int(value))

    bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
    bot.answer_callback_query(call.id)


# ── Callback: clear confirmation ──────────────────────────────────────────────

@bot.callback_query_handler(func=lambda c: c.data.startswith("clear:"))
def cb_clear(call: telebot.types.CallbackQuery) -> None:
    if call.data == "clear:yes":
        db.clear_entries(call.from_user.id)
        text = "🗑 Все данные удалены."
    else:
        text = "❌ Отмена."
    bot.edit_message_text(text, call.message.chat.id, call.message.message_id)
    bot.answer_callback_query(call.id)


# ── Text handler (free-form input for «Другое» and reminder) ──────────────────

@bot.message_handler(func=lambda m: True)
def handle_text(msg: telebot.types.Message) -> None:
    uid = msg.from_user.id
    step = _get(uid, "step")

    if step == "awaiting_work":
        _accept_float(msg, "work", "Работа / учёба", _ask_sleep)

    elif step == "awaiting_sleep":
        _accept_float(msg, "sleep", "Сон", _ask_comment)

    elif step == "awaiting_comment":
        _set(uid, comment=msg.text, step=None)
        _save_entry(uid, msg.chat.id)

    elif step == "awaiting_reminder":
        _accept_reminder(msg)

    else:
        bot.send_message(
            msg.chat.id,
            "Используй кнопки меню или команду /add 👇",
            reply_markup=kb.main_menu(),
        )


# ── Private helpers ───────────────────────────────────────────────────────────

def _accept_float(msg, key: str, label: str, next_fn) -> None:
    try:
        value = float(msg.text.replace(",", "."))
        if value < 0:
            raise ValueError
        _set(msg.from_user.id, **{key: value, "step": None})
        bot.send_message(msg.chat.id, f"{label}: {value} ч ✅")
        next_fn(msg.chat.id)
    except ValueError:
        bot.send_message(msg.chat.id, "❗ Введи положительное число, например: `3.5`")


def _ask_sleep(chat_id: int) -> None:
    bot.send_message(
        chat_id,
        "Шаг 3/4 — *Сколько часов ты спал?*",
        reply_markup=kb.sleep_keyboard(),
    )


def _ask_comment(chat_id: int) -> None:
    bot.send_message(
        chat_id,
        "Шаг 4/4 — *Хочешь добавить комментарий?*\n"
        "Напиши текст или нажми «Пропустить».",
        reply_markup=kb.skip_keyboard(),
    )


def _accept_reminder(msg) -> None:
    uid = msg.from_user.id
    text = msg.text.strip()
    if re.fullmatch(r"\d{2}:\d{2}", text):
        db.set_reminder(uid, text)
        _reset(uid)
        bot.send_message(
            msg.chat.id,
            f"✅ Напоминание установлено на *{text}*",
        )
    else:
        bot.send_message(
            msg.chat.id,
            "❗ Неверный формат. Введи время как *ЧЧ:ММ*, например `21:00`",
        )


def _save_entry(uid: int, chat_id: int) -> None:
    mood = _get(uid, "mood")
    work = _get(uid, "work")
    sleep = _get(uid, "sleep")
    comment = _get(uid, "comment") or ""

    if None in (mood, work, sleep):
        bot.send_message(
            chat_id,
            "❗ Что-то пошло не так. Начни заново: /add",
            reply_markup=kb.main_menu(),
        )
        _reset(uid)
        return

    db.save_entry(uid, mood, work, sleep, comment)
    _reset(uid)

    bot.send_message(
        chat_id,
        f"✅ *Запись сохранена!*\n\n"
        f"Настроение: {MOOD_LABELS[mood]}\n"
        f"Работа / учёба: {work} ч\n"
        f"Сон: {sleep} ч"
        + (f"\nКомментарий: _{comment}_" if comment else ""),
        reply_markup=kb.main_menu(),
    )


# ── Entry point ───────────────────────────────────────────────────────────────

if __name__ == "__main__":
    db.init_db()
    print("🤖 Бот запущен. Нажми Ctrl+C для остановки.")
    bot.infinity_polling(logger_level=None)
