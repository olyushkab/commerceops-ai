from src.tools.inventory_tools import get_merchant, get_shipment, get_inventory, calculate_missing_inventory, get_merchant_shipments
from unittest.mock import patch

@patch("src.tools.inventory_tools.execute_query")
def test_get_merchant(mock_execute):
    mock_execute.return_value = {
        "merchant_id":"M001",
        "merchant_name":"Orange Inc"
    }
    result = get_merchant("M001")
    assert result["merchant_id"] == "M001"

def test_get_merchant():
    result = get_merchant("M001")
    assert result is not None
    assert result["merchant_id"] == "M001"
    assert "merchant_name" in result

def test_get_merchant_not_found():
    result = get_merchant("M999")
    assert result is None

def test_get_shipment():
    result = get_shipment("SHP001")
    assert result is not None
    assert result["shipment_id"] == "SHP001"
    assert "quantity_shipped" in result

def test_get_shipment_not_found():
    result = get_shipment("SHP999")
    assert result is None

def test_get_inventory():
    result = get_inventory("SHP003")
    assert result is not None
    assert result["shipment_id"] == "SHP003"
    assert "quantity_received" in result


def test_get_inventory_not_found():
    result = get_inventory("SHP999")
    assert result is None


def test_calculate_missing_inventory():
    result = calculate_missing_inventory("SHP001")
    assert result is not None
    assert result["shipment_id"] == "SHP001"
    assert result["quantity_missing"] == (
        result["quantity_shipped"] - result["quantity_received"]
    )


def test_calculate_missing_inventory_not_found():
    result = calculate_missing_inventory("SHP999")
    assert result is None


def test_get_merchant_shipments():
    result = get_merchant_shipments("M001")
    assert isinstance(result, list)

    for shipment in result:
        assert shipment["shipment_id"] is not None
        assert "product_name" in shipment


def test_get_merchant_shipments_not_found():
    result = get_merchant_shipments("M999")
    assert result == []
