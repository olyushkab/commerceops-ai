import pytest
import json

from src.database.connection import get_connection

from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


@pytest.fixture(autouse=True)
def configure_test_credentials(monkeypatch):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                "SELECT merchant_id FROM merchants"
            )
            merchant_ids = [row[0] for row in cursor.fetchall()]

    keys = {
        merchant: f"test-key-{merchant}"
        for merchant in merchant_ids
    }

    monkeypatch.setenv(
        "MERCHANT_API_KEYS",
        json.dumps(keys)
    )

    client.headers["X-API-Key"] = keys["M001"]


def authenticate_resource(field, resource_id):
    queries = {
        "shipment_id": """
            SELECT p.merchant_id
            FROM shipments s
            JOIN products p ON s.product_id = p.product_id
            WHERE s.shipment_id = %s
        """,
        "product_id": """
            SELECT merchant_id
            FROM products
            WHERE product_id = %s
        """
    }

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(queries[field], (resource_id,))
            merchant = cursor.fetchone()[0]

    client.headers["X-API-Key"] = f"test-key-{merchant}"



def test_health_check():
    response = client.get("/health")
    assert response.status_code == 200

    data = response.json()
    assert data["status"] == "healthy"
    assert data["service"] == "CommerceOps AI"


def test_retrieve_merchant():
    response = client.get("/merchants/M001")
    assert response.status_code == 200

    data = response.json()
    assert data["merchant_id"] == "M001"
    assert "merchant_name" in data


def test_retrieve_merchant_not_found():
    response = client.get("/merchants/M999")
    assert response.status_code == 403
    assert response.json()["detail"] == "Resource access denied"


def test_retrieve_shipment():
    authenticate_resource("shipment_id", "SHP001")
    response = client.get("/shipments/SHP001")
    assert response.status_code == 200

    data = response.json()
    assert data["shipment_id"] == "SHP001"
    assert "quantity_shipped" in data


def test_retrieve_shipment_not_found():
    response = client.get("/shipments/SHP999")
    assert response.status_code == 403
    assert response.json()["detail"] == "Resource access denied"


def test_retrieve_inventory():
    authenticate_resource("shipment_id", "SHP001")
    response = client.get("/inventory/SHP001")
    assert response.status_code == 200

    data = response.json()
    assert data["shipment_id"] == "SHP001"
    assert "quantity_received" in data


def test_retrieve_inventory_not_found():
    response = client.get("/inventory/SHP999")
    assert response.status_code == 403
    assert response.json()["detail"] == "Resource access denied"


def test_retrieve_missing_inventory():
    authenticate_resource("shipment_id", "SHP001")
    response = client.get("/shipments/SHP001/missing")
    assert response.status_code == 200

    data = response.json()
    assert data["shipment_id"] == "SHP001"
    assert data["quantity_missing"] == (
        data["quantity_shipped"] - data["quantity_received"]
    )


def test_retrieve_missing_inventory_not_found():
    response = client.get("/shipments/SHP999/missing")
    assert response.status_code == 403
    assert response.json()["detail"] == "Resource access denied"


def test_retrieve_merchant_shipments():
    response = client.get("/merchants/M001/shipments")
    assert response.status_code == 200

    data = response.json()
    assert isinstance(data, list)

    for shipment in data:
        assert "shipment_id" in shipment
        assert "product_name" in shipment


def test_retrieve_merchant_shipments_not_found():
    response = client.get("/merchants/M999/shipments")
    assert response.status_code == 403
    assert response.json()["detail"] == "Resource access denied"

def test_retrieve_listing():
    authenticate_resource("product_id", "P001")
    response = client.get("/listings/P001")

    assert response.status_code == 200

    data = response.json()

    assert data["product_id"] == "P001"
    assert data["listing_status"] in ["active", "inactive"]
    assert "suppression_reason" in data


def test_retrieve_listing_not_found():
    response = client.get("/listings/P999")

    assert response.status_code == 403


def test_retrieve_merchant_listings():
    response = client.get("/merchants/M001/listings")

    assert response.status_code == 200

    data = response.json()

    assert isinstance(data, list)
    assert len(data) > 0

    for listing in data:
        assert "listing_id" in listing
        assert "product_id" in listing
        assert "product_name" in listing
        assert "listing_status" in listing
        assert "suppression_reason" in listing


def test_retrieve_merchant_listings_not_found():
    response = client.get("/merchants/M999/listings")

    assert response.status_code == 403