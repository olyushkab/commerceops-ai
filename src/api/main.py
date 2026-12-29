from fastapi import FastAPI, HTTPException, Depends
from fastapi.security import APIKeyHeader
from src.security.auth import authenticate, authorize_tool
from src.security.audit import audit_event

from src.tools.inventory_tools import (
    get_merchant,
    get_shipment,
    get_inventory,
    calculate_missing_inventory,
    get_merchant_shipments
)
from src.tools.listing_tools import (
    get_listing,
    get_merchant_listings
)
from src.api.models import (
    MerchantResponse,
    ShipmentResponse,
    InventoryResponse,
    MissingInventoryResponse,
    MerchantShipmentResponse,
    ListingResponse,
    MerchantListingResponse
)

app = FastAPI(title="CommerceOps AI", version="1.0.0")


api_key_header = APIKeyHeader(
    name="X-API-Key",
    auto_error=False
)


def authenticated_merchant(
    api_key: str = Depends(api_key_header)
) -> str:
    try:
        return authenticate(api_key)
    except PermissionError:
        raise HTTPException(
            status_code=401,
            detail="Invalid or missing credentials"
        )


def check_access(merchant, tool, arguments):
    try:
        authorize_tool(merchant, tool, arguments)
    except ValueError:
        raise HTTPException(
            status_code=400,
            detail="Invalid resource identifier"
        )
    except PermissionError:
        audit_event("api_authorization", merchant, tool, "denied")
        raise HTTPException(
            status_code=403,
            detail="Resource access denied"
        )

    audit_event("api_authorization", merchant, tool, "allowed")


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "CommerceOps AI"
    }


@app.get("/merchants/{merchant_id}", response_model=MerchantResponse)
def retrieve_merchant(
    merchant_id: str,
    merchant: str = Depends(authenticated_merchant)
):
    check_access(
        merchant,
        "get_merchant_info",
        {"merchant_id": merchant_id}
    )
    result = get_merchant(merchant_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Merchant not found")

    return result


@app.get("/shipments/{shipment_id}", response_model=ShipmentResponse)
def retrieve_shipment(
    shipment_id: str,
    merchant: str = Depends(authenticated_merchant)
):
    check_access(
        merchant,
        "get_shipment_info",
        {"shipment_id": shipment_id}
    )
    result = get_shipment(shipment_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Shipment not found")

    return result


@app.get("/inventory/{shipment_id}", response_model=InventoryResponse)
def retrieve_inventory(
    shipment_id: str,
    merchant: str = Depends(authenticated_merchant)
):
    check_access(
        merchant,
        "get_inventory_info",
        {"shipment_id": shipment_id}
    )
    result = get_inventory(shipment_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Inventory not found")

    return result


@app.get("/shipments/{shipment_id}/missing", response_model=MissingInventoryResponse)
def retrieve_missing_inventory(
    shipment_id: str,
    merchant: str = Depends(authenticated_merchant)
):
    check_access(
        merchant,
        "calculate_shipment_missing_inventory",
        {"shipment_id": shipment_id}
    )
    result = calculate_missing_inventory(shipment_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment or inventory not found"
        )

    return result


@app.get("/merchants/{merchant_id}/shipments", response_model=list[MerchantShipmentResponse])
def retrieve_merchant_shipments(
    merchant_id: str,
    merchant: str = Depends(authenticated_merchant)
):
    check_access(
        merchant,
        "get_merchant_shipment_info",
        {"merchant_id": merchant_id}
    )
    merchant = get_merchant(merchant_id)

    if merchant is None:
        raise HTTPException(status_code=404, detail="Merchant not found")

    result = get_merchant_shipments(merchant_id)

    return result

@app.get("/listings/{product_id}",
         response_model=ListingResponse)
def retrieve_listing(
    product_id: str,
    merchant: str = Depends(authenticated_merchant)
):
    check_access(
        merchant,
        "get_product_listing",
        {"product_id": product_id}
    )
    result = get_listing(product_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Listing not found"
        )

    return result

@app.get("/merchants/{merchant_id}/listings",
         response_model=list[MerchantListingResponse])
def retrieve_merchant_listings(
    merchant_id: str,
    merchant: str = Depends(authenticated_merchant)
):
    check_access(
        merchant,
        "get_merchant_listing_info",
        {"merchant_id": merchant_id}
    )
    if get_merchant(merchant_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Merchant not found"
        )

    return get_merchant_listings(merchant_id)