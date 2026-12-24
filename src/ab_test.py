"""Reusable functions for the Cookie Cats A/B test analysis.

Question: does moving the first progression gate from level 30 (control,
gate_30) to level 40 (treatment, gate_40) change Day-7 retention?

Expected columns in the raw data (Kaggle "Mobile Games A/B Testing - Cookie Cats"):
    userid, version, sum_gamerounds, retention_1, retention_7
"""

from __future__ import annotations

import numpy as np
import pandas as pd
from scipy import stats
from statsmodels.stats.power import NormalIndPower
from statsmodels.stats.proportion import (
    confint_proportions_2indep,
    proportion_effectsize,
    proportions_ztest,
)

CONTROL = "gate_30"
TREATMENT = "gate_40"
REQUIRED_COLUMNS = ["userid", "version", "sum_gamerounds", "retention_1", "retention_7"]


# ---------------------------------------------------------------------------
# Loading and validation
# ---------------------------------------------------------------------------
def load_data(path: str) -> pd.DataFrame:
    """Read the CSV and make the retention flags real booleans."""
    df = pd.read_csv(path)
    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise ValueError(f"Missing columns: {missing}")
    for col in ("retention_1", "retention_7"):
        if df[col].dtype == object:
            df[col] = df[col].astype(str).str.strip().str.lower().map({"true": True, "false": False})
        df[col] = df[col].astype(bool)
    return df


def validate(df: pd.DataFrame) -> dict:
    """Basic data quality checks. Returns a dict that is printed and saved."""
    return {
        "rows": int(len(df)),
        "unique_users": int(df["userid"].nunique()),
        "duplicate_userids": int(df["userid"].duplicated().sum()),
        "null_cells": int(df[REQUIRED_COLUMNS].isna().sum().sum()),
        "versions": sorted(df["version"].unique().tolist()),
        "negative_gamerounds": int((df["sum_gamerounds"] < 0).sum()),
    }


# ---------------------------------------------------------------------------
# Sample ratio mismatch (SRM)
# ---------------------------------------------------------------------------
def sample_ratio_check(df: pd.DataFrame, expected_share: float = 0.5, alpha: float = 0.001) -> dict:
    """Chi-square goodness-of-fit test of the group sizes against an even split.

    A very small p-value means assignment may be broken, and the A/B result
    should not be trusted until that is explained. A strict alpha (0.001) is
    the usual convention for SRM checks.
    """
    n_control = int((df["version"] == CONTROL).sum())
    n_treat = int((df["version"] == TREATMENT).sum())
    total = n_control + n_treat
    expected = [total * expected_share, total * (1 - expected_share)]
    chi2, p = stats.chisquare([n_control, n_treat], f_exp=expected)
    return {
        "n_control": n_control,
        "n_treatment": n_treat,
        "share_control": n_control / total,
        "chi2": float(chi2),
        "p_value": float(p),
        "srm_flag": bool(p < alpha),
    }


# ---------------------------------------------------------------------------
# Retention comparison
# ---------------------------------------------------------------------------
def compare_retention(df: pd.DataFrame, metric: str = "retention_7", alpha: float = 0.05) -> dict:
    """Two-proportion z-test of treatment vs control on a binary retention metric.

    Difference is treatment minus control, in percentage points. The
    confidence interval is a Newcombe-style interval for the difference
    (method="newcomb"), which behaves better than the plain Wald interval.
    """
    c = df.loc[df["version"] == CONTROL, metric]
    t = df.loc[df["version"] == TREATMENT, metric]
    x_c, n_c = int(c.sum()), int(len(c))
    x_t, n_t = int(t.sum()), int(len(t))
    p_c, p_t = x_c / n_c, x_t / n_t

    z, p_value = proportions_ztest([x_t, x_c], [n_t, n_c], alternative="two-sided")
    low, high = confint_proportions_2indep(
        x_t, n_t, x_c, n_c, method="newcomb", compare="diff", alpha=alpha
    )
    return {
        "metric": metric,
        "control_rate": p_c,
        "treatment_rate": p_t,
        "diff_pp": (p_t - p_c) * 100,
        "ci_low_pp": float(low) * 100,
        "ci_high_pp": float(high) * 100,
        "relative_lift_pct": (p_t / p_c - 1) * 100 if p_c > 0 else float("nan"),
        "z": float(z),
        "p_value": float(p_value),
        "significant": bool(p_value < alpha),
        "n_control": n_c,
        "n_treatment": n_t,
    }


