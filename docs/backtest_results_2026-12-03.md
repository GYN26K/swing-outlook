# Backtest results, first run (2026-12-03)

Run on real Yahoo Finance daily data, 96 large-cap NSE stocks, 2012-01 to 2026-11, delivery costs
plus slippage of 0.34% per round trip. Settings were fixed before the run (config/settings.yaml).

## Headline: the technical signal has no edge

| | 1 week | 1 month |
| --- | --- | --- |
| Buy any stock, any day (baseline), net | -0.05% | +1.35% |
| Buy-signal stocks, fixed hold, net | -0.07% | +1.29% |
| **Excess of Buy signals over all stocks, same dates** | **-0.04% (t = -0.97)** | **-0.16% (t = -1.15)** |
| Sell signals, excess over all stocks (negative = useful) | -0.03% (t = -0.59) | -0.06% (t = -0.31) |
| Bracket trades with the outlook's own target/stop, net | -0.26% per trade, PF 0.83 | +0.38% per trade, PF 1.14 |
| Nifty 50, same horizon, gross | +0.11% | +0.90% |

- Buy signals did no better than picking stocks at random from the same list. Both t-stats are
  well under 2, so they are indistinguishable from zero (slightly negative, if anything).
- The monthly Buy trades make money only because large-cap stocks rose over 2012-2026. Buying
  any stock on any day did as well, so the money came from the market rising, not from the signal.
- The target/stop brackets make the 1-week result worse (they turn many small trades into a cost drag)
  and do not beat simply holding at 1 month.
- Score buckets are not monotonic. At 1 month the most bearish bucket (-100 to -50) had the best
  forward return (+2.51% vs +1.35% average), a hint of mean reversion in large caps. This was
  not a hypothesis set in advance, so it is a lead to test out-of-sample, not a finding.
- Survivorship bias (today's large caps) flatters these numbers, so the true result is no better.

## What this means for the outlook

The verdicts, targets and stops are a consistent, readable summary of the chart and the
fundamentals, but on this evidence the technical verdict does not predict which large caps will
outperform over the next week or month. Each outlook now prints this backtest line next to the
verdict, so the track record is visible every time.
