import duckdb
from pathlib import Path

BASE = Path(r"C:\Users\josea\Downloads (2)\Technical Interview - Data engineer")

sql_path = BASE / "sql" / "spikes.sql"
with open(sql_path, "r") as f:
    query = f.read()

# Replace placeholder with actual path
data_path = str(BASE / "data").replace("\\", "/")
query = query.replace("@@DATA_PATH@@", data_path)

con = duckdb.connect(database=":memory:")
df = con.execute(query).df()

output_csv = BASE / "outputs" / "sql_spikes.csv"
df.to_csv(output_csv, index=False)

print("[OK] spikes.sql executed successfully")
print("Output:", output_csv)
