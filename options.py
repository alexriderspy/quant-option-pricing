"""What should crash insurance cost? A put option, priced in three ways."""
import io
from math import erf, exp, log, sqrt
from pathlib import Path

import numpy as np
import pandas as pd

DATA = Path(__file__).resolve().parent / "data"
MONTH, YEAR = 21, 252                       # trading days


def load():
    """The whole US stock market: its return every day, and the safe rate."""
    lines = (DATA / "F-F_Research_Data_Factors_daily.csv").read_text().splitlines()
    rows = "\n".join(line for line in lines if line[:8].isdigit())
    table = pd.read_csv(io.StringIO("day,extra,small,value,safe\n" + rows), index_col=0) / 100
    table.index = pd.to_datetime(table.index.astype(str), format="%Y%m%d")
    return table.extra + table.safe, table.safe


def payout(end, strike):
    """What the insurance pays: everything below the strike."""
    return np.maximum(strike - end, 0)


def monte_carlo(price, strike, jump, days, rate=0.0, tries=100_000, seed=0):
    """Invent many futures. The fair price is the average payout."""
    random = np.random.default_rng(seed).normal(size=(tries, days))
    steps = rate / YEAR - jump ** 2 / (2 * YEAR) + jump / sqrt(YEAR) * random
    end = price * np.exp(steps.sum(axis=1))
    return exp(-rate * days / YEAR) * payout(end, strike).mean()


def normal(x):
    """How likely is a value below x, on the bell curve?"""
    return (1 + erf(x / sqrt(2))) / 2


def black_scholes(price, strike, jump, days, rate=0.0):
    """The same price, without inventing any future."""
    wobble = jump * sqrt(days / YEAR)
    d1 = (log(price / strike) + rate * days / YEAR) / wobble + wobble / 2
    d2 = d1 - wobble
    return strike * exp(-rate * days / YEAR) * normal(-d2) - price * normal(-d1)


def real_months(price, strike, past, jump):
    """Now with real months, as jumpy as the market today."""
    return payout(price * np.exp(past * jump), strike).mean()


def how_jumpy(returns, half_life=20):
    """How much does it jump right now? New days count more."""
    return returns.ewm(halflife=half_life).std() * sqrt(YEAR)


def past_months(returns, jumps):
    """Every month since 1926, divided by how jumpy it was before."""
    total = np.log1p(returns).cumsum()
    return ((total.shift(-MONTH) - total) / jumps).dropna()
