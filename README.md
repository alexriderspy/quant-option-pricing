# What should crash insurance cost?

A put option on the US stock market pays when it falls by more than 10 percent in a month. Three prices for it, and an honest test of two of them on every day since 1930.

- `get_data.py` downloads the US market, every day since July 1926, from the Kenneth R. French Data Library
- `options.py` Monte Carlo, the Black-Scholes formula, and a price made from real past months
- `run.py` sells the insurance every day and counts the money
- `tests/` unit tests (one checks the formula against a textbook price, one against the simulation)

## Run it

    pip install -r requirements.txt
    python get_data.py
    python run.py
    python -m pytest tests

## Results, for insuring one million dollars for one month, 25,079 days

| | Black-Scholes | real months |
|---|---|---|
| average price | $952 | $2,614 |
| average payout | $1,180 | $1,180 |
| sold once a month, 21 possible starting days | lost money in 18 | lost money in 0 |
| price on 19 February 2020 | $1.55 | $397 |

That one would have paid $195,575 a month later.

We sell at the volatility of the last weeks. Real option prices already include a higher volatility for crashes (the volatility smile). We didn't use real option quotes, because they aren't free. This is a learning project and not investment advice.
