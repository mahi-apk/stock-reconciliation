import duckdb
con = duckdb.connect()

print("=== net quantity ===")
print(con.sql("""
    SELECT
       StockCode,
       SUM(Quantity) AS net_quantity
    FROM 'raw/online_retail_II.parquet'
    GROUP BY StockCode
    ORDER BY net_quantity DESC 
    LIMIT 10
""")) 

print("=== Sold vs returned per product (top 10) ===")
print(con.sql("""
    SELECT
        StockCode,
        SUM(CASE WHEN Quantity > 0 THEN Quantity ELSE 0 END) AS units_sold,
        SUM(CASE WHEN Quantity < 0 THEN Quantity ELSE 0 END) AS units_returned,
        SUM(Quantity) AS net_quantity
    FROM 'raw/online_retail_II.parquet'
    GROUP BY StockCode
    ORDER BY net_quantity DESC
    LIMIT 10
"""))
