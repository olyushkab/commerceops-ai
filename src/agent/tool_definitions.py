TOOL_DEFINITIONS = [
    {
        "toolSpec": {
            "name": "calculate_missing_inventory",
            "description": (
                "Calculate missing inventory by comparing "
                "shipped and received quantities for a shipment."
            ),
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "shipment_id": {
                            "type": "string",
                            "description": "Unique shipment ID, e.g. SHP001"
                        }
                    },
                    "required": ["shipment_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "get_merchant_shipments",
            "description": (
                "Retrieve all shipments associated with a merchant, "
                "including products, warehouses and shipped quantities."
            ),
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "merchant_id": {
                            "type": "string",
                            "description": "Unique merchant ID, e.g. M001"
                        }
                    },
                    "required": ["merchant_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "get_listing",
            "description": (
                "Retrieve a product listing, including its current "
                "status and suppression reason, if applicable."
            ),
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "string",
                            "description": "Unique product ID, e.g. P001"
                        }
                    },
                    "required": ["product_id"]
                }
            }
        }
    },
    {
        "toolSpec": {
            "name": "diagnose_listing",
            "description": (
                "Investigate why a product listing is inactive and "
                "provide policy-based resolution steps with citations."
            ),
            "inputSchema": {
                "json": {
                    "type": "object",
                    "properties": {
                        "product_id": {
                            "type": "string",
                            "description": "Unique product ID, e.g. P001"
                        }
                    },
                    "required": ["product_id"]
                }
            }
        }
    }
]

INVESTIGATION_TOOL = {
    "toolSpec": {
        "name": "submit_investigation",
        "description": (
            "Request a missing inventory investigation for a shipment. "
            "Use only when the merchant requests an investigation. "
            "Submission requires human approval."
        ),
        "inputSchema": {
            "json": {
                "type": "object",
                "properties": {
                    "shipment_id": {
                        "type": "string",
                        "description": "The shipment identifier."
                    }
                },
                "required": ["shipment_id"]
            }
        }
    }
}