def wilson_interval(successes: int, n: int, alpha: float = 0.05) -> tuple[float, float]:
    """Wilson score interval for one proportion (used for the bar chart error bars)."""
    z = stats.norm.ppf(1 - alpha / 2)
    p = successes / n
    denom = 1 + z**2 / n
    centre = (p + z**2 / (2 * n)) / denom
    half = z * np.sqrt(p * (1 - p) / n + z**2 / (4 * n**2)) / denom
    return centre - half, centre + half


# ---------------------------------------------------------------------------
# Power analysis
# ---------------------------------------------------------------------------
def minimum_detectable_effect(baseline: float, n_per_group: int, alpha: float = 0.05, power: float = 0.8) -> float:
    """Smallest absolute difference in rates (as a proportion) detectable with the given power.

    Solves for the effect size with the sample size fixed, then converts the
    effect size (Cohen's h) back to a difference in proportions.
    """
    h = NormalIndPower().solve_power(
        effect_size=None, nobs1=n_per_group, alpha=alpha, power=power, ratio=1.0, alternative="two-sided"
    )
    # h = 2*asin(sqrt(p2)) - 2*asin(sqrt(p1))  ->  p2 = sin((h + 2*asin(sqrt(p1))) / 2)^2
    p2 = np.sin((h + 2 * np.arcsin(np.sqrt(baseline))) / 2) ** 2
    return float(p2 - baseline)


def required_sample_size(baseline: float, diff: float, alpha: float = 0.05, power: float = 0.8) -> int:
    """Users needed per group to detect an absolute difference `diff` (e.g. 0.005 = 0.5 pp)."""
    h = proportion_effectsize(baseline + diff, baseline)
    n = NormalIndPower().solve_power(effect_size=abs(h), alpha=alpha, power=power, ratio=1.0, alternative="two-sided")
    return int(np.ceil(n))


def achieved_power(baseline: float, observed_diff: float, n_per_group: int, alpha: float = 0.05) -> float:
    """Power to detect the observed difference at the actual sample size.

    Note: "observed power" is only a re-expression of the p-value. Report it
    as a sanity check, and use the minimum detectable effect to describe what
    the test could and could not have detected.
    """
    h = proportion_effectsize(baseline + observed_diff, baseline)
    return float(NormalIndPower().power(effect_size=abs(h), nobs1=n_per_group, alpha=alpha, ratio=1.0))


# ---------------------------------------------------------------------------
# Engagement and outliers (secondary checks)
# ---------------------------------------------------------------------------
def engagement_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Game rounds played in the first 14 days, by version."""
    g = df.groupby("version")["sum_gamerounds"]
    out = g.agg(
        players="count",
        mean="mean",
        median="median",
        p95=lambda s: s.quantile(0.95),
        max="max",
        zero_rounds_pct=lambda s: (s == 0).mean() * 100,
    )
    return out.round(2)


def trim_outliers(df: pd.DataFrame, upper_quantile: float = 0.999) -> pd.DataFrame:
    """Drop users above a high quantile of game rounds (for the sensitivity check only)."""
    cutoff = df["sum_gamerounds"].quantile(upper_quantile)
    return df[df["sum_gamerounds"] <= cutoff].copy()


def mann_whitney_gamerounds(df: pd.DataFrame) -> dict:
    """Rank-based test on game rounds, since the distribution is heavily skewed."""
    c = df.loc[df["version"] == CONTROL, "sum_gamerounds"]
    t = df.loc[df["version"] == TREATMENT, "sum_gamerounds"]
    u, p = stats.mannwhitneyu(t, c, alternative="two-sided")
    return {"u": float(u), "p_value": float(p)}
