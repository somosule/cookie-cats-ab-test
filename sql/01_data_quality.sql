-- 01: data quality checks. Run: sqlite3 -header -column cookie_cats.db < sql/01_data_quality.sql

-- Row count, unique users and duplicates (expect duplicates = 0)
SELECT
    COUNT(*)                          AS rows_total,
    COUNT(DISTINCT userid)            AS unique_users,
    COUNT(*) - COUNT(DISTINCT userid) AS duplicate_userids
FROM players;

-- Missing values
SELECT
    SUM(userid IS NULL)         AS null_userid,
    SUM(version IS NULL)        AS null_version,
    SUM(sum_gamerounds IS NULL) AS null_gamerounds
FROM players;

-- Which versions exist (expect only gate_30 and gate_40)
SELECT version, COUNT(*) AS players
FROM players
GROUP BY version;
