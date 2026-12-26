import duckdb

# Connect to a SAVED database file (created if it doesn't exist)
con = duckdb.connect("warehouse.duckdb")

# Build the ledger AND save it as a table called fct_stock_position
con.sql("""
    CREATE OR REPLACE TABLE fct_stock_position AS
    SELECT
        StockCode,
        SUM(CASE WHEN Quantity > 0 THEN Quantity ELSE 0 END) AS units_sold,
        SUM(CASE WHEN Quantity < 0 THEN Quantity ELSE 0 END) AS units_returned,
        SUM(Quantity) AS system_qty
    FROM 'raw/online_retail_II.parquet'
    GROUP BY StockCode
""")

# Check it saved
print("Products in ledger:")
print(con.sql("SELECT COUNT(*) AS products FROM fct_stock_position"))

print("Sample:")
print(con.sql("SELECT * FROM fct_stock_position ORDER BY system_qty DESC LIMIT 5"))

con.close()