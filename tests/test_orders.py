from fastapi.testclient import TestClient

from app.main import app
import app.api.orders as orders_module


client = TestClient(app)


def test_create_order_success(monkeypatch):
    monkeypatch.setattr(orders_module, "publish_event", lambda event: None)

    response = client.post("/orders/", json={
        "customer_id": "CUST-TEST-101",
        "items": [{"product": "Keyboard", "quantity": 1}],
        "total_amount": 1500,
        "language": "en"
    })

    assert response.status_code == 200
    assert response.json()["message"] == "Order created successfully"
    assert response.json()["language"] == "en"
    assert response.json()["order_id"].startswith("ORD-")


def test_create_order_hindi(monkeypatch):
    monkeypatch.setattr(orders_module, "publish_event", lambda event: None)

    response = client.post("/orders/", json={
        "customer_id": "CUST-TEST-102",
        "items": [],
        "total_amount": 500,
        "language": "hi"
    })

    assert response.status_code == 200
    assert response.json()["message"] == "ऑर्डर सफलतापूर्वक बनाया गया"


def test_invalid_language():
    response = client.post("/orders/", json={
        "customer_id": "CUST-TEST-103",
        "items": [],
        "total_amount": 500,
        "language": "fr"
    })

    assert response.status_code == 422


def test_invalid_total_amount():
    response = client.post("/orders/", json={
        "customer_id": "CUST-TEST-104",
        "items": [],
        "total_amount": 0,
        "language": "en"
    })

    assert response.status_code == 422
