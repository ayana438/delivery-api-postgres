from contextlib import contextmanager
from typing import Iterator
import psycopg2
from psycopg2.extras import RealDictCursor


class DatabaseConnectionError(Exception):
    pass


class Database:
    def __init__(self, database_url: str, connect_timeout: int = 5) -> None:
        self.database_url = database_url
        self.connect_timeout = connect_timeout

    def _connect(self):
        try:
            return psycopg2.connect(
                self.database_url,
                cursor_factory=RealDictCursor,
                connect_timeout=self.connect_timeout,
            )
        except (psycopg2.Error, UnicodeDecodeError) as exc:
            raise DatabaseConnectionError("Cannot connect to PostgreSQL") from exc

    def ping(self) -> bool:
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                cur.execute("SELECT 1 AS ok")
                row = cur.fetchone()
                return bool(row and row.get("ok") == 1)
        finally:
            conn.close()

    @contextmanager
    def get_cursor(self) -> Iterator[RealDictCursor]:
        conn = self._connect()
        try:
            with conn.cursor() as cur:
                yield cur
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()