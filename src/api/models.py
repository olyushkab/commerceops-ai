from pydantic import BaseModel

class MerchantResponse(BaseModel):
    merchant_id: str
    merchant_name: str
    country: str
    account_status: str

class ShipmentResponse(BaseModel):
    shipment_id: str
    product_id: str
    warehouse_id: str
    quantity_shipped: int

class InventoryResponse(BaseModel):
    inventory_id: str
    shipment_id: str
    quantity_received: int

class MissingInventoryResponse(BaseModel):
    shipment_id: str
    quantity_shipped: int
    quantity_received: int
    quantity_missing: int

class MerchantShipmentResponse(BaseModel):
    shipment_id: str
    product_id: str
    product_name: str
    warehouse_id: str
    quantity_shipped: int

class ListingResponse(BaseModel):
    listing_id: str
    product_id: str
    listing_status: str
    suppression_reason: str | None

class MerchantListingResponse(ListingResponse):
    product_name: str