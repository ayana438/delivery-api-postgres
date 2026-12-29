"""Создаёт базу delivery и таблицы из schema.sql, сохраняет подключение в .env.

Запуск из папки проекта: .venv\\Scripts\\python setup_db.py
Повторный запуск безопасен: существующие данные не удаляются.
"""
import os
import sys
from getpass import getpass
from pathlib import Path
from urllib.parse import quote

import psycopg2
from psycopg2 import sql
from psycopg2.extensions import make_dsn, parse_dsn

ROOT = Path(__file__).resolve().parent
ENV_PATH = ROOT / ".env"


def build_url(password: str) -> str:
    return f"postgresql://postgres:{quote(password, safe='')}@localhost:5432/delivery"


def init_db(url: str) -> bool:
    """Возвращает True, если база была создана, False, если уже существовала."""
    dbname = parse_dsn(url)["dbname"]
    conn = psycopg2.connect(make_dsn(url, dbname="postgres", connect_timeout=5))
    try:
        conn.autocommit = True  # CREATE DATABASE нельзя выполнять в транзакции
        with conn.cursor() as cur:
            cur.execute("SELECT 1 FROM pg_database WHERE datname = %s", (dbname,))
            created = cur.fetchone() is None
            if created:
                cur.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(dbname)))
    finally:
        conn.close()

    conn = psycopg2.connect(url, connect_timeout=5)
    try:
        with conn, conn.cursor() as cur:
            cur.execute((ROOT / "schema.sql").read_text(encoding="utf-8-sig"))
    finally:
        conn.close()
    return created


def main() -> int:
    configured = ENV_PATH.exists() or "DATABASE_URL" in os.environ
    if configured:
        from app.config import Settings

        url = Settings(str(ENV_PATH)).database_url
    else:
        url = build_url(getpass("Пароль пользователя postgres (ввод не отображается): "))

    try:
        created = init_db(url)
    except (psycopg2.OperationalError, UnicodeDecodeError):
        # UnicodeDecodeError: PostgreSQL на русской Windows отдаёт ошибку в cp1251
        print("Не удалось подключиться: проверьте пароль и службу PostgreSQL.")
        if ENV_PATH.exists():
            print("Пароль берётся из .env: исправьте его там или удалите файл.")
        return 1

    if not configured:
        ENV_PATH.write_text(f"DATABASE_URL={url}\n", encoding="utf-8")
    print("База создана." if created else "База уже существовала.")
    print("Таблица orders готова.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
