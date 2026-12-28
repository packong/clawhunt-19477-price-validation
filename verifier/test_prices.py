"""Behavioural verifier for the product price service.

Only public HTTP behaviour is asserted. BACKEND_DIR selects which
implementation is under test (buggy baseline or reference solution).
"""
import importlib
import os
import sys

import pytest
from fastapi.testclient import TestClient

BACKEND_DIR = os.environ.get(
    "BACKEND_DIR",
    os.path.join(os.path.dirname(__file__), "..", "backend"),
)
sys.path.insert(0, os.path.abspath(BACKEND_DIR))
for name in ("main", "models"):
    sys.modules.pop(name, None)
main = importlib.import_module("main")


@pytest.fixture()
def client():
    # Reload the application module so each test starts from the
    # application's own initial state, without touching any internal
    # storage variables of the implementation under test.
    importlib.reload(main)
    return TestClient(main.app)


def create(client, name="Widget", list_price=100.0, discount_price=80.0):
    return client.post(
        "/products",
        json={
            "name": name,
            "list_price": list_price,
            "discount_price": discount_price,
        },
    )


def test_reject_discount_above_list(client):
    response = create(client, list_price=100.0, discount_price=120.0)
    assert response.status_code == 422


def test_accept_equal_and_lower(client):
    equal = create(client, name="Equal", list_price=50.0, discount_price=50.0)
    assert equal.status_code == 201
    lower = create(client, name="Lower", list_price=50.0, discount_price=49.99)
    assert lower.status_code == 201
    assert lower.json()["discount_price"] == 49.99


def test_update_returns_fresh_price(client):
    created = create(client).json()
    updated = client.put(
        f"/products/{created['id']}",
        json={"name": "Widget", "list_price": 100.0, "discount_price": 60.0},
    )
    assert updated.status_code == 200
    assert updated.json()["discount_price"] == 60.0
    fetched = client.get(f"/products/{created['id']}")
    assert fetched.json()["discount_price"] == 60.0
    # Partial update: lowering only list_price below the stored
    # discount_price (60) must be rejected on the merged values.
    merged_invalid = client.put(
        f"/products/{created['id']}", json={"list_price": 50.0}
    )
    assert merged_invalid.status_code == 422
    still = client.get(f"/products/{created['id']}")
    assert still.json()["list_price"] == 100.0
    assert still.json()["discount_price"] == 60.0


def test_negative_and_zero_price(client):
    # Zero is a legal price (free product); negative prices are not.
    assert create(client, list_price=0.0, discount_price=0.0).status_code == 201
    assert create(client, list_price=10.0, discount_price=0.0).status_code == 201
    assert create(client, list_price=-10.0, discount_price=-5.0).status_code == 422
    assert create(client, list_price=10.0, discount_price=-1.0).status_code == 422


def test_second_product_isolation(client):
    first = create(client, name="First", list_price=100.0, discount_price=80.0).json()
    second = create(client, name="Second", list_price=200.0, discount_price=150.0).json()
    fetched_first = client.get(f"/products/{first['id']}").json()
    fetched_second = client.get(f"/products/{second['id']}").json()
    assert fetched_first["name"] == "First"
    assert fetched_first["discount_price"] == 80.0
    assert fetched_second["name"] == "Second"
    assert fetched_second["discount_price"] == 150.0
