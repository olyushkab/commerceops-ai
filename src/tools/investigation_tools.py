from src.database.connection import get_connection
from src.tools.inventory_tools import calculate_missing_inventory

from psycopg.rows import dict_row


def submit_investigation(shipment_id: str) -> dict:

    inventory = calculate_missing_inventory(shipment_id)

    if not inventory:
        raise ValueError("Shipment not found.")

    quantity_missing = inventory["quantity_missing"]

    if quantity_missing <= 0:
        raise ValueError(
            "Cannot investigate a shipment with no missing inventory."
        )

    with get_connection() as conn:

        with conn.cursor(row_factory=dict_row) as cursor:

            cursor.execute(
                """
                INSERT INTO investigations (
                    shipment_id,
                    quantity_missing
                )
                VALUES (%s, %s)
                ON CONFLICT (shipment_id) DO NOTHING
                RETURNING
                    investigation_id,
                    shipment_id,
                    quantity_missing,
                    status
                """,
                (shipment_id, quantity_missing)
            )

            result = cursor.fetchone()

            if result is None:

                cursor.execute(
                    """
                    SELECT
                        investigation_id,
                        shipment_id,
                        quantity_missing,
                        status
                    FROM investigations
                    WHERE shipment_id = %s
                    """,
                    (shipment_id,)
                )

                result = cursor.fetchone()

            return result