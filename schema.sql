-- schema.sql — структура базы данных

CREATE TABLE IF NOT EXISTS users (
    user_id       INTEGER PRIMARY KEY,
    reminder_time TEXT    DEFAULT NULL   -- формат "ЧЧ:ММ"
);

CREATE TABLE IF NOT EXISTS entries (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id     INTEGER NOT NULL,
    entry_date  TEXT    NOT NULL,        -- "YYYY-MM-DD"
    mood        INTEGER NOT NULL CHECK (mood BETWEEN 1 AND 5),
    work_hours  REAL    NOT NULL CHECK (work_hours >= 0),
    sleep_hours REAL    NOT NULL CHECK (sleep_hours >= 0),
    comment     TEXT    NOT NULL DEFAULT '',
    UNIQUE (user_id, entry_date),
    FOREIGN KEY (user_id) REFERENCES users (user_id)
);

CREATE INDEX IF NOT EXISTS idx_entries_user_date
    ON entries (user_id, entry_date DESC);
