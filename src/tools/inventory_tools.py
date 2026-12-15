from src.database.connection import get_connection
from psycopg.rows import dict_row

def execute_query(query,params,fetch_all=False):
    connection = get_connection()
    cursor = connection.cursor(row_factory=dict_row)
    try:
        cursor.execute(query,params)
        if fetch_all:
            return cursor.fetchall()
        else:
            return cursor.fetchone()
    except Exception as error:
        print(error)
        raise
    finally:
        cursor.close()
        connection.close()

def get_merchant(merchant_id):
    query = """
            SELECT merchant_id, merchant_name, country, account_status
            FROM merchants
            WHERE merchant_id = %s
            """
    return execute_query(query,(merchant_id,))

def get_shipment(shipment_id):
    query = """
            SELECT shipment_id, product_id, warehouse_id,quantity_shipped
            FROM shipments
            WHERE shipment_id = %s
            """
    return execute_query(query,(shipment_id,))

def get_inventory(shipment_id):
    query = """
            SELECT inventory_id, shipment_id, quantity_received
            FROM inventory
            WHERE shipment_id = %s
            """
    return execute_query(query,(shipment_id,))

def calculate_missing_inventory(shipment_id):
    query = """
            SELECT s.shipment_id, s.quantity_shipped, i.quantity_received, (quantity_shipped-quantity_received) as quantity_missing
            FROM shipments as s INNER JOIN inventory as i on s.shipment_id=i.shipment_id
            WHERE s.shipment_id = %s
            """
    return execute_query(query,(shipment_id,))

def get_merchant_shipments(merchant_id):
    query = """
            SELECT shipment_id, p.product_id, p.product_name, warehouse_id, quantity_shipped
            FROM merchants AS m INNER JOIN products AS p ON m.merchant_id=p.merchant_id
            INNER JOIN shipments AS s ON p.product_id=s.product_id
            WHERE m.merchant_id = %s
            """
    return execute_query(query,(merchant_id,),fetch_all=True)

if __name__ == "__main__":
    print(get_merchant("M001"))
    print(get_merchant("M999"))
    print(get_shipment("SHP001"))
    print(get_shipment("SHP999"))
    print(get_inventory("SHP003"))
    print(get_inventory("SHP999"))
    print(calculate_missing_inventory("SHP001"))
    print(calculate_missing_inventory("SHP999"))
    print(get_merchant_shipments("M001"))
    print(get_merchant_shipments("M999"))
