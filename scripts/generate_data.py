# Import the random module
import random
import pandas as pd

# Define a function called generate_merchants
# It should accept one parameter: num_merchants
def generate_merchants(num_of_merchants:int)->list:
    # Create an empty list to store merchant records
    merchants_list = []
    # Create a list of 5 fictional business names
    business_names = ["Orange Inc","Space Inc", "Planet Inc","Baloon Inc","Happiness Inc"]
    # Create a list of countries: US, UK, DE
    countries_list = ["US", "UK", "DE","IT","CA"]
    # Create a list of account statuses: active, suspended
    account_statuses = ["active", "suspended","closed"]
    # Loop num_merchants times
    for i in range(num_of_merchants):
        # Create a dictionary containing:
        merchant = {}
        # merchant_id: unique ID (M001, M002, etc.)
        merchant["merchant_id"]= f"M{i+1:03d}"
        # merchant_name: randomly selected business name
        merchant["merchant_name"] = random.choice(business_names)
        # country: randomly selected country
        merchant["country"] = random.choice(countries_list)
        # account_status: randomly selected status
        merchant["account_status"] = random.choice(account_statuses)
        # Append the dictionary to the merchant list
        merchants_list.append(merchant)
    # Return the merchant list
    return merchants_list

# Define a function called generate_products
# Accept two parameters: num_products and merchants
def generate_products(num_products:int, merchants:list)->list:
    # Create an empty list to store product records
    products_list = []
    # Create a list of 10 fictional product names
    product_names = ["tail","ellegance","factor","faith","stand","star","mars","calf","kandle","tree"]
    # Create a list of product categories:
    # Electronics, Home, Clothing, Beauty, Sports
    product_categories = ["Electronics", "Home", "Clothing", "Beauty", "Sports"]
    # Loop num_products times
    for i in range(num_products):
        # Randomly select an existing merchant
        # from the merchants list
        merchant = random.choice(merchants)
        # Create a dictionary containing:
        # product_id: unique ID (P001, P002, etc.)
        # merchant_id: ID of the selected merchant
        # product_name: randomly selected product name
        # category: randomly selected category
        # price: random decimal between 10 and 500
        # Round the price to two decimal places
        product = {}
        product["product_id"]= f"P{i+1:03d}"
        product["merchant_id"] = merchant["merchant_id"]
        product["product_name"] = random.choice(product_names)
        product["category"] = random.choice(product_categories)
        product["price"] = round(random.uniform(10,500),2)
        # Append the dictionary to the products list
        products_list.append(product)
    # Return the products list
    return products_list

# Define a function called generate_shipments
# Accept two parameters: num_shipments and products
def generate_shipments(num_shipments:int,products:list)->list:
    # Create an empty list to store shipment records
    shipments_list = []
    # Create a list of 5 fictional warehouse IDs
    warehouse_ids = ["HDIK","DHEDH","EHJF","HGDUD","DBNDJ"]
    # Loop num_shipments times
    for i in range(num_shipments):
        # Randomly select an existing product
        product = random.choice(products)
        # Create a dictionary containing:
        shipment = {}
        # shipment_id: unique ID (SHP001, SHP002, etc.)
        shipment["shipment_id"]= f"SHP{i+1:03d}"
        # merchant_id: merchant ID from the selected product
        shipment["merchant_id"] = product["merchant_id"]
        # product_id: ID of the selected product
        shipment["product_id"] = product["product_id"]
        # warehouse_id: randomly selected warehouse
        shipment["warehouse_id"] = random.choice(warehouse_ids)
        # quantity_shipped: random integer between 10 and 500
        shipment["quantity_shipped"] = random.randint(10,500)
        # Append the dictionary to the shipments list
        shipments_list.append(shipment)
    # Return the shipments list
    return shipments_list

# Define a function called generate_inventory
# Accept one parameter: shipments
def generate_inventory(shipments):
    # Create an empty list to store inventory records
    inventory_records = []
    # Loop through each shipment in the shipments list
    for i, shipment in enumerate(shipments):
        # Create an empty inventory dictionary
        record = {}
        # inventory_id: unique ID (INV001, INV002, etc.)
        record["inventory_id"] = f"INV{i+1:03d}"
        # shipment_id: ID from the current shipment
        record["shipment_id"] = shipment["shipment_id"]
        # product_id: product ID from the current shipment
        record["product_id"] = shipment["product_id"]
        # warehouse_id: warehouse ID from the current shipment
        record["warehouse_id"] = shipment["warehouse_id"]
        # quantity_received:
        # In 80% of cases, receive the full shipped quantity
        # In 20% of cases, receive fewer units than shipped
        # For incomplete shipments, randomly subtract
        # between 1 and 10 units
        if random.random()<0.8:
            record["quantity_received"] = shipment["quantity_shipped"]
        else:
            record["quantity_received"] = shipment["quantity_shipped"] - random.randint(1,10)
        # Append the dictionary to the inventory list
        inventory_records.append(record)
    # Return the inventory list 
    return inventory_records

# Define a function called export_to_csv
# Accept two parameters: records and filename
def export_to_csv(records,filename):
    # Convert the list of dictionaries into a pandas DataFrame
    df = pd.DataFrame(records)
    # Construct the file path inside data/raw/
    file_path = f"data/raw/{filename}"
    # Save the DataFrame as a CSV file
    df.to_csv(file_path,index=False)
    # Do not include the DataFrame index
    # Print a confirmation that the file was saved
    print(f"{filename} has been saved")

# Call the function to generate 15 merchants
synthetic_merchants = generate_merchants(15)
products = generate_products(30,synthetic_merchants)
shipments = generate_shipments(50,products)
inventory = generate_inventory(shipments)


# Call export_to_csv to save merchants to merchants.csv
export_to_csv(synthetic_merchants,"merchants.csv")
# Call export_to_csv to save products to products.csv
export_to_csv(products,"products.csv")
# Call export_to_csv to save shipments to shipments.csv
export_to_csv(shipments,"shipments.csv")
# Call export_to_csv to save inventory to inventory.csv
export_to_csv(inventory,"inventory.csv")