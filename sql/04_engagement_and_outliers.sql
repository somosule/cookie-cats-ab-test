-- 04: engagement (game rounds in first 14 days) and outliers.

SELECT
    version,
    COUNT(*)                                          AS players,
    ROUND(AVG(sum_gamerounds), 2)                     AS mean_rounds,
    MIN(sum_gamerounds)                               AS min_rounds,
    MAX(sum_gamerounds)                               AS max_rounds,
    ROUND(100.0 * AVG(sum_gamerounds = 0), 2)         AS pct_zero_rounds
FROM players
GROUP BY version
ORDER BY version;

-- Ten most extreme players (check for data errors before trusting means)
SELECT userid, version, sum_gamerounds, retention_1, retention_7
FROM players
ORDER BY sum_gamerounds DESC
LIMIT 10;

-- Day-7 retention by engagement bucket (shows retention depends strongly on early play)
SELECT
    CASE
        WHEN sum_gamerounds = 0   THEN '0'
        WHEN sum_gamerounds <= 5  THEN '1-5'
        WHEN sum_gamerounds <= 20 THEN '6-20'
        WHEN sum_gamerounds <= 50 THEN '21-50'
        ELSE '51+'
    END AS rounds_bucket,
    version,
    COUNT(*)                           AS players,
    ROUND(100.0 * AVG(retention_7), 2) AS day7_retention_pct
FROM players
GROUP BY rounds_bucket, version
ORDER BY MIN(sum_gamerounds), version;
