# 📊 Mood & Productivity Tracker Bot

Telegram-бот для ежедневного отслеживания настроения, работы и сна с аналитикой.

## Структура проекта

```
mood_bot/
├── bot.py           # Точка входа, все хендлеры
├── db_handler.py    # Работа с базой данных (sqlite3)
├── analyzer.py      # Статистика и инсайты
├── keyboards.py     # Reply и Inline клавиатуры
├── config.py        # Токен и константы
├── schema.sql       # Схема БД
├── test_data.sql    # Тестовые данные (15 записей)
├── requirements.txt
└── .gitignore
```

## Установка и запуск

```bash
# 1. Клонировать репозиторий
git clone <repo_url>
cd mood_bot

# 2. Создать виртуальное окружение
python -m venv venv
source venv/bin/activate      # Linux / macOS
venv\Scripts\activate         # Windows

# 3. Установить зависимости
pip install -r requirements.txt

# 4. Вставить токен в config.py:
#    BOT_TOKEN = "ВАШ_ТОКЕН"
#    Или передать через переменную окружения:
#    BOT_TOKEN=ВАШ_ТОКЕН python bot.py

# 5. Запустить
python bot.py
```

## Команды бота

| Команда | Описание |
|---------|----------|
| `/start` | Запуск и приветствие |
| `/add` | Записать сегодняшний день |
| `/stats` | Статистика за неделю / месяц |
| `/history` | Последние 7 записей |
| `/settings` | Изменить время напоминания |
| `/clear` | Удалить все данные |
| `/help` | Справка |

## Схема базы данных

```
users   — user_id (PK), reminder_time
entries — id (PK), user_id (FK), entry_date, mood (1–5),
          work_hours, sleep_hours, comment
```

## Загрузка тестовых данных

```bash
python - << 'EOF'
import sqlite3, config
conn = sqlite3.connect(config.DB_PATH)
conn.executescript(open("test_data.sql").read())
conn.close()
print("OK")
EOF
```
