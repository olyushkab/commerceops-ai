from fastapi.testclient import TestClient
from src.api.main import app

client = TestClient(app)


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
    assert response.status_code == 404
    assert response.json()["detail"] == "Merchant not found"


def test_retrieve_shipment():
    response = client.get("/shipments/SHP001")
    assert response.status_code == 200

    data = response.json()
    assert data["shipment_id"] == "SHP001"
    assert "quantity_shipped" in data


def test_retrieve_shipment_not_found():
    response = client.get("/shipments/SHP999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Shipment not found"


def test_retrieve_inventory():
    response = client.get("/inventory/SHP001")
    assert response.status_code == 200

    data = response.json()
    assert data["shipment_id"] == "SHP001"
    assert "quantity_received" in data


def test_retrieve_inventory_not_found():
    response = client.get("/inventory/SHP999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Inventory not found"


def test_retrieve_missing_inventory():
    response = client.get("/shipments/SHP001/missing")
    assert response.status_code == 200

    data = response.json()
    assert data["shipment_id"] == "SHP001"
    assert data["quantity_missing"] == (
        data["quantity_shipped"] - data["quantity_received"]
    )


def test_retrieve_missing_inventory_not_found():
    response = client.get("/shipments/SHP999/missing")
    assert response.status_code == 404
    assert response.json()["detail"] == "Shipment or inventory not found"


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
    assert response.status_code == 404
    assert response.json()["detail"] == "Merchant not found"

def test_retrieve_listing():
    response = client.get("/listings/P001")

    assert response.status_code == 200

    data = response.json()

    assert data["product_id"] == "P001"
    assert data["listing_status"] in ["active", "inactive"]
    assert "suppression_reason" in data


def test_retrieve_listing_not_found():
    response = client.get("/listings/P999")

    assert response.status_code == 404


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

    assert response.status_code == 404