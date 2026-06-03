"""Statistics and insight generation."""

from db_handler import get_entries


def _avg(values: list) -> float:
    return sum(values) / len(values) if values else 0.0


def build_stats(user_id: int, days: int) -> str:
    """Return a formatted statistics string for the last *days* days."""
    rows = get_entries(user_id, days)
    if not rows:
        return "📭 Записей пока нет. Используй /add чтобы начать."

    moods = [r[1] for r in rows]
    works = [r[2] for r in rows]
    sleeps = [r[3] for r in rows]

    best = max(rows, key=lambda r: r[1])
    worst = min(rows, key=lambda r: r[1])

    lines = [
        f"📊 *Статистика за {days} дней* ({len(rows)} зап.)\n",
        f"😊 Среднее настроение: *{_avg(moods):.1f} / 5*",
        f"📚 Среднее время работы: *{_avg(works):.1f} ч*",
        f"😴 Среднее время сна: *{_avg(sleeps):.1f} ч*",
        "",
        f"🏆 Лучший день: {best[0]} — настроение {best[1]}",
        f"😔 Худший день:  {worst[0]} — настроение {worst[1]}",
    ]
    return "\n".join(lines)


def build_insights(user_id: int) -> str:
    """Return personalized insights based on available data."""
    rows = get_entries(user_id, 30)
    if len(rows) < 3:
        return (
            "🔍 Нужно минимум 3 записи для анализа.\n"
            "Продолжай вносить данные!"
        )

    avg_sleep = _avg([r[3] for r in rows])
    avg_work = _avg([r[2] for r in rows])

    mood_good_sleep = [r[1] for r in rows if r[3] >= avg_sleep]
    mood_bad_sleep = [r[1] for r in rows if r[3] < avg_sleep]
    mood_high_work = [r[1] for r in rows if r[2] >= avg_work]
    mood_low_work = [r[1] for r in rows if r[2] < avg_work]

    sleep_diff = _avg(mood_good_sleep) - _avg(mood_bad_sleep)
    sleep_verdict = "положительно влияет" if sleep_diff > 0.2 else "почти не влияет"
    sleep_emoji = "✅" if sleep_diff > 0.2 else "➡️"

    lines = [
        "🔍 *Персональные инсайты*\n",
        f"😴 Сон ≥ {avg_sleep:.1f} ч → настроение *{_avg(mood_good_sleep):.1f}*",
        f"😴 Сон <  {avg_sleep:.1f} ч → настроение *{_avg(mood_bad_sleep):.1f}*",
        "",
        f"📚 Работа ≥ {avg_work:.1f} ч → настроение *{_avg(mood_high_work):.1f}*",
        f"📚 Работа <  {avg_work:.1f} ч → настроение *{_avg(mood_low_work):.1f}*",
        "",
        f"{sleep_emoji} Сон *{sleep_verdict}* на твоё настроение.",
    ]
    return "\n".join(lines)
