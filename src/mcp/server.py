import os

from src.security.auth import authenticate, authorize_tool
from src.security.audit import audit_event


def secure_access(tool_name, arguments):
    merchant_id = authenticate(
        os.getenv("COMMERCEOPS_SESSION_KEY", "")
    )

    try:
        authorize_tool(merchant_id, tool_name, arguments)
    except (PermissionError, ValueError):
        audit_event(
            "mcp_authorization",
            merchant_id,
            tool_name,
            "denied"
        )
        raise PermissionError("Resource access denied.")

    audit_event(
        "mcp_authorization",
        merchant_id,
        tool_name,
        "allowed"
    )



from mcp.server import MCPServer
from src.tools.inventory_tools import (
    get_inventory,
    get_merchant,
    get_shipment,
    calculate_missing_inventory,
    get_merchant_shipments
)
from src.tools.listing_tools import (
    get_listing,
    get_merchant_listings
)

# Create MCP server
mcp = MCPServer("CommerceOps")


@mcp.tool()
def get_merchant_info(merchant_id: str) -> dict:
    """Retrieve merchant information using the merchant ID."""
    secure_access("get_merchant_info", {"merchant_id": merchant_id})
    return get_merchant(merchant_id)


@mcp.tool()
def get_shipment_info(shipment_id: str) -> dict:
    """Retrieve shipment information using the shipment ID."""
    secure_access("get_shipment_info", {"shipment_id": shipment_id})
    return get_shipment(shipment_id)


@mcp.tool()
def get_inventory_info(shipment_id: str) -> dict:
    """Retrieve inventory information using the shipment ID."""
    secure_access("get_inventory_info", {"shipment_id": shipment_id})
    return get_inventory(shipment_id)


@mcp.tool()
def calculate_shipment_missing_inventory(shipment_id: str) -> dict:
    """Calculate how many units are missing from a shipment."""
    secure_access("calculate_shipment_missing_inventory", {"shipment_id": shipment_id})
    return calculate_missing_inventory(shipment_id)

@mcp.tool()
def get_merchant_shipment_info(merchant_id: str) -> list:
    """Retrieve all shipments belonging to a merchant."""
    secure_access("get_merchant_shipment_info", {"merchant_id": merchant_id})
    return get_merchant_shipments(merchant_id)


@mcp.tool()
def get_product_listing(product_id: str) -> dict | None:
    """Retrieve listing status and suppression reason for a product."""
    secure_access("get_product_listing", {"product_id": product_id})
    return get_listing(product_id)


@mcp.tool()
def get_merchant_listing_info(merchant_id: str) -> list:
    """Retrieve all product listings belonging to a merchant."""
    secure_access("get_merchant_listing_info", {"merchant_id": merchant_id})
    return get_merchant_listings(merchant_id)

if __name__ == "__main__":
    mcp.run(transport="stdio")
