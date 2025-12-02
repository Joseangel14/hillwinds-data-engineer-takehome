import duckdb
from pathlib import Path

BASE = Path(r"C:\Users\josea\Downloads (2)\Technical Interview - Data engineer")

# Load SQL file
sql_path = BASE / "sql" / "gaps.sql"
with open(sql_path, "r") as f:
    query = f.read()

# Replace placeholder with absolute path
data_path = str(BASE / "data").replace("\\", "/")
query = query.replace("@@DATA_PATH@@", data_path)

# Run
con = duckdb.connect(database=":memory:")
df = con.execute(query).df()

# Output
output_csv = BASE / "outputs" / "sql_gaps.csv"
df.to_csv(output_csv, index=False)

print("[OK] gaps.sql executed successfully")
print("Output:", output_csv)
