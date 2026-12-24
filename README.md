# Cookie Cats A/B Test

Does moving the first progression gate from level 30 to level 40 change Day-7 retention in the mobile game Cookie Cats?

**Status:** in progress. Results are added below once the analysis has been run on the real data.

## Question and design

- **Control:** `gate_30` (first gate at level 30)
- **Treatment:** `gate_40` (first gate at level 40)
- **Primary metric:** Day-7 retention (did the player return 7 days after install)
- **Secondary metrics:** Day-1 retention, game rounds played in the first 14 days
- **Hypotheses:** H0: Day-7 retention is equal in both groups. H1: it differs (two-sided, alpha = 0.05).

## Data

Kaggle "Mobile Games A/B Testing - Cookie Cats" (about 90,000 players). The file is not committed. See [data/README.md](data/README.md) for how to download it and what the columns mean.

## Method

1. Data quality checks (duplicates, missing values, valid versions).
2. Sample ratio mismatch check (chi-square test of group sizes against a 50/50 split).
3. Two-proportion z-test on Day-7 retention, with a 95% confidence interval for the difference.
4. Secondary metric (Day-1 retention) and a sensitivity check with extreme game-round outliers removed.
5. Power analysis: minimum detectable effect at 80% power, and the sample size needed to detect smaller effects.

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
pip install -r requirements.txt

# SQL (SQLite is built into macOS)
sqlite3 cookie_cats.db < sql/00_setup.sql
sqlite3 -header -column cookie_cats.db < sql/03_retention_by_version.sql

# Python
python src/run_analysis.py --data data/cookie_cats.csv
pytest
```

## Results

_To be completed after running the analysis on the real data. Fill in from `reports/results_summary.md`:_

| Metric | gate_30 | gate_40 | Difference (pp) | 95% CI | p-value |
|---|---|---|---|---|---|
| Day-7 retention | TBD | TBD | TBD | TBD | TBD |
| Day-1 retention | TBD | TBD | TBD | TBD | TBD |

- **Sample ratio check:** TBD
- **Minimum detectable effect (80% power):** TBD
- **Sensitivity check (outliers removed):** TBD

## Conclusion and recommendation

_TBD: state the effect with its confidence interval, whether it is statistically and practically significant, what the test could not detect, and a recommendation._

## Limitations

- Retention is measured on installs from a single time window, so seasonality is not covered.
- Day-7 retention is one outcome. Revenue and long-term retention are not in this dataset.
- Statistical significance does not by itself show a change is large enough to matter commercially.

## Tools

Python (pandas, SciPy, statsmodels, matplotlib), SQL (SQLite), Git/GitHub.
