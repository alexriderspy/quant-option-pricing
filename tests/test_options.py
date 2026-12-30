import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
from options import black_scholes, monte_carlo, normal, past_months, payout, real_months


def test_it_only_pays_below_the_strike():
    assert list(payout(np.array([80, 90, 120]), 90)) == [10, 0, 0]


def test_the_bell_curve():
    assert normal(0) == 0.5 and round(normal(-1.96), 3) == 0.025


def test_a_known_price():
    # a textbook example: 100, strike 100, one year, 20% jumps, 5% safe rate
    assert round(black_scholes(100, 100, 0.2, 252, 0.05), 2) == 5.57


def test_the_formula_and_monte_carlo_agree():
    assert abs(monte_carlo(100, 95, 0.3, 21, 0.04, tries=400_000) - black_scholes(100, 95, 0.3, 21, 0.04)) < 0.02


def test_more_jumps_cost_more():
    assert black_scholes(100, 90, 0.4, 21) > 5 * black_scholes(100, 90, 0.2, 21)


def test_real_months():
    assert abs(real_months(100, 90, np.log([0.8, 1.0]), 1) - 5) < 1e-9


def test_a_month_starts_after_its_day():
    returns = pd.Series([0.5] + [0.01] * 30)
    assert abs(past_months(returns, 1)[0] - 21 * np.log(1.01)) < 1e-9
