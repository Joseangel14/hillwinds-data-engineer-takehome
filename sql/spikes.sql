WITH claims AS (
    SELECT
        company_ein,
        DATE(service_date) AS service_date,
        amount
    FROM read_csv_auto('@@DATA_PATH@@/claims_raw.csv')
),

rolling AS (
    SELECT
        company_ein,
        service_date,
        SUM(amount) OVER (
            PARTITION BY company_ein
            ORDER BY service_date
            RANGE BETWEEN INTERVAL 90 DAY PRECEDING AND CURRENT ROW
        ) AS cost_90d
    FROM claims
),

with_lag AS (
    SELECT
        company_ein,
        service_date,
        cost_90d,
        LAG(cost_90d) OVER (
            PARTITION BY company_ein
            ORDER BY service_date
        ) AS prev_cost_90d
    FROM rolling
)

SELECT
    company_ein,
    service_date - INTERVAL 90 DAY AS window_start,
    service_date AS window_end,
    prev_cost_90d AS prev_90d_cost,
    cost_90d AS current_90d_cost,
    CASE
        WHEN prev_cost_90d IS NULL OR prev_cost_90d = 0 THEN NULL
        ELSE (cost_90d - prev_cost_90d) / prev_cost_90d
    END AS pct_change
FROM with_lag
WHERE pct_change IS NOT NULL
  AND pct_change > 2
ORDER BY company_ein, window_end;
