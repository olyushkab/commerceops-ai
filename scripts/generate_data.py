import random
import pandas as pd

def generate_merchants(num_of_merchants:int)->list:
    merchants_list = []
    business_names = ["Orange Inc","Space Inc", "Planet Inc","Baloon Inc","Happiness Inc"]
    countries_list = ["US", "UK", "DE","IT","CA"]
    account_statuses = ["active", "suspended","closed"]
    for i in range(num_of_merchants):
        merchant = {}
        merchant["merchant_id"]= f"M{i+1:03d}"
        merchant["merchant_name"] = random.choice(business_names)
        merchant["country"] = random.choice(countries_list)
        merchant["account_status"] = random.choice(account_statuses)
        merchants_list.append(merchant)
    return merchants_list

def generate_products(num_products:int, merchants:list)->list:
    products_list = []
    product_names = ["tail","ellegance","factor","faith","stand","star","mars","calf","kandle","tree"]
    product_categories = ["Electronics", "Home", "Clothing", "Beauty", "Sports"]
    for i in range(num_products):
        merchant = random.choice(merchants)
        product = {}
        product["product_id"]= f"P{i+1:03d}"
        product["merchant_id"] = merchant["merchant_id"]
        product["product_name"] = random.choice(product_names)
        product["category"] = random.choice(product_categories)
        product["price"] = round(random.uniform(10,500),2)
        products_list.append(product)
    return products_list

def generate_shipments(num_shipments:int,products:list)->list:
    shipments_list = []
    warehouse_ids = ["HDIK","DHEDH","EHJF","HGDUD","DBNDJ"]
    for i in range(num_shipments):
        product = random.choice(products)
        shipment = {}
        shipment["shipment_id"]= f"SHP{i+1:03d}"
        shipment["merchant_id"] = product["merchant_id"]
        shipment["product_id"] = product["product_id"]
        shipment["warehouse_id"] = random.choice(warehouse_ids)
        shipment["quantity_shipped"] = random.randint(10,500)
        shipments_list.append(shipment)
    return shipments_list

def generate_inventory(shipments):
    inventory_records = []
    for i, shipment in enumerate(shipments):
        record = {}
        record["inventory_id"] = f"INV{i+1:03d}"
        record["shipment_id"] = shipment["shipment_id"]
        record["product_id"] = shipment["product_id"]
        record["warehouse_id"] = shipment["warehouse_id"]
        if random.random()<0.8:
            record["quantity_received"] = shipment["quantity_shipped"]
        else:
            record["quantity_received"] = shipment["quantity_shipped"] - random.randint(1,10)
        inventory_records.append(record)
    return inventory_records

def generate_listings(products: list) -> list:
    listings = []

    suppression_reasons = [
        "missing_image",
        "invalid_product_title",
        "missing_product_description",
        "restricted_product"
    ]

    for i, product in enumerate(products):
        listing_status = (
            "active" if random.random() < 0.7 else "inactive"
        )

        suppression_reason = (
            random.choice(suppression_reasons)
            if listing_status == "inactive"
            else None
        )

        listing = {
            "listing_id": f"L{i+1:03d}",
            "product_id": product["product_id"],
            "listing_status": listing_status,
            "suppression_reason": suppression_reason
        }

        listings.append(listing)

    return listings

def export_to_csv(records,filename):
    df = pd.DataFrame(records)
    file_path = f"data/raw/{filename}"
    df.to_csv(file_path,index=False)
    print(f"{filename} has been saved")

synthetic_merchants = generate_merchants(15)
products = generate_products(30,synthetic_merchants)
shipments = generate_shipments(50,products)
inventory = generate_inventory(shipments)
listings = generate_listings(products)

export_to_csv(synthetic_merchants,"merchants.csv")
export_to_csv(products,"products.csv")
export_to_csv(shipments,"shipments.csv")
export_to_csv(inventory,"inventory.csv")
export_to_csv(listings, "listings.csv")
