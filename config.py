"""Bot configuration."""

import os
from pathlib import Path

BASE_DIR = Path(__file__).parent

DB_PATH = str(BASE_DIR / "mood.db")
SCHEMA_PATH = BASE_DIR / "schema.sql"

# ВСТАВЬ СЮДА СВОЙ ТОКЕН
BOT_TOKEN = "8935427195:AAEh-ibCqY6g4aCaDz5MvyBn7gDnAbZuDqY"

MOOD_LABELS = {
    1: "😞",
    2: "😐",
    3: "🙂",
    4: "😊",
    5: "🤩"
}

QUICK_HOURS_WORK = [0.5, 1, 2, 4]
QUICK_HOURS_SLEEP = [6, 7, 8, 9]
