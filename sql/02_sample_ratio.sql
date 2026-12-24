-- 02: group sizes for the sample ratio check.
-- The formal chi-square test is run in Python (src/ab_test.py: sample_ratio_check).

SELECT
    version,
    COUNT(*)                                                  AS players,
    ROUND(100.0 * COUNT(*) / (SELECT COUNT(*) FROM players), 2) AS pct_of_total
FROM players
GROUP BY version
ORDER BY version;
