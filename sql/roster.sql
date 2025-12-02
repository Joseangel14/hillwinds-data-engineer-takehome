WITH employees AS (
    SELECT
        company_ein,
        COUNT(*) AS observed
    FROM read_csv_auto('@@DATA_PATH@@/employees_raw.csv')
    GROUP BY company_ein
),

expected AS (
    SELECT * FROM (
        VALUES
            ('11-1111111', 60),
            ('22-2222222', 45),
            ('33-3333333', 40)
    ) AS t(company_ein, expected)
),

joined AS (
    SELECT
        e.company_ein,
        ex.expected,
        e.observed,
        (e.observed - ex.expected) * 1.0 / ex.expected AS pct_diff
    FROM employees e
    LEFT JOIN expected ex USING (company_ein)
)

SELECT
    company_ein,
    expected,
    observed,
    pct_diff,
    CASE
        WHEN ABS(pct_diff) < 0.20 THEN 'Low'
        WHEN ABS(pct_diff) < 0.50 THEN 'Medium'
        WHEN ABS(pct_diff) < 1.00 THEN 'High'
        ELSE 'Critical'
    END AS severity
FROM joined
ORDER BY company_ein;
