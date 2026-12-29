from typing import Optional
from app.models import OrderCreate, OrderEntity, OrderStatusRules
from app.repository import OrderRepository


class OrderNotFoundError(Exception):
    pass


class InvalidStatusTransitionError(Exception):
    pass


class TariffCalculator:
    def __init__(self, base_price: float = 150.0, per_kg: float = 40.0) -> None:
        self.base_price = base_price
        self.per_kg = per_kg

    def calculate(self, weight_kg: float, city: Optional[str] = None) -> float:
        if weight_kg <= 0:
            raise ValueError("Weight must be greater than 0")
        heavy_surcharge = 100.0 if weight_kg > 20 else 0.0
        city_multiplier = 1.15 if city and city.strip().lower() not in {"bishkek", "бишкек"} else 1.0
        total = (self.base_price + weight_kg * self.per_kg + heavy_surcharge) * city_multiplier
        return round(total, 2)


class OrderService:
    def __init__(
        self,
        repository: OrderRepository,
        calculator: Optional[TariffCalculator] = None,
    ) -> None:
        self.repository = repository
        self.calculator = calculator or TariffCalculator()

    def list_orders(self, status: Optional[str] = None) -> list[dict]:
        if status:
            return self.repository.list_by_status(status)
        return self.repository.get_all()

    def get_order(self, tracking_number: str) -> dict:
        row = self.repository.get_by_tracking(tracking_number)
        if not row:
            raise OrderNotFoundError(f"Order '{tracking_number}' not found")
        return row

    def create_order(self, order: OrderCreate) -> dict:
        return self.repository.create(order)

    def update_status(self, tracking_number: str, new_status: str) -> dict:
        current_row = self.get_order(tracking_number)
        entity = OrderEntity(**current_row)

        if not entity.can_move_to(new_status):
            raise InvalidStatusTransitionError(
                f"Cannot change status from '{entity.status}' to '{new_status}'"
            )

        updated = self.repository.update_status(tracking_number, new_status)
        if not updated:
            raise OrderNotFoundError(f"Order '{tracking_number}' not found")
        return updated

    def estimate_price(self, weight_kg: float, city: Optional[str] = None) -> float:
        return self.calculator.calculate(weight_kg=weight_kg, city=city)

    def city_summary(self) -> list[dict]:
        return self.repository.count_by_city()