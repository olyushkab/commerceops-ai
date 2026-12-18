import pandas as pd
from connection import get_connection

def load_merchants():
    merchants_df = pd.read_csv("data/processed/merchants.csv")
    connection = get_connection()
    cursor = connection.cursor()
    try:
        for _, row in merchants_df.iterrows():
            cursor.execute(
                "INSERT INTO merchants (merchant_id, merchant_name, country, account_status) VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                (row["merchant_id"],row["merchant_name"],row["country"],row["account_status"])
            )
        connection.commit()
    except Exception as error:
        connection.rollback()
        print(error)
        raise
    finally:
        cursor.close()
        connection.close()

def load_products():
    products_df = pd.read_csv("data/processed/products.csv")
    connection = get_connection()
    cursor = connection.cursor()
    try:
        for _,row in products_df.iterrows():
            cursor.execute(
                "INSERT INTO products (product_id, merchant_id, product_name, category, price) VALUES (%s,%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                (row["product_id"],row["merchant_id"],row["product_name"],row["category"],row["price"])
            )
        connection.commit() 
    except Exception as error:
        connection.rollback()
        print(error)
        raise
    finally:
        cursor.close()
        connection.close()

def load_shipments():
    shipments_df = pd.read_csv("data/processed/shipments.csv")
    connection = get_connection()
    cursor = connection.cursor()
    try:
        for _,row in shipments_df.iterrows():
            cursor.execute(
                "INSERT INTO shipments (shipment_id, product_id, warehouse_id, quantity_shipped) VALUES (%s,%s,%s,%s) ON CONFLICT DO NOTHING",
                (row["shipment_id"],row["product_id"],row["warehouse_id"],row["quantity_shipped"])
            )
        connection.commit()
    except Exception as error:
        connection.rollback()
        print(error)
        raise
    finally:
        cursor.close()
        connection.close()

def load_inventory():
    inventory_df = pd.read_csv("data/processed/inventory.csv")
    connection = get_connection()
    cursor = connection.cursor()
    try:
        for _,row in inventory_df.iterrows():
            cursor.execute(
                "INSERT INTO inventory (inventory_id,shipment_id,quantity_received) VALUES (%s,%s,%s) ON CONFLICT DO NOTHING",
                (row["inventory_id"],row["shipment_id"],row["quantity_received"])
            )
        connection.commit()
    except Exception as error:
        connection.rollback()
        print(error)
        raise
    finally:
        cursor.close()
        connection.close()
 
def load_listings():
    df = pd.read_csv("data/processed/listings.csv")
    connection = get_connection()
    cursor = connection.cursor()

    try:
        for _, row in df.iterrows():
            cursor.execute(
                """
                INSERT INTO listings (
                    listing_id,
                    product_id,
                    listing_status,
                    suppression_reason
                )
                VALUES (%s, %s, %s, %s)
                ON CONFLICT DO NOTHING
                """,
                (
                    row["listing_id"],
                    row["product_id"],
                    row["listing_status"],
                    None if pd.isna(row["suppression_reason"])
                    else row["suppression_reason"]
                )
            )

        connection.commit()
        print("Listings loaded successfully")

    except Exception:
        connection.rollback()
        raise

    finally:
        cursor.close()
        connection.close()

if __name__ == "__main__":
    load_merchants()
    load_products()
    load_shipments()
    load_inventory()
    load_listings()
    print("All data loaded successfully!")
