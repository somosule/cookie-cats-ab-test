-- Load the Cookie Cats CSV into a local SQLite database.
-- Run from the repo root:
--   sqlite3 cookie_cats.db < sql/00_setup.sql
-- (SQLite is built into macOS, no server needed. The .db file is gitignored.)

DROP TABLE IF EXISTS raw_players;
CREATE TABLE raw_players (
    userid         INTEGER,
    version        TEXT,
    sum_gamerounds INTEGER,
    retention_1    TEXT,   -- 'True' / 'False' in the source file
    retention_7    TEXT
);

.mode csv
.import --skip 1 data/cookie_cats.csv raw_players

-- Clean view: retention flags as 0/1 so they can be averaged directly.
DROP VIEW IF EXISTS players;
CREATE VIEW players AS
SELECT
    userid,
    version,
    sum_gamerounds,
    CASE WHEN LOWER(retention_1) = 'true' THEN 1 ELSE 0 END AS retention_1,
    CASE WHEN LOWER(retention_7) = 'true' THEN 1 ELSE 0 END AS retention_7
FROM raw_players;
