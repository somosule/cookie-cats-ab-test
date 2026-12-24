-- 03: retention by gate position (control = gate_30, treatment = gate_40).

SELECT
    version,
    COUNT(*)                          AS players,
    SUM(retention_1)                  AS retained_day1,
    ROUND(100.0 * AVG(retention_1), 2) AS day1_retention_pct,
    SUM(retention_7)                  AS retained_day7,
    ROUND(100.0 * AVG(retention_7), 2) AS day7_retention_pct
FROM players
GROUP BY version
ORDER BY version;

-- Difference in Day-7 retention in percentage points (treatment minus control).
SELECT
    ROUND(
        100.0 * (
            (SELECT AVG(retention_7) FROM players WHERE version = 'gate_40')
          - (SELECT AVG(retention_7) FROM players WHERE version = 'gate_30')
        ), 2
    ) AS day7_diff_pp;
