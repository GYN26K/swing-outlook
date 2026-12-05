# swing-outlook

Type any NSE stock and get a **1-week** and **1-month** outlook: a verdict (**Buy / Sell / Risky / Mixed**),
target prices, a stop level, a likely price range, and the reasons behind it, from technicals
(trend, momentum, support/resistance, volume, relative strength vs Nifty 50) and fundamentals
(valuation, growth, profitability, debt).

Research tool only. It never places orders and it is not investment advice.

## Quick start (Windows PowerShell or any terminal)

```
python -m venv .venv
.venv\Scripts\activate            # Linux/macOS: source .venv/bin/activate
pip install -e ".[test]"

swingoutlook analyze TATAMOTORS
swingoutlook analyze TCS INFY HDFCBANK
swingoutlook analyze RELIANCE --json
swingoutlook debate TCS             # 24 indicators vote Buy/Sell/Hold; judge weighs by track record
swingoutlook backtest              # ~100 large caps since 2012; writes reports/
pytest
```

## What the verdicts mean

| Verdict | Rule (blended score from -100 to +100) |
| --- | --- |
| Buy | score >= +25 and no major risk flag |
| Sell | score <= -25. Means exit or avoid: overnight shorting of cash shares is not possible in India |
| Risky | bullish score but a risk flag (very volatile, loss-making, high debt, strong chart on weak numbers), or no clear score in a very volatile stock |
| Mixed | anything in between: no clear edge; the output gives the levels that would change the view |

Blend: 1 week = 80% technical + 20% fundamental; 1 month = 60% technical + 40% fundamental
(`config/settings.yaml`).

Targets and stop: the 1-sigma move over the horizon comes from 60-day realised volatility.
Target 1 is that move up (or the nearest resistance if it sits in the way), target 2 is two
moves (or the next resistance). The stop sits half an ATR below the nearest swing support,
kept between 0.6 and 1.5 moves away.

## How it was tested

`swingoutlook backtest` scores every stock on every day using only data up to that day, enters
at the next open, and measures returns after delivery charges (STT 0.1% each side, stamp,
exchange, SEBI, GST, DP charge, plus 0.05% slippage each side, about 0.34% round trip). The key
number is **excess over universe**: how much better Buy-signal stocks did than all stocks on the
same dates. Results: `reports/backtest_report.md`.

Weights and thresholds were fixed before the backtest and were not tuned on it.

## Data and limits

- Prices: Yahoo Finance daily bars via yfinance (unofficial, delayed, split-adjusted), cached in
  `data/cache/`.
- Fundamentals: Yahoo Finance snapshot. Indian coverage has gaps; missing fields are listed in
  the output. Only today's snapshot is free, so fundamentals are not backtested.
- Thresholds are absolute, not sector-relative.
- The backtest universe is today's large caps, which adds survivorship bias in favour of long
  signals.

## Indicator debate

`swingoutlook debate SYMBOL` (also printed by `analyze`): 24 classic indicators (moving averages,
golden cross, EMA 9/21, ADX/DMI, Supertrend, Parabolic SAR, Ichimoku, RSI, MACD, stochastic,
Williams %R, CCI, rate of change, 6-month momentum, Bollinger Bands, OBV, MFI, volume breakouts,
52-week high, support/resistance, candle patterns) each vote Buy / Sell / Hold with the textbook
rule. The bull side and bear side list their readings; the popular vote is a raw head count.

The judge weighs only indicators with a measured record on ~240 NSE stocks
(`reports/indicator_reliability.md`, rebuild with `swingoutlook reliability`): Buy-minus-Sell
excess return significant in 2012 to Nov 2024 (|t| >= 2) and the same direction in the last 2 years.
Indicators that historically worked backwards count against their own vote.
