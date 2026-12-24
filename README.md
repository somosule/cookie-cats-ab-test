# Cookie Cats A/B Test

Does moving the first progression gate from level 30 to level 40 change Day-7 retention in the mobile game Cookie Cats?

**Status:** complete.

**Headline result:** moving the gate to level 40 reduced Day-7 retention by 0.82 percentage points (19.02% to 18.20%, 95% CI [-1.33, -0.31], p = 0.0016). Recommendation: keep the first gate at level 30.

## Question and design

- **Control:** `gate_30` (first gate at level 30)
- **Treatment:** `gate_40` (first gate at level 40)
- **Primary metric:** Day-7 retention (did the player return 7 days after install)
- **Secondary metrics:** Day-1 retention, game rounds played in the first 14 days
- **Hypotheses:** H0: Day-7 retention is equal in both groups. H1: it differs (two-sided, alpha = 0.05).

## Data

Public Kaggle dataset "Mobile Games A/B Testing - Cookie Cats" (90,189 players), used here for analysis practice. The file is not committed. See [data/README.md](data/README.md) for how to download it and what the columns mean.

## Method

1. Data quality checks (duplicates, missing values, valid versions).
2. Sample ratio mismatch check (chi-square test of group sizes against a 50/50 split).
3. Two-proportion z-test on Day-7 retention, with a 95% confidence interval for the difference.
4. Secondary metric (Day-1 retention) and a sensitivity check with extreme game-round outliers removed.
5. Power analysis: minimum detectable effect at 80% power, and the sample size needed to detect smaller effects.

## Results

| Metric | gate_30 | gate_40 | Difference | 95% CI | p-value |
|---|---|---|---|---|---|
| Day-7 retention (primary) | 19.02% | 18.20% | -0.82 pp | [-1.33, -0.31] pp | 0.0016 |
| Day-1 retention | 44.82% | 44.23% | -0.59 pp | [-1.24, +0.06] pp | 0.074 |

![Day-7 retention by version](reports/figures/retention_7_by_version.png)

- **Sample ratio check:** 44,700 vs 45,489 players (49.56% / 50.44%), chi-square p = 0.0086. This is a mild imbalance, below 0.05 but above the strict 0.001 cutoff normally used to flag a broken experiment.
- **Minimum detectable effect (80% power, alpha 0.05):** 0.74 percentage points.
- **Sensitivity check:** removing the top 0.1% of players by game rounds gives the same Day-7 result (-0.83 pp, p = 0.0013).
- **Engagement:** no clear difference in game rounds between groups (Mann-Whitney p = 0.050).

Full output is in [reports/results_summary.md](reports/results_summary.md).

## Conclusion and recommendation

Moving the first gate from level 30 to level 40 reduced Day-7 retention by about 0.8 percentage points, a 4% relative drop. The confidence interval is entirely below zero, so the difference is unlikely to be chance. Day-1 retention shows no clear difference. Based on retention alone, I recommend keeping the gate at level 30.

## Limitations

- The sample ratio check shows a mild imbalance between groups (p = 0.0086). It does not look like a broken experiment, but the assignment process is not documented in the dataset.
- Only retention and game rounds are measured. Revenue and long-term retention are not in the data, so the effect of the gate on monetisation is unknown.
- The test could detect effects of about 0.74 percentage points or more, so smaller effects could be missed.
- Public Kaggle dataset used for analysis practice. I did not run the original experiment.

## Project structure

```
cookie-cats-ab-test/
├── README.md
├── requirements.txt
├── data/
│   └── README.md            # how to get the data (the CSV itself is gitignored)
├── sql/
│   ├── 00_setup.sql         # load CSV into SQLite and create a clean view
│   ├── 01_data_quality.sql
│   ├── 02_sample_ratio.sql
│   ├── 03_retention_by_version.sql
│   └── 04_engagement_and_outliers.sql
├── src/
│   ├── ab_test.py           # analysis functions
│   └── run_analysis.py      # runs everything, writes reports/
├── tests/
│   └── test_ab_test.py
├── notebooks/
│   └── analysis.ipynb       # step-by-step walkthrough
└── reports/
    ├── results_summary.md   # generated from the data
    └── figures/
```

## How to run

```bash
pip3 install -r requirements.txt

# SQL (SQLite is built into macOS)
sqlite3 cookie_cats.db < sql/00_setup.sql
sqlite3 -header -column cookie_cats.db < sql/03_retention_by_version.sql

# Python
python3 src/run_analysis.py --data data/cookie_cats.csv
python3 -m pytest
```

## Tools

Python (pandas, SciPy, statsmodels, matplotlib), SQL (SQLite), Git/GitHub.
