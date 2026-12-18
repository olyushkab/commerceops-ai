from src.tools.inventory_tools import execute_query


def get_listing(product_id: str):
    query = """
        SELECT listing_id, product_id,
               listing_status, suppression_reason
        FROM listings
        WHERE product_id = %s
    """

    return execute_query(query, (product_id,))


def get_merchant_listings(merchant_id: str):
    query = """
        SELECT l.listing_id, l.product_id,
               p.product_name, l.listing_status,
               l.suppression_reason
        FROM listings l
        INNER JOIN products p
            ON l.product_id = p.product_id
        WHERE p.merchant_id = %s
    """

    return execute_query(
        query, (merchant_id,), fetch_all=True
    )


if __name__ == "__main__":
    print(get_listing("P001"))
    print(get_merchant_listings("M001"))