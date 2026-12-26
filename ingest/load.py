import pandas as pd 

xls = pd.ExcelFile("raw/online_retail_II.xlsx")
print("Sheets:", xls.sheet_names)

df1 = pd.read_excel(xls, sheet_name=0)
df2 = pd.read_excel(xls, sheet_name=1)

df = pd.concat([df1,df2], ignore_index=True)

for col in df.select_dtypes(include="object").columns:
    df[col] = df[col].astype(str)

df.to_parquet("raw/online_retail_II.parquet")

print("Rows, cols:", df.shape)
print("Columns:", df.columns.tolist())
print(df.head())

import hashlib,uuid,os
from datetime import datetime, timezone

source_file = "raw/online_retail_II.xlsx" 

with open(source_file, "rb") as f:
    file_hash = hashlib.sha256(f.read()).hexdigest()

log_row = {
    "run_id": str(uuid.uuid4()),
    "source_file": source_file,
    "sha256": file_hash,
    "bytes": os.path.getsize(source_file),
    "row_count": len(df), 
    "loaded_at_utc": datetime.now(timezone.utc).isoformat(),
     "status": "success",
}    

log_path = "ingest/load_log.csv"
log_df = pd.DataFrame([log_row])
if os.path.exists(log_path):
    log_df.to_csv(log_path,mode="a", header =False,index=False)
else:
    log_df.to_csv(log_path, index=False)

print("Provenance logged:")
print(log_row)

print("=== Recall per cause ===")
print(con.sql("""
    SELECT
        true_cause,
        COUNT(*) AS total,
        SUM(CASE WHEN true_cause = root_cause_auto THEN 1 ELSE 0 END) AS detected,
        ROUND(100.0 * SUM(CASE WHEN true_cause = root_cause_auto THEN 1 ELSE 0 END)
              / COUNT(*), 1) AS recall_pct
    FROM discrepancy_results
    GROUP BY true_cause
    ORDER BY recall_pct DESC
"""))

