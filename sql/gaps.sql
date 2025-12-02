WITH plans AS (
    SELECT
        company_ein,
        plan_type,
        carrier_name,
        DATE(start_date) AS start_date,
        DATE(end_date) AS end_date
    FROM read_csv_auto('@@DATA_PATH@@/plans_raw.csv')
),

ordered AS (
    SELECT
        company_ein,
        plan_type,
        carrier_name,
        start_date,
        end_date,
        LAG(end_date) OVER (
            PARTITION BY company_ein, plan_type
            ORDER BY start_date
        ) AS prev_end,
        LAG(carrier_name) OVER (
            PARTITION BY company_ein, plan_type
            ORDER BY start_date
        ) AS prev_carrier
    FROM plans
)

SELECT
    company_ein,
    (prev_end + INTERVAL 1 DAY) AS gap_start,
    (start_date - INTERVAL 1 DAY) AS gap_end,
    DATE_DIFF('day', prev_end, start_date) - 1 AS gap_length_days,
    prev_carrier AS previous_carrier,
    carrier_name AS next_carrier
FROM ordered
WHERE prev_end IS NOT NULL
  AND DATE_DIFF('day', prev_end, start_date) - 1 > 7
ORDER BY company_ein, gap_start;
