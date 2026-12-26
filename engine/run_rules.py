import duckdb, yaml
import pandas as pd

con = duckdb.connect("warehouse.duckdb")

# Load the rules from the config file
with open("rules/rules.yaml") as f:
    rules = yaml.safe_load(f)

all_fails = []
for rule in rules:
    q = f"""
        SELECT
            '{rule['id']}' AS rule_id,
            '{rule['severity']}' AS severity,
            '{rule['owner']}' AS owner,
            StockCode
        FROM {rule['table']}
        WHERE {rule['condition']}
    """
    fails = con.sql(q).df()
    print(f"{rule['id']} — {rule['description']}: {len(fails)} failing rows")
    all_fails.append(fails)

# Combine all failures into one evidence table
dq = pd.concat(all_fails, ignore_index=True)
con.register("dq_df", dq)
con.sql("CREATE OR REPLACE TABLE dq_results AS SELECT * FROM dq_df")

print("\nTotal failing rows:", len(dq))
print(con.sql("SELECT rule_id, severity, owner, COUNT(*) AS n FROM dq_results GROUP BY rule_id, severity, owner ORDER BY rule_id"))
con.close()