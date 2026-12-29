from fastapi import APIRouter, HTTPException, Query
from app.config import settings
from app.database import Database
from app.models import OrderCreate, OrderResponse, StatusUpdate
from app.repository import DuplicateTrackingError, OrderRepository
from app.service import InvalidStatusTransitionError, OrderNotFoundError, OrderService

router = APIRouter(prefix="/orders", tags=["orders"])

db = Database(settings.database_url)
repository = OrderRepository(db)
service = OrderService(repository)


@router.get("", response_model=list[OrderResponse])
def list_orders():
    return service.list_orders()


@router.get("/estimate")
def estimate_price(weight_kg: float = Query(..., gt=0)):
    return {
        "weight_kg": weight_kg,
        "estimated_price": service.estimate_price(weight_kg),
    }


@router.post("", response_model=OrderResponse, status_code=201)
def create_order(order: OrderCreate):
    try:
        return service.create_order(order)
    except DuplicateTrackingError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc


@router.patch("/{tracking_number}/status", response_model=OrderResponse)
def update_status(tracking_number: str, payload: StatusUpdate):
    try:
        return service.update_status(tracking_number, payload.status)
    except OrderNotFoundError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc
    except InvalidStatusTransitionError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc