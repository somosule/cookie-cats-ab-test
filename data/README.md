# Data

The raw file is **not committed** to this repo (see `.gitignore`).

1. Download "Mobile Games A/B Testing - Cookie Cats" from Kaggle.
2. Save the file as `data/cookie_cats.csv`.

Columns:

| Column | Meaning |
|---|---|
| userid | Unique player ID |
| version | `gate_30` (control) or `gate_40` (treatment): level of the first progression gate |
| sum_gamerounds | Game rounds played in the first 14 days after install |
| retention_1 | Player came back 1 day after install (True/False) |
| retention_7 | Player came back 7 days after install (True/False) |
