import re

MAX_INPUT_LENGTH = 4000

TOOL_ARGUMENTS = {
    "get_merchant_info": "merchant_id",
    "get_shipment_info": "shipment_id",
    "get_inventory_info": "shipment_id",
    "calculate_shipment_missing_inventory": "shipment_id",
    "get_merchant_shipment_info": "merchant_id",
    "get_product_listing": "product_id",
    "get_merchant_listing_info": "merchant_id",
    "diagnose_listing": "product_id",
    "submit_investigation": "shipment_id",
}

ID_PATTERNS = {
    "merchant_id": r"M\d{3}",
    "shipment_id": r"SHP\d{3}",
    "product_id": r"P\d{3}",
}


def validate_question(question: str) -> str:
    if not isinstance(question, str):
        raise ValueError("Question must be a string.")

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    if len(question) > MAX_INPUT_LENGTH:
        raise ValueError("Question exceeds maximum length.")

    return question


def validate_id(field: str, value: str) -> None:
    pattern = ID_PATTERNS.get(field)

    if (
        not pattern
        or not isinstance(value, str)
        or not re.fullmatch(pattern, value)
    ):
        raise ValueError(f"Invalid {field}.")


def validate_tool_arguments(
    tool_name: str,
    arguments: dict
) -> None:

    if tool_name not in TOOL_ARGUMENTS:
        raise PermissionError("Tool is not allowed.")

    required_field = TOOL_ARGUMENTS[tool_name]

    if (
        not isinstance(arguments, dict)
        or set(arguments) != {required_field}
    ):
        raise ValueError("Invalid tool arguments.")

    validate_id(
        required_field,
        arguments[required_field]
    )
