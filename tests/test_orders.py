"""Тесты API. PostgreSQL не нужен: заказы хранятся в памяти."""
from datetime import datetime

import pytest
from fastapi.testclient import TestClient

from app import routes
from app.main import app
from app.repository import DuplicateTrackingError

ORDER = {
    "tracking_number": "trk-0001",
    "receiver_name": "Аяна",
    "city": "Bishkek",
    "weight_kg": 1.5,
}


class InMemoryRepository:
    def __init__(self):
        self.rows = {}

    def get_all(self):
        return list(self.rows.values())

    def get_by_tracking(self, tracking_number):
        return self.rows.get(tracking_number.strip().upper())

    def create(self, order):
        if order.tracking_number in self.rows:
            raise DuplicateTrackingError("already exists")
        row = {
            "id": len(self.rows) + 1,
            **order.model_dump(),
            "status": "created",
            "created_at": datetime.now(),
        }
        self.rows[order.tracking_number] = row
        return row

    def update_status(self, tracking_number, status):
        row = self.get_by_tracking(tracking_number)
        row["status"] = status
        return row


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(routes.service, "repository", InMemoryRepository())
    return TestClient(app)


def test_create_order_and_list_it(client):
    response = client.post("/orders", json=ORDER)

    assert response.status_code == 201
    assert response.json()["tracking_number"] == "TRK-0001"
    assert response.json()["status"] == "created"
    assert [o["tracking_number"] for o in client.get("/orders").json()] == ["TRK-0001"]


def test_duplicate_tracking_number_is_rejected(client):
    client.post("/orders", json=ORDER)

    assert client.post("/orders", json=ORDER).status_code == 400
    assert len(client.get("/orders").json()) == 1


def test_status_follows_allowed_order(client):
    client.post("/orders", json=ORDER)
    url = "/orders/TRK-0001/status"

    assert client.patch(url, json={"status": "delivered"}).status_code == 400
    assert client.patch(url, json={"status": "in_transit"}).json()["status"] == "in_transit"
    assert client.patch(url, json={"status": "delivered"}).json()["status"] == "delivered"
    assert client.patch(url, json={"status": "cancelled"}).status_code == 400


def test_unknown_order_returns_404(client):
    response = client.patch("/orders/NOPE/status", json={"status": "in_transit"})

    assert response.status_code == 404


@pytest.mark.parametrize("weight, price", [(2.5, 250.0), (20, 950.0), (21, 1090.0)])
def test_estimate_price(client, weight, price):
    response = client.get("/orders/estimate", params={"weight_kg": weight})

    assert response.status_code == 200
    assert response.json()["estimated_price"] == price
