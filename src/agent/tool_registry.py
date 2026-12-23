from src.tools.inventory_tools import (
    calculate_missing_inventory,
    get_merchant_shipments
)
from src.tools.listing_tools import get_listing
from src.rag.generation import diagnose_listing
from src.rag.embeddings import load_embedding_model


class ToolRegistry:

    def __init__(self):
        self.model = load_embedding_model()

        self.tools = {
            "calculate_missing_inventory": calculate_missing_inventory,
            "get_merchant_shipments": get_merchant_shipments,
            "get_listing": get_listing,
            "diagnose_listing": self.diagnose_listing
        }

    def diagnose_listing(self, product_id: str):
        return diagnose_listing(product_id, self.model)

    def execute_tool(self, tool_name: str, arguments: dict):
        if tool_name not in self.tools:
            raise ValueError(f"Unknown tool: {tool_name}")

        function = self.tools[tool_name]

        return function(**arguments)


if __name__ == "__main__":
    registry = ToolRegistry()

    result = registry.execute_tool(
        "calculate_missing_inventory",
        {"shipment_id": "SHP001"}
    )
    print(result)

    result = registry.execute_tool(
        "get_listing",
        {"product_id": "P001"}
    )
    print(result)