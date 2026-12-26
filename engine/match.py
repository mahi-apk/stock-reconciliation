import duckdb

con = duckdb.connect("warehouse.duckdb")

# JOIN system stock to physical counts, on the product code
matched = con.sql("""
    SELECT
        l.StockCode,
        l.system_qty,
        c.counted_qty,
        c.true_cause,
        c.counted_qty - l.system_qty AS variance
    FROM fct_stock_position l
    JOIN cycle_counts c ON l.StockCode = c.StockCode
""").df()

# Classify each discrepancy by its likely root cause
def classify(row):
    system = int(row["system_qty"])     # force whole number (no .0)
    counted = int(row["counted_qty"])   # force whole number
    variance = counted - system
    if variance == 0:
        return "match"
    if system != 0 and counted == system * 12:            # case counted as each
        return "uom_error"
    s = str(abs(system))                                   # swapped last two digits?
    if len(s) >= 2 and int(s[:-2] + s[-1] + s[-2]) == abs(counted):
        return "transposition"
    if counted < system:                                  # less on shelf than records
        return "phantom_inventory"
    return "unexplained"

matched["root_cause_auto"] = matched.apply(classify, axis=1)

# Save the results
con.register("matched_df", matched)
con.sql("CREATE OR REPLACE TABLE discrepancy_results AS SELECT * FROM matched_df")

# How well did the engine detect the TRUE causes?
print("=== Detection: true cause vs engine's guess ===")
print(con.sql("""
    SELECT true_cause, root_cause_auto, COUNT(*) AS n
    FROM discrepancy_results
    GROUP BY true_cause, root_cause_auto
    ORDER BY true_cause, n DESC
"""))
con.close()