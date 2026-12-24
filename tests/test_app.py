import json
import pytest
from fastapi.testclient import TestClient

from app import create_app
from service import BusinessError, StockService


def test_service_direct():
    svc = StockService({"A": 3})
    assert svc.reserve("r1", "A", 2) == {"id": "r1"}
    assert svc.get_state() == {"available": {"A": 1}, "active_ids": ["r1"]}

    svc.cancel("r1")
    assert svc.get_state() == {"available": {"A": 3}, "active_ids": []}

    with pytest.raises(BusinessError) as err:
        svc.reserve("r1", "A", 1)
    assert err.value.status_code == 409
    assert err.value.code == "duplicate_id"


def test_control_scenario():
    client = TestClient(create_app())

    r = client.get("/state")
    assert r.status_code == 200
    assert r.json() == {"available": {"A": 5}, "active_ids": []}

    r = client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 5})
    assert r.status_code == 201
    assert r.json() == {"id": "r1"}

    r = client.post("/reservations", json={"id": "r2", "sku": "A", "quantity": 1})
    assert r.status_code == 409
    assert r.json() == {"detail": "insufficient_stock"}

    r = client.get("/state")
    assert r.json() == {"available": {"A": 0}, "active_ids": ["r1"]}

    r = client.delete("/reservations/r1")
    assert r.status_code == 204
    assert r.content == b""

    r = client.post("/reservations", json={"id": "r2", "sku": "A", "quantity": 1})
    assert r.status_code == 201
    assert r.json() == {"id": "r2"}

    r = client.get("/state")
    assert r.json() == {"available": {"A": 4}, "active_ids": ["r2"]}


def test_business_errors_and_order():
    client = TestClient(create_app())
    client.post("/reservations", json={"id": "r1", "sku": "A", "quantity": 2})

    # duplicate_id приоритетнее unknown_sku и invalid_quantity
    r = client.post("/reservations", json={"id": "r1", "sku": "NOPE", "quantity": 0})
    assert r.status_code == 409
    assert r.json() == {"detail": "duplicate_id"}

    # unknown_sku приоритетнее invalid_quantity
    r = client.post("/reservations", json={"id": "r2", "sku": "NOPE", "quantity": 0})
    assert r.status_code == 404
    assert r.json() == {"detail": "unknown_sku"}

    # invalid_quantity, при этом id r2 остался свободным
    r = client.post("/reservations", json={"id": "r2", "sku": "A", "quantity": 0})
    assert r.status_code == 422
    assert r.json() == {"detail": "invalid_quantity"}

    # отмена несуществующего резерва
    r = client.delete("/reservations/missing")
    assert r.status_code == 404
    assert r.json() == {"detail": "not_active"}

    # после всех отказов состояние не изменилось
    assert client.get("/state").json() == {"available": {"A": 3}, "active_ids": ["r1"]}

    # r2 можно использовать после отклонённых попыток
    r = client.post("/reservations", json={"id": "r2", "sku": "A", "quantity": 1})
    assert r.status_code == 201


def test_validation_errors():
    client = TestClient(create_app())

    r = client.post("/reservations", json={"id": "r1", "sku": "A"})
    assert r.status_code == 422

    r = client.post(
        "/reservations",
        content="{broken json",
        headers={"Content-Type": "application/json"},
    )
    assert r.status_code == 422


def test_custom_config_via_env(tmp_path, monkeypatch):
    cfg = tmp_path / "custom.json"
    cfg.write_text(json.dumps({"stock": {"B": 2}}), encoding="utf-8")
    monkeypatch.setenv("APP_CONFIG", str(cfg))

    client = TestClient(create_app())
    assert client.get("/state").json() == {"available": {"B": 2}, "active_ids": []}