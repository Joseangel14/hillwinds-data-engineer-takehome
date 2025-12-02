# Hillwinds – Data Engineer Take-Home

This repository contains my complete solution for the Hillwinds Data Engineer Take-Home assignment.  
It includes a Python ETL pipeline, three SQL analytics tasks, and supporting documentation.

------------------------------------
1. Project Structure
------------------------------------

data/
  employees_raw.csv
  plans_raw.csv
  claims_raw.csv
  company_lookup.json
  api_mock.json

etl/
  etl.py
  helpers.py
  enrichment_mock.py
  inspect_outputs.py
  requirements.txt

sql/
  gaps.sql
  spikes.sql
  roster.sql
  run_sql.py
  run_sql_spikes.py
  run_sql_roster.py

outputs/
  clean_data.parquet
  validation_errors.csv
  sql_gaps.csv
  sql_spikes.csv
  sql_roster.csv

------------------------------------
2. Setup
------------------------------------

Install dependencies:

pip install -r etl/requirements.txt

Dependencies include: pandas, pyarrow, fastparquet, duckdb.

------------------------------------
3. Running the ETL Pipeline
------------------------------------

The ETL pipeline performs:
- data ingestion
- deduplication
- date parsing
- email normalization
- EIN normalization
- notes field extraction
- validation rules
- mock API enrichment

Run:

python etl/etl.py

Outputs generated:
- outputs/clean_data.parquet
- outputs/validation_errors.csv

For convenience, an inspection script is included at etl/inspect_outputs.py to quickly explore parquet outputs and validation results.


------------------------------------
4. Running SQL Tasks
------------------------------------

Each SQL task has a dedicated Python wrapper for reproducible execution.

Plan Gap Detection (>7 days):
python sql/run_sql.py
→ outputs/sql_gaps.csv

90-Day Claim Cost Spikes:
python sql/run_sql_spikes.py
→ outputs/sql_spikes.csv

Employee Roster Mismatch:
python sql/run_sql_roster.py
→ outputs/sql_roster.csv

------------------------------------
5. Assumptions
------------------------------------

- company_ein is treated as the company identifier across datasets.
- Missing EIN values are inferred using email domain lookups.
- Invalid or incomplete employee records are written to validation_errors.csv.
- Expected employee counts were manually defined because they are not present in the raw data.
- DuckDB is used for all analytical SQL, with absolute paths injected dynamically.

------------------------------------
6. How to Reproduce Everything
------------------------------------

pip install -r etl/requirements.txt
python etl/etl.py
python sql/run_sql.py
python sql/run_sql_spikes.py
python sql/run_sql_roster.py

All final outputs will appear in the outputs/ folder.