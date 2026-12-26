import duckdb
con = duckdb.connect("warehouse.duckdb")

for t in ["fct_stock_position", "cycle_counts", "discrepancy_results", "dq_results"]:
    con.sql(f"SELECT * FROM {t}").df().to_csv(f"reports/{t}.csv", index=False)
    print("exported", t)

con.close()