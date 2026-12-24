# Path

**Monte Carlo Paths and the Risk in the Sequence of Returns, in q/KDB+**

Part IV of **Day, Life, Order, Path & Cash in q/KDB+**: I. Day, [*Market Risk VaR*](https://rohanshiloh.github.io/var-agg/) · II. Life, [*Counterparty Risk and xVA*](https://rohanshiloh.github.io/xva-ccr/xVA.html) · III. Order, [*Pre-Trade Risk*](https://rohanshiloh.github.io/Pre-Trade-Risk/) · IV. Path, this paper · V. Cash, [*Intraday Liquidity*](https://rohanshiloh.github.io/intraday-liquidity/).

rohanshiloh@outlook.com

## Abstract

A backtest reports one maximum drawdown, one longest stretch under water and one Sharpe ratio. Each is a statistic of one ordering of the returns, the one history happened to deal. Rearrange the same days and the same edge gives a different life: a deeper drawdown, a decade under water, a strategy switched off in year four. The equity curve is a sample, not a parameter, yet positions are sized from it as if it were the truth.

This paper treats the order of returns as a risk factor. In pure q we resample a strategy's daily P&L thousands of times: Efron's IID bootstrap, Künsch's moving-block bootstrap, Politis and Romano's circular and stationary bootstraps. Each resampled history is compounded into a Monte Carlo path, and every path is measured. That gives a distribution where the backtest gave one number for four things: drawdown depth, time under water, the precision of the Sharpe ratio (against Lo's asymptotics and the Ledoit–Wolf studentized bootstrap), and how much of the result rests on a handful of days.

From the distribution come sizing rules. If the risk limit is a 25% drawdown and the 5th-percentile resampled drawdown is 42%, the strategy is running at about 1.7 times the size its limit allows. We then check, out of sample across markets, whether the resampled bands would have warned in time. Finally we close the loop with the rest of the series: Part I's 500-day P&L strips are themselves one sequence, so we resample them too, and we set the bootstrap Sharpe interval against the posterior Sharpe from the MCMC chapters.

## Outline

1. **One Draw from a Distribution You Never See.** The backtest as a sample. Why the final return is invariant to order while drawdown and duration are not. A toy demonstration in q: two orderings of the same vector.
2. **The Strategy.** A mechanical trend rule (60-day highs and lows, long or flat) on daily index data; its backtest statistics; the equity curve we will resample.
3. **Resampling in q.** IID `r@n?count r`; moving blocks; circular blocks; stationary blocks with geometric lengths. Seeds, vectorised path generation, memory layout for 5,000 × 8,000 paths. *Lab 1: the four bootstraps side by side.*
4. **Depth.** Maximum drawdown per path in one pass (`maxs` against running wealth). Percentile bands, the historical drawdown's rank, the 1st and 5th percentiles. Why IID can give a fatter left tail than blocks for a trend rule. *Lab 2: block length from 1 to 252 days.*
5. **Duration.** Time under water per path, longest spell and total days below a prior high. Why duration, not depth, ends strategies. *Lab 3: the probability of a decade under water.*
6. **Precision.** The Sharpe ratio's sampling distribution: Lo (2002) with serial correlation, the stationary bootstrap, the Ledoit–Wolf (2008) studentized interval. Deflating for the number of strategies tried. *Lab 4: is this Sharpe distinguishable from zero?*
7. **Concentration.** How much of the return comes from the best 1%, 5% and 10% of days; the result with them removed; jackknife by year. *Lab 5: the strategy without its ten best days.*
8. **Sizing to the Bands.** From a drawdown limit to a leverage ratio; Kelly under resampled paths; a limit framework that uses the 5th percentile, not the backtest. *Lab 6: resizing the strategy to its limit.*
9. **Would It Have Warned You?** Walk-forward on a panel of equity indices: fit the bands on the first half, check whether the realised second-half drawdown and duration fell inside them. Coverage rates.
10. **Paths Across the Series.** Resampling Part I's 500-day P&L strips: VaR and expected shortfall under reordering versus historical simulation. Bootstrap Sharpe interval against the posterior Sharpe from the MCMC chapters.
11. **Conclusion.** What the backtest number really is, and the number to size against instead.

## Files (planned)

| File | What it is |
|---|---|
| `index.html` | The paper, with interactive figures, the source and the labs |
| `path.q` | The library: bootstraps, path compounding, drawdown, duration, Sharpe intervals, concentration, sizing |
| `dump.q` | Tests, each PASS or FAIL |
| `mirror.py` | `path.q` in NumPy; every number in the paper comes from it |
| `path_check.py` | q against NumPy and the mirror, through PyKX |

## References

- Efron, B. (1979). Bootstrap methods: another look at the jackknife. *Annals of Statistics* 7(1).
- Künsch, H. R. (1989). The jackknife and the bootstrap for general stationary observations. *Annals of Statistics* 17(3).
- Politis, D. N. and Romano, J. P. (1994). The stationary bootstrap. *JASA* 89(428), 1303–1313.
- Lo, A. W. (2002). The statistics of Sharpe ratios. *Financial Analysts Journal* 58(4), 36–52.
- Ledoit, O. and Wolf, M. (2008). Robust performance hypothesis testing with the Sharpe ratio. *Journal of Empirical Finance* 15(5), 850–859.
