import requests
import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://127.0.0.1:8000"

def execute_request(endpoint: str):
    url = f"{BASE_URL}{endpoint}"
    api_key = os.getenv("COMMERCEOPS_SESSION_KEY", "")

    if not api_key:
        raise PermissionError("Merchant API key required.")

    response = requests.get(
        url,
        headers={"X-API-Key": api_key},
        timeout=10
    )
    response.raise_for_status()
    return response.json()

def fetch_merchant(merchant_id: str):
    return execute_request(f"/merchants/{merchant_id}")

def fetch_shipment(shipment_id: str):
    return execute_request(f"/shipments/{shipment_id}")

def fetch_inventory(shipment_id: str):
    return execute_request(f"/inventory/{shipment_id}")

def fetch_missing_inventory(shipment_id: str):
    return execute_request(f"/shipments/{shipment_id}/missing")

def fetch_merchant_shipments(merchant_id: str):
    return execute_request(f"/merchants/{merchant_id}/shipments")

def fetch_listing(product_id: str):
    return execute_request(f"/listings/{product_id}")

def fetch_merchant_listings(merchant_id: str):
    return execute_request(
        f"/merchants/{merchant_id}/listings"
    )


if __name__ == "__main__":
    print(fetch_merchant("M001"))
    print(fetch_shipment("SHP001"))
    print(fetch_inventory("SHP001"))
    print(fetch_missing_inventory("SHP001"))
    print(fetch_merchant_shipments("M001"))
    print(fetch_listing("P001"))
    print(fetch_merchant_listings("M001"))