# DESIGN.md

## 1. dbt System Design Overview

The project would be organized into three layers: staging, intermediate, and marts (facts).

### Staging Layer (stg__)
- stg_employees: cleaned emails, normalized EIN, parsed dates, extracted note fields.
- stg_plans: validated dates, normalized carrier names, enforced plan_type categories.
- stg_claims: date coercion, numeric cost casting, EIN normalization.
- stg_company_enrichment: flattening of mocked API attributes.

Each staging model includes:
- column-level tests (not_null, accepted_values)
- uniqueness tests on business keys (e.g., person_id, claim_id)
- schema contracts

### Intermediate Layer (int__)
- int_plan_intervals: stitching overlapping plan ranges by company_ein + plan_type.
- int_plan_gaps: gap detection logic (>7 days).
- int_claim_rolling_90d: rolling window (90-day) claim costs per company.
- int_employee_roster: observed vs expected employee counts and discrepancy percentage.

Intermediate models enforce:
- type consistency
- prevention of double-counting
- incremental materialization where applicable

### Marts / Facts (fct__)
- fct_claims
- fct_plans
- fct_employees

These serve as clean analytical tables for downstream dashboards and anomaly detection.


## 2. Incremental Logic

For large volumes, models would be incremental on timestamp fields such as:
- last_updated (employees)
- service_date (claims)
- end_date/start_date (plans)

Incremental strategy:
- Use merge (upsert) logic on unique keys (employee_id, claim_id, plan_id).
- Track metadata columns: _ingested_at, _updated_at, _source_file.
- Only reprocess partitions affected since the last high-water mark.
- Maintain a small bootstrap window (e.g., 3–7 days) to handle late-arriving records.


## 3. Data Quality & Testing

Recommended dbt tests:
- not_null: primary keys, service_date, cost, plan_start_date.
- unique: employee_id, claim_id.
- relationships: employee_ein must exist in company dimension (if present).
- accepted_values: plan_type, claim_type.
- freshness tests: service_date not older than configurable SLA.
- anomaly detection:
  - rolling z-score for claim spikes
  - unusual employee count changes
  - plan gaps unexpected for "continuous" plan types


## 4. Observability & Metadata

Add operational columns:
- _record_hash (detect silent upstream changes)
- _ingestion_timestamp
- _processing_timestamp
- _source_filename
- _dbt_invocation_id

These help with lineage, debugging, and reproducibility.

For observability:
- daily metrics on row counts, late arrivals, and validation failure rates
- alerts on schema drift and missing required fields


## 5. Deprecation Strategy

When modifying models or fields:
1. Introduce the new version as `model__v2`.
2. Keep both versions for one release cycle.
3. Add warnings for downstream users.
4. Deprecate only after consumers migrate.
5. Maintain a change-log for transparency.

This prevents breaking downstream dashboards or pipelines.


## 6. Incident Response Scenario (20M rows/day)

### Symptoms
- Warehouse costs triple.
- Runtime increases from ~4 minutes to ~45 minutes.
- Outputs incorrect despite passing dbt tests.

### Likely Causes
1. **Bad partitioning or clustering**  
   New data arriving with skewed date distribution leads to full table scans.

2. **Key explosion / duplication**  
   Upstream sends duplicated claim_id or employee records → window functions and joins balloon.

3. **Incorrect incremental filters**  
   A missed or malformed filter causes full table reloads.

4. **Schema drift not captured in tests**  
   Field renamed upstream; nulls silently propagate.

5. **Late-arriving data flooding old partitions**  
   Repeatedly reprocessing old dates causes cost spikes.


## 7. First 30 Minutes of Response

1. Inspect dbt run_results.json for which model increased in compute time.  
2. Compare today's row counts vs baseline (row-count anomalies).  
3. Check uniqueness of business keys (claim_id, person_id).  
4. Review incremental predicates in compiled SQL.  
5. Look at warehouse query plan to identify:
   - full scans
   - repartitions
   - bad clustering
6. Run a diff on schemas (yesterday vs today).  
7. Validate upstream ingested files for duplicates or unexpected values.  

Goal: isolate root cause before making large code changes.

## 8. Guardrails to Prevent Recurrence

- Key uniqueness tests on every incremental model.
- Limits on late-arriving data (e.g., max 30-day lookback).
- Z-score or MAD-based anomaly detection on claim costs.
- Table partition monitoring (auto-recluster).
- Alerts on sudden increase in input file size or schema drift.
- End-to-end SLAs with automated rollback if anomalies detected.
