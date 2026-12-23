from src.tools.listing_tools import (
    get_listing,
    get_merchant_listings
)


def test_get_listing():
    result = get_listing("P001")

    assert result is not None
    assert result["product_id"] == "P001"
    assert result["listing_status"] in ["active", "inactive"]


def test_get_listing_not_found():
    assert get_listing("P999") is None


def test_get_merchant_listings():
    result = get_merchant_listings("M001")

    assert isinstance(result, list)
    assert len(result) > 0

    for listing in result:
        assert "listing_id" in listing
        assert "product_id" in listing
        assert "product_name" in listing
        assert "listing_status" in listing
        assert "suppression_reason" in listing


def test_get_merchant_listings_not_found():
    assert get_merchant_listings("M999") == []


def test_listing_status_consistency():
    result = get_listing("P001")

    if result["listing_status"] == "active":
        assert result["suppression_reason"] is None
    else:
        assert result["suppression_reason"] is not None