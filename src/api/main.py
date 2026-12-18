from fastapi import FastAPI, HTTPException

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


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "CommerceOps AI"
    }


@app.get("/merchants/{merchant_id}", response_model=MerchantResponse)
def retrieve_merchant(merchant_id: str):
    result = get_merchant(merchant_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Merchant not found")

    return result


@app.get("/shipments/{shipment_id}", response_model=ShipmentResponse)
def retrieve_shipment(shipment_id: str):
    result = get_shipment(shipment_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Shipment not found")

    return result


@app.get("/inventory/{shipment_id}", response_model=InventoryResponse)
def retrieve_inventory(shipment_id: str):
    result = get_inventory(shipment_id)

    if result is None:
        raise HTTPException(status_code=404, detail="Inventory not found")

    return result


@app.get("/shipments/{shipment_id}/missing", response_model=MissingInventoryResponse)
def retrieve_missing_inventory(shipment_id: str):
    result = calculate_missing_inventory(shipment_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Shipment or inventory not found"
        )

    return result


@app.get("/merchants/{merchant_id}/shipments", response_model=list[MerchantShipmentResponse])
def retrieve_merchant_shipments(merchant_id: str):
    merchant = get_merchant(merchant_id)

    if merchant is None:
        raise HTTPException(status_code=404, detail="Merchant not found")

    result = get_merchant_shipments(merchant_id)

    return result

@app.get("/listings/{product_id}",
         response_model=ListingResponse)
def retrieve_listing(product_id: str):
    result = get_listing(product_id)

    if result is None:
        raise HTTPException(
            status_code=404,
            detail="Listing not found"
        )

    return result

@app.get("/merchants/{merchant_id}/listings",
         response_model=list[MerchantListingResponse])
def retrieve_merchant_listings(merchant_id: str):
    if get_merchant(merchant_id) is None:
        raise HTTPException(
            status_code=404,
            detail="Merchant not found"
        )

    return get_merchant_listings(merchant_id)