import duckdb
import pandas as pd
import random

random.seed(42)  # same result every run (reproducible)

con = duckdb.connect("warehouse.duckdb")

# Read the ledger (system stock) into pandas
ledger = con.sql("SELECT StockCode, system_qty FROM fct_stock_position").df()

counts = []
for _, row in ledger.iterrows():
    sku = row["StockCode"]
    system = int(row["system_qty"])
    counted, cause = system, "match"      # default: the count matches

    r = random.random()
    if r < 0.85:
        counted, cause = system, "match"                      # 85% accurate
    elif r < 0.90:
        counted, cause = system - abs(system)//10, "phantom_inventory"  # stock missing
    elif r < 0.95:
        counted, cause = system * 12, "uom_error"             # case counted as each
    else:
        s = str(abs(system))                                  # digit transposition
        if len(s) >= 2:
            s = s[:-2] + s[-1] + s[-2]                        # swap last two digits
            counted = int(s)
        cause = "transposition"

    counts.append({"StockCode": sku, "counted_qty": counted, "true_cause": cause})

counts_df = pd.DataFrame(counts)

# Save as a table in the warehouse
con.register("counts_df", counts_df)
con.sql("CREATE OR REPLACE TABLE cycle_counts AS SELECT * FROM counts_df")

print("Counts generated:", len(counts_df))
print("=== Breakdown of injected causes ===")
print(con.sql("SELECT true_cause, COUNT(*) AS n FROM cycle_counts GROUP BY true_cause ORDER BY n DESC"))
print("=== Sample ===")
print(con.sql("SELECT * FROM cycle_counts LIMIT 5"))
con.close()