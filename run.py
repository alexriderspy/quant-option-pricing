"""python run.py : sell crash insurance every day since 1931, at both prices, and count what it cost us"""
import json

import numpy as np
import pandas as pd

from options import MONTH, YEAR, black_scholes, how_jumpy, load, monte_carlo, past_months, payout, real_months

PRICE, STRIKE = 100, 90
returns, safe = load()
jumps = how_jumpy(returns)
months = past_months(returns, jumps)        # the month that starts after each day
worth = np.log1p(returns).cumsum()
print(len(returns), "days", returns.index[0].date(), returns.index[-1].date(), "| usual jump", round(returns.std() * YEAR ** 0.5, 3))
for tries in (100, 10_000, 1_000_000):
    print("monte carlo", tries, round(monte_carlo(PRICE, STRIKE, 0.2, MONTH, tries=tries), 4))
print("black-scholes", round(black_scholes(PRICE, STRIKE, 0.2, MONTH), 4), "| jump 0.4:", round(black_scholes(PRICE, STRIKE, 0.4, MONTH), 3))

rows = []
days = returns.index
for i in range(5 * YEAR, len(days) - MONTH):
    jump, rate = jumps.iloc[i], safe.iloc[i] * YEAR
    end = PRICE * np.exp(worth.iloc[i + MONTH] - worth.iloc[i])
    known = months.values[YEAR:i - MONTH + 1]               # only months that were already over
    rows.append((jump, black_scholes(PRICE, STRIKE, jump, MONTH, rate), real_months(PRICE, STRIKE, known, jump), payout(end, STRIKE)))
table = pd.DataFrame(rows, columns=["jump", "formula", "real", "paid"], index=days[5 * YEAR:len(days) - MONTH])
print(table[["formula", "real", "paid"]].mean().round(4).to_dict(), "| it paid on", round((table.paid > 0).mean() * 100, 1), "% of days", len(table))
for day in ("1987-10-01", "2008-09-12", "2020-02-19", "2020-02-20"):
    print(day, table.loc[day].round(6).to_dict())
profit = {}
for name in ("formula", "real"):
    ends = [(table[name] - table.paid).iloc[k::MONTH].sum() for k in range(MONTH)]
    print(name, "one a month, all 21 ways to start: worst, middle, best", np.percentile(ends, [0, 50, 100]).round(1), "| lost money in", sum(e < 0 for e in ends), "of 21")
    line = (table[name] - table.paid).iloc[::MONTH].cumsum()
    profit[name] = [[round(d.year + d.dayofyear / 366, 2), round(float(v), 2)] for d, v in line.items()]
    print("  first way ends at", profit[name][-1])
z = months.values[YEAR:]
print("months worse than 3 jumps down: real", (z < -3 * (MONTH / YEAR) ** 0.5).mean().round(5), "| bell curve 0.00135")
json.dump({"profit": profit, "months": np.histogram(z / (MONTH / YEAR) ** 0.5, bins=np.arange(-6, 6.01, 0.5))[0].tolist(), "worst": round(float(z.min() / (MONTH / YEAR) ** 0.5), 1)}, open("out/results.json", "w"))
