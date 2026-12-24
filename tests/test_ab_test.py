"""Unit tests on small synthetic data (no real data needed). Run: pytest"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
import ab_test as ab  # noqa: E402


def make_df(x_c, n_c, x_t, n_t):
    c = pd.DataFrame({"version": ab.CONTROL, "retention_7": [True] * x_c + [False] * (n_c - x_c)})
    t = pd.DataFrame({"version": ab.TREATMENT, "retention_7": [True] * x_t + [False] * (n_t - x_t)})
    df = pd.concat([c, t], ignore_index=True)
    df["userid"] = range(len(df))
    df["sum_gamerounds"] = 10
    df["retention_1"] = True
    return df


def test_equal_rates_give_zero_difference_and_high_p():
    r = ab.compare_retention(make_df(1000, 5000, 1000, 5000))
    assert r["diff_pp"] == pytest.approx(0.0)
    assert r["p_value"] > 0.9
    assert not r["significant"]


def test_known_two_proportion_case():
    # 20% vs 22% with 5000 each: clearly significant, diff = +2 pp, CI excludes 0
    r = ab.compare_retention(make_df(1000, 5000, 1100, 5000))
    assert r["diff_pp"] == pytest.approx(2.0)
    assert r["significant"]
    assert r["ci_low_pp"] > 0
    assert r["ci_low_pp"] < r["diff_pp"] < r["ci_high_pp"]


def test_srm_detects_unbalanced_groups():
    df = make_df(10, 6000, 10, 4000)
    assert ab.sample_ratio_check(df)["srm_flag"]


def test_srm_passes_balanced_groups():
    df = make_df(10, 5000, 10, 5010)
    assert not ab.sample_ratio_check(df)["srm_flag"]


def test_mde_and_sample_size_are_consistent():
    baseline, n = 0.19, 45000
    mde = ab.minimum_detectable_effect(baseline, n)
    assert 0 < mde < 0.02
    # sample size needed to detect exactly the MDE should be close to n
    assert ab.required_sample_size(baseline, mde) == pytest.approx(n, rel=0.02)


def test_wilson_interval_contains_estimate():
    low, high = ab.wilson_interval(190, 1000)
    assert low < 0.19 < high
