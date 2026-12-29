from dataclasses import dataclass
from datetime import datetime
from typing import Literal
from pydantic import BaseModel, Field, field_validator

OrderStatus = Literal["created", "in_transit", "delivered", "cancelled"]


class OrderCreate(BaseModel):
    tracking_number: str = Field(..., min_length=3, max_length=50)
    receiver_name: str = Field(..., min_length=2, max_length=100)
    city: str = Field(..., min_length=2, max_length=50)
    weight_kg: float = Field(..., gt=0, le=500)

    @field_validator("tracking_number")
    @classmethod
    def normalize_tracking(cls, value: str) -> str:
        cleaned = value.strip().upper()
        if not cleaned:
            raise ValueError("Tracking number cannot be empty")
        return cleaned


class StatusUpdate(BaseModel):
    status: OrderStatus


class OrderResponse(BaseModel):
    id: int
    tracking_number: str
    receiver_name: str
    city: str
    weight_kg: float
    status: str
    created_at: datetime


class OrderStatusRules:
    _ALLOWED_TRANSITIONS = {
        "created": {"in_transit", "cancelled"},
        "in_transit": {"delivered", "cancelled"},
        "delivered": set(),
        "cancelled": set(),
    }

    @classmethod
    def is_final(cls, status: str) -> bool:
        return len(cls._ALLOWED_TRANSITIONS.get(status, set())) == 0

    @classmethod
    def can_transition(cls, current_status: str, new_status: str) -> bool:
        if current_status == new_status:
            return True
        return new_status in cls._ALLOWED_TRANSITIONS.get(current_status, set())


@dataclass
class OrderEntity:
    id: int
    tracking_number: str
    receiver_name: str
    city: str
    weight_kg: float
    status: str
    created_at: datetime

    def is_final(self) -> bool:
        return OrderStatusRules.is_final(self.status)

    def can_move_to(self, new_status: str) -> bool:
        return OrderStatusRules.can_transition(self.status, new_status)