from dotenv import load_dotenv

import os
import json
import hmac

from src.database.connection import get_connection
from src.security.validation import (
    validate_id,
    validate_tool_arguments,
    TOOL_ARGUMENTS,
)


def authenticate(api_key: str) -> str:
    load_dotenv()
    configured_keys = json.loads(
        os.getenv("MERCHANT_API_KEYS", "{}")
    )

    if not api_key:
        raise PermissionError("Authentication required.")

    for merchant_id, expected_key in configured_keys.items():
        if (
            isinstance(expected_key, str)
            and expected_key
            and hmac.compare_digest(api_key, expected_key)
        ):
            validate_id("merchant_id", merchant_id)
            return merchant_id

    raise PermissionError("Invalid credentials.")


def owns_resource(
    merchant_id: str,
    field: str,
    resource_id: str
) -> bool:

    validate_id("merchant_id", merchant_id)
    validate_id(field, resource_id)

    if field == "merchant_id":
        return merchant_id == resource_id

    queries = {
        "product_id": """
            SELECT 1
            FROM products
            WHERE product_id = %s
            AND merchant_id = %s
        """,
        "shipment_id": """
            SELECT 1
            FROM shipments s
            JOIN products p
                ON s.product_id = p.product_id
            WHERE s.shipment_id = %s
            AND p.merchant_id = %s
        """,
    }

    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(
                queries[field],
                (resource_id, merchant_id)
            )
            return cursor.fetchone() is not None


def authorize_tool(
    merchant_id: str,
    tool_name: str,
    arguments: dict
) -> None:

    validate_tool_arguments(tool_name, arguments)

    field = TOOL_ARGUMENTS[tool_name]

    if not owns_resource(
        merchant_id,
        field,
        arguments[field]
    ):
        raise PermissionError("Resource access denied.")
