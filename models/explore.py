import duckdb

# DuckDB can run SQL straight on your parquet file.
con = duckdb.connect()

print("=== total rows ===")
print(con.sql("""
SELECT COUNT(*) AS total_rows
FROM 'raw/online_retail_II.parquet'
"""))

print("===Distinct products ===")
print(con.sql("""
    SELECT COUNT(DISTINCT StockCode) AS distinct_products
    FROM 'raw/online_retail_II.parquet'
    """))


