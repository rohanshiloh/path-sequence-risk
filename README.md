# Path Risk

**[Monte Carlo Paths and the Risk in the Sequence of Returns, in q/KDB+](https://rohanshiloh.github.io/path-sequence-risk/)**

Part IV of **Day, Life, Order, Path & Cash in q/KDB+**: I. Day, [*Market Risk VaR*](https://rohanshiloh.github.io/var-agg/) · II. Life, [*Counterparty Risk and xVA*](https://rohanshiloh.github.io/xva-ccr/xVA.html) · III. Order, [*Pre-Trade Risk*](https://rohanshiloh.github.io/Pre-Trade-Risk/) · IV. Path, this paper · V. Cash, [*Intraday Liquidity*](https://rohanshiloh.github.io/intraday-liquidity/).

rohanshiloh@outlook.com

A backtest's drawdown, its longest spell under water and its Sharpe ratio all come from one ordering of its returns. This repo deals the same days out again, 2,000 times, in pure q, and measures every life. The strategy is a 60-day trend rule on thirty years of a synthetic two-regime market. Its historical drawdown is 29.1%. The median life's is 34.0%, and one life in twenty passes 52.8%. Sized from history to a 25% drawdown limit, it runs at 2.1 times the size the bands allow.

- the four bootstraps: Efron's IID, Künsch's moving blocks, circular blocks, Politis and Romano's stationary bootstrap, as index lists
- drawdown depth and time under water, per path, in one line each
- the Sharpe ratio's precision: Lo, Mertens, a Jeffreys posterior, the bootstrap, a jackknife by year
- how much of the growth rests on a handful of days
- sizing to the bands: leverage by bisection on the 95th percentile drawdown, and Kelly
- a walk-forward test on fourteen markets: bands fitted on fifteen years, tested on the next fifteen (12 of 14 inside; history's own drawdown beaten 8 times)
- Part I's firm strip, reordered: the one-day VaR doesn't move, the worst ten days do

All markets, returns and strategies are synthetic.

## Files

| File | What it is |
|---|---|
| `index.html` | The paper, with figures, labs and the source |
| `path.q` | The library |
| `dump.q` | 104 tests, PASS or FAIL. Expected values are the mirror's, written by `build/gen_dump.py` |
| `mirror.py` | `path.q` in NumPy, step for step, with the same random numbers: every number in the paper. Writes `res.json` |
| `path_check.py` | q against NumPy, through PyKX |
| `build/` | `build.py` writes `index.html` from `res.json` and the sources; `gen_dump.py` writes `dump.q`; `fig.js`, `hl.py`, `style.css` |

## Run

`path.q` loads `var.q` from the VaR paper, and section 10 of the mirror needs the VaR paper's own mirror. Copy both in; `.gitignore` keeps them out of commits.

```
cd ~/Code/path-sequence-risk && cp ../var-agg/var.q . && cp ../var-agg/mirror.py var_mirror.py
cd ~/Code/path-sequence-risk && q dump.q
cd ~/Code/path-sequence-risk && python3 mirror.py
cd ~/Code/path-sequence-risk && python3 build/gen_dump.py && python3 build/build.py
cd ~/Code/path-sequence-risk && python3 path_check.py
```

- `q dump.q` needs kdb+ 4.0 or later, or KDB-X. It builds 2,000 paths of 7,560 days several times, so it takes a few minutes and about 1 GB.
- `mirror.py` needs only NumPy, and runs in under a minute.
- `path_check.py` needs `pip install pykx numpy` and a licensed PyKX.

## Status

`q dump.q` passes all 104 tests on KDB-X 5.0. q agrees with `mirror.py` to 1e-12 or better on every statistic, and digit for digit on every bootstrap index and day count. `path_check.py` has not yet been run.
