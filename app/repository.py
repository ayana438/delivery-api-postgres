from typing import Optional
import psycopg2
from app.models import OrderCreate


class DuplicateTrackingError(Exception):
    pass


class OrderRepository:
    def __init__(self, db) -> None:
        self.db = db

    def get_all(self) -> list[dict]:
        with self.db.get_cursor() as cur:
            cur.execute("SELECT * FROM orders ORDER BY created_at DESC")
            return cur.fetchall()

    def list_by_status(self, status: str) -> list[dict]:
        with self.db.get_cursor() as cur:
            cur.execute(
                "SELECT * FROM orders WHERE status = %s ORDER BY created_at DESC",
                (status,),
            )
            return cur.fetchall()

    def get_by_tracking(self, tracking_number: str) -> Optional[dict]:
        with self.db.get_cursor() as cur:
            cur.execute(
                "SELECT * FROM orders WHERE tracking_number = %s",
                (tracking_number.strip().upper(),),
            )
            return cur.fetchone()

    def count_by_city(self) -> list[dict]:
        with self.db.get_cursor() as cur:
            cur.execute(
                """
                SELECT city, COUNT(*) AS orders_count, COALESCE(SUM(weight_kg), 0) AS total_weight_kg
                FROM orders
                GROUP BY city
                ORDER BY orders_count DESC
                """
            )
            return cur.fetchall()

    def create(self, order: OrderCreate) -> dict:
        try:
            with self.db.get_cursor() as cur:
                cur.execute(
                    """
                    INSERT INTO orders (tracking_number, receiver_name, city, weight_kg)
                    VALUES (%s, %s, %s, %s)
                    RETURNING *
                    """,
                    (
                        order.tracking_number,
                        order.receiver_name.strip(),
                        order.city.strip(),
                        order.weight_kg,
                    ),
                )
                return cur.fetchone()
        except psycopg2.errors.UniqueViolation as exc:
            raise DuplicateTrackingError(
                f"Tracking number '{order.tracking_number}' already exists"
            ) from exc

    def update_status(self, tracking_number: str, status: str) -> Optional[dict]:
        with self.db.get_cursor() as cur:
            cur.execute(
                """
                UPDATE orders
                SET status = %s
                WHERE tracking_number = %s
                RETURNING *
                """,
                (status, tracking_number.strip().upper()),
            )
            return cur.fetchone()