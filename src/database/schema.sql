-- Create the merchants table
CREATE table merchants(
    merchant_id TEXT PRIMARY KEY,
    merchant_name TEXT NOT NULL,
    country TEXT NOT NULL,
    account_status TEXT NOT NULL CHECK (account_status IN ('active','suspended','closed'))
);

-- Create the products table
CREATE table products(
    product_id TEXT PRIMARY KEY,
    merchant_id TEXT NOT NULL REFERENCES merchants(merchant_id),
    product_name TEXT NOT NULL,
    category TEXT NOT NULL,
    price NUMERIC(10,2) NOT NULL CHECK(price>0)
);

-- Create the shipments table
CREATE table shipments(
    shipment_id TEXT PRIMARY KEY,
    product_id TEXT NOT NULL REFERENCES products(product_id),
    warehouse_id TEXT NOT NULL,
    quantity_shipped INTEGER NOT NULL CHECK(quantity_shipped>0)
);

-- Create the inventory table
CREATE table inventory(
    inventory_id TEXT PRIMARY KEY,
    shipment_id TEXT NOT NULL UNIQUE REFERENCES shipments(shipment_id),
    quantity_received INTEGER NOT NULL CHECK(quantity_received>=0)
);

-- Grant the application user access to the public schema
GRANT USAGE ON SCHEMA public TO commerceops_app;

-- Allow the application user to read and insert data
GRANT SELECT, INSERT ON ALL TABLES IN SCHEMA public TO commerceops_app;