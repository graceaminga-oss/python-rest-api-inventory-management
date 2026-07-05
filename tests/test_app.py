import pytest
import app as inventory_app


# Fixtures

@pytest.fixture(autouse=True)
def reset_inventory():
    backup_inventory = [item.copy() for item in inventory_app.inventory]
    backup_next_id = inventory_app.NEXT_ID

    yield

    inventory_app.inventory[:] = backup_inventory
    inventory_app.NEXT_ID = backup_next_id


@pytest.fixture
def client():
    inventory_app.app.config["TESTING"] = True

    with inventory_app.app.test_client() as client:
        yield client


# Mock Response

class MockResponse:
    def __init__(self, json_data, status_code=200):
        self._json = json_data
        self.status_code = status_code

    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception("HTTP Error")

    def json(self):
        return self._json


# GET Tests

def test_get_inventory(client):
    response = client.get("/inventory")

    assert response.status_code == 200

    data = response.get_json()

    assert "inventory" in data
    assert isinstance(data["inventory"], list)
    assert len(data["inventory"]) == 2


def test_get_inventory_item(client):
    response = client.get("/inventory/1")

    assert response.status_code == 200

    data = response.get_json()

    assert data["id"] == 1
    assert data["product_name"] == "Organic Almond Milk"


def test_get_inventory_item_not_found(client):
    response = client.get("/inventory/999")

    assert response.status_code == 404

    data = response.get_json()

    assert data["error"] == "Item not found"


# POST Tests

def test_add_inventory_item(monkeypatch, client):

    external_product = {
        "code": "1234567890123",
        "product_name": "Test Product",
        "brands": "Test Brand",
        "ingredients_text": "Water, Sugar",
        "quantity": "500ml"
    }

    def fake_get(url, headers=None, params=None, timeout=None):
        return MockResponse({
            "status": 1,
            "product": external_product
        })

    monkeypatch.setattr(inventory_app.requests, "get", fake_get)

    payload = {
        "barcode": "1234567890123",
        "price": 4.50,
        "stock": 20
    }

    response = client.post("/inventory", json=payload)

    assert response.status_code == 201

    item = response.get_json()

    assert item["barcode"] == "1234567890123"
    assert item["product_name"] == "Test Product"
    assert item["brands"] == "Test Brand"
    assert item["price"] == 4.5
    assert item["stock"] == 20


# PATCH Tests

def test_update_inventory_item(client):

    payload = {
        "price": 5.00,
        "stock": 30
    }

    response = client.patch("/inventory/1", json=payload)

    assert response.status_code == 200

    item = response.get_json()

    assert item["price"] == 5.0
    assert item["stock"] == 30


# DELETE Tests

def test_delete_inventory_item(client):

    response = client.delete("/inventory/1")

    assert response.status_code == 200

    data = response.get_json()

    assert data["message"] == "Item deleted successfully."


# External API Tests

def test_fetch_external_product(monkeypatch, client):

    external_product = {
        "product_name": "Search Product",
        "brands": "Search Brand"
    }

    def fake_get(url, headers=None, params=None, timeout=None):
        return MockResponse({
            "products": [external_product]
        })

    monkeypatch.setattr(inventory_app.requests, "get", fake_get)

    response = client.get(
        "/inventory/fetch",
        query_string={"name": "Search Product"}
    )

    assert response.status_code == 200

    data = response.get_json()

    assert data["product_name"] == "Search Product"
    assert data["brands"] == "Search Brand"


def test_query_openfoodfacts_not_found(monkeypatch):

    def fake_get(url, headers=None, params=None, timeout=None):
        return MockResponse({
            "status": 0,
            "product": None
        })

    monkeypatch.setattr(inventory_app.requests, "get", fake_get)

    result = inventory_app.query_openfoodfacts(
        barcode="0000000000000"
    )

    assert result is None