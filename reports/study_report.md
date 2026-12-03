# Universe study: which indicators work, and the last 2 years out of sample

Training (all choices made here): 2012-01-01 to 2024-11-30. Test (untouched): 2024-12-01 onwards. Costs: delivery charges + slippage on every trade.

## Nifty 100 (large caps)

100 stocks in the list; about 86 pass the liquidity filter.

### Week rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 10) | +8.9% total, +4.4%/yr, max drawdown -15.1% | 0.4 | 54.5% | 0.5 |
| first model (technical score) | -2.6% total, -1.3%/yr, max drawdown -21.0% | 0.01 | 51.5% | 0.52 |
| equal weight, all eligible stocks (buy and hold) | +20.0% total, +9.5%/yr, max drawdown -13.7% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |

New model's ranking skill in the test years: IC +0.022 (t = 1.04, 99 periods).

Model weights fitted on training years: vol_annual_pct -0.024, atr_pct -0.021, ret_5 -0.020
Sentiment filter chosen on training years: always invested

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.020 (-3.05) | -0.020 (-1.14) |
| 1-month return | -0.003 (-0.89) | +0.003 (-0.16) |
| 3-month return | -0.001 (-0.18) | -0.004 (-0.13) |
| 6-month momentum (skip last month) | +0.005 (0.51) | -0.005 (-0.3) |
| RSI 14 | -0.008 (-1.3) | +0.002 (0.34) |
| MACD histogram / price | -0.005 (-1.39) | -0.009 (-0.64) |
| distance from 50-day average | -0.006 (-0.92) | +0.002 (0.39) |
| distance from 200-day average | +0.004 (0.34) | -0.001 (-0.19) |
| position in 55-day range | -0.002 (-0.47) | -0.003 (0.15) |
| distance from 52-week high | +0.012 (1.02) | +0.019 (1.03) |
| volume surge (20d vs 100d) | -0.004 (-0.32) | +0.033 (2.32) |
| ATR % (volatility) | -0.021 (-2.06) | -0.012 (-0.71) |
| 60-day realised volatility | -0.024 (-2.47) | -0.014 (-0.73) |
| 3-month relative strength vs Nifty | -0.001 (-0.18) | -0.004 (-0.13) |
| room to resistance vs support | -0.004 (-1.3) | -0.007 (-2.45) |
| volume flow (up-volume share, OBV) | +0.001 (0.06) | -0.005 (-0.19) |
| trend component | +0.001 (0.02) | +0.001 (0.02) |
| short momentum component | -0.006 (-0.95) | -0.004 (-0.52) |
| long momentum component | +0.004 (0.41) | -0.005 (-0.12) |
| structure component | -0.007 (-1.47) | -0.009 (-1.21) |
| current model: week technical score | -0.004 (-0.65) | -0.006 (-0.43) |
| current model: month technical score | -0.002 (-0.37) | -0.006 (-0.27) |
| earnings yield (1 / PE) | +0.036 (1.55) | +0.005 (0.07) |
| book / price (1 / PB) | +0.032 (1.09) | +0.004 (0.28) |
| return on equity | -0.005 (-0.11) | -0.001 (-0.29) |
| revenue growth (annual) | +0.019 (0.62) | +0.015 (0.99) |
| net income growth (annual) | -0.021 (-0.84) | +0.001 (-0.13) |
| debt / equity | -0.001 (-0.89) | +0.023 (1.09) |
| net margin | +0.012 (0.63) | -0.005 (-0.48) |

### Month rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| first model (technical score) | +6.7% total, +3.4%/yr, max drawdown -13.2% | 0.29 | 52.2% | 0.61 |
| equal weight, all eligible stocks (buy and hold) | +20.0% total, +9.5%/yr, max drawdown -13.7% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |

Model weights fitted on training years: none significant
Sentiment filter chosen on training years: None

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.002 (-1.1) | +0.001 (-0.54) |
| 1-month return | -0.003 (0.04) | -0.001 (-0.26) |
| 3-month return | +0.002 (0.24) | -0.037 (-0.88) |
| 6-month momentum (skip last month) | +0.011 (0.68) | -0.033 (-0.48) |
| RSI 14 | -0.002 (-0.05) | -0.006 (0.23) |
| MACD histogram / price | +0.002 (0.29) | +0.021 (0.72) |
| distance from 50-day average | -0.006 (-0.11) | -0.011 (-0.09) |
| distance from 200-day average | +0.017 (0.93) | -0.023 (-0.36) |
| position in 55-day range | -0.003 (-0.16) | -0.024 (-0.32) |
| distance from 52-week high | +0.019 (1.03) | +0.007 (0.36) |
| volume surge (20d vs 100d) | +0.000 (0.45) | +0.046 (0.3) |
| ATR % (volatility) | -0.012 (-0.63) | +0.004 (0.12) |
| 60-day realised volatility | -0.019 (-0.81) | -0.009 (-0.31) |
| 3-month relative strength vs Nifty | +0.002 (0.24) | -0.037 (-0.87) |
| room to resistance vs support | -0.007 (-0.26) | -0.003 (-0.4) |
| volume flow (up-volume share, OBV) | +0.005 (-0.15) | -0.021 (-1.51) |
| trend component | +0.005 (0.2) | -0.029 (-0.63) |
| short momentum component | -0.003 (0.02) | -0.001 (-0.08) |
| long momentum component | +0.008 (0.74) | -0.043 (-0.85) |
| structure component | -0.008 (-0.66) | -0.013 (-0.05) |
| current model: week technical score | -0.001 (-0.04) | -0.029 (-0.7) |
| current model: month technical score | +0.004 (0.36) | -0.036 (-0.79) |
| earnings yield (1 / PE) | +0.058 (1.3) | +0.004 (0.13) |
| book / price (1 / PB) | +0.048 (0.81) | +0.009 (0.17) |
| return on equity | -0.002 (0.09) | -0.011 (-0.31) |
| revenue growth (annual) | +nan (nan) | +0.032 (1.2) |
| net income growth (annual) | +nan (nan) | +0.003 (0.38) |
| debt / equity | +0.016 (0.01) | +0.046 (1.5) |
| net margin | +0.025 (0.84) | -0.026 (-0.91) |

## Nifty Midcap 150

150 stocks in the list; about 119 pass the liquidity filter.

### Week rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 10) | -18.4% total, -9.7%/yr, max drawdown -25.7% | -0.55 | 47.5% | 0.74 |
| first model (technical score) | -16.9% total, -8.8%/yr, max drawdown -23.9% | -0.42 | 44.4% | 0.56 |
| equal weight, all eligible stocks (buy and hold) | +8.5% total, +4.2%/yr, max drawdown -17.3% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Nifty Midcap index (buy and hold) | +12.0% total, +5.8%/yr, max drawdown -18.3% | | | |

New model's ranking skill in the test years: IC +0.033 (t = 2.37, 99 periods).

Model weights fitted on training years: ret_5 -0.034, macd_hist_pct -0.023, vol_annual_pct -0.021, s_momentum_short -0.018, ret_126_skip21 +0.017, s_momentum_long +0.015, vol_ratio_20_100 +0.014
Sentiment filter chosen on training years: always invested

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.034 (-4.88) | -0.018 (-1.65) |
| 1-month return | -0.010 (-0.73) | -0.007 (-0.94) |
| 3-month return | +0.001 (0.6) | +0.009 (0.3) |
| 6-month momentum (skip last month) | +0.017 (2.12) | +0.013 (1.0) |
| RSI 14 | -0.015 (-1.54) | -0.004 (-0.58) |
| MACD histogram / price | -0.023 (-3.04) | -0.018 (-1.62) |
| distance from 50-day average | -0.011 (-0.76) | +0.002 (-0.16) |
| distance from 200-day average | +0.009 (1.32) | +0.010 (0.42) |
| position in 55-day range | -0.007 (-0.3) | +0.006 (-0.02) |
| distance from 52-week high | +0.015 (1.65) | +0.033 (1.62) |
| volume surge (20d vs 100d) | +0.014 (2.09) | -0.002 (-0.3) |
| ATR % (volatility) | -0.012 (-0.88) | -0.013 (-0.59) |
| 60-day realised volatility | -0.021 (-2.03) | -0.015 (-0.82) |
| 3-month relative strength vs Nifty | +0.001 (0.6) | +0.009 (0.3) |
| room to resistance vs support | -0.000 (-0.06) | -0.002 (-0.26) |
| volume flow (up-volume share, OBV) | -0.004 (-0.14) | -0.024 (-2.09) |
| trend component | +0.009 (1.65) | +0.010 (0.41) |
| short momentum component | -0.018 (-2.15) | -0.009 (-1.25) |
| long momentum component | +0.015 (2.27) | +0.014 (0.8) |
| structure component | -0.006 (-0.27) | -0.001 (-0.35) |
| current model: week technical score | -0.004 (0.03) | +0.000 (-0.42) |
| current model: month technical score | +0.003 (0.78) | +0.007 (0.19) |
| earnings yield (1 / PE) | +0.020 (1.2) | +0.023 (1.6) |
| book / price (1 / PB) | +0.031 (1.32) | +0.018 (1.38) |
| return on equity | -0.011 (-0.57) | +0.002 (-0.03) |
| revenue growth (annual) | +0.015 (0.87) | +0.014 (1.31) |
| net income growth (annual) | -0.012 (-1.06) | +0.022 (2.17) |
| debt / equity | -0.001 (-0.09) | +0.018 (1.87) |
| net margin | -0.009 (-0.69) | -0.003 (-0.12) |

### Month rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 10) | -12.0% total, -6.3%/yr, max drawdown -22.8% | -0.2 | 47.8% | 0.87 |
| first model (technical score) | +29.8% total, +14.3%/yr, max drawdown -19.0% | 0.79 | 60.9% | 0.6 |
| equal weight, all eligible stocks (buy and hold) | +8.5% total, +4.2%/yr, max drawdown -17.3% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Nifty Midcap index (buy and hold) | +12.0% total, +5.8%/yr, max drawdown -18.3% | | | |

New model's ranking skill in the test years: IC -0.017 (t = -0.64, 23 periods).

Model weights fitted on training years: vol_ratio_20_100 +0.027
Sentiment filter chosen on training years: always invested

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.012 (-1.4) | -0.019 (-0.91) |
| 1-month return | +0.008 (0.12) | -0.017 (-0.3) |
| 3-month return | +0.022 (0.84) | -0.018 (-0.28) |
| 6-month momentum (skip last month) | +0.034 (1.72) | +0.016 (0.93) |
| RSI 14 | +0.009 (0.12) | -0.021 (-0.2) |
| MACD histogram / price | -0.007 (-0.68) | -0.027 (-0.75) |
| distance from 50-day average | +0.008 (-0.04) | -0.005 (0.11) |
| distance from 200-day average | +0.037 (1.4) | -0.004 (0.27) |
| position in 55-day range | +0.011 (0.42) | -0.005 (0.21) |
| distance from 52-week high | +0.037 (1.8) | +0.035 (1.03) |
| volume surge (20d vs 100d) | +0.027 (2.32) | +0.007 (-0.64) |
| ATR % (volatility) | +0.008 (0.73) | -0.017 (-0.28) |
| 60-day realised volatility | -0.007 (-0.25) | -0.020 (-0.26) |
| 3-month relative strength vs Nifty | +0.022 (0.84) | -0.018 (-0.28) |
| room to resistance vs support | +0.004 (0.81) | +0.007 (0.67) |
| volume flow (up-volume share, OBV) | +0.002 (-0.46) | -0.039 (-1.54) |
| trend component | +0.030 (1.42) | -0.009 (0.26) |
| short momentum component | +0.003 (0.11) | -0.025 (-0.26) |
| long momentum component | +0.038 (1.82) | -0.001 (0.26) |
| structure component | +0.009 (1.3) | -0.001 (0.47) |
| current model: week technical score | +0.020 (0.66) | -0.021 (-0.12) |
| current model: month technical score | +0.029 (1.16) | -0.015 (0.04) |
| earnings yield (1 / PE) | +0.032 (0.55) | +0.064 (1.83) |
| book / price (1 / PB) | +0.051 (0.99) | +0.050 (1.24) |
| return on equity | -0.010 (-0.53) | +0.006 (0.4) |
| revenue growth (annual) | +nan (nan) | +0.021 (1.36) |
| net income growth (annual) | +nan (nan) | +0.037 (2.42) |
| debt / equity | +0.007 (0.5) | +0.045 (1.69) |
| net margin | -0.011 (-0.65) | +0.003 (0.37) |

## Nifty Bank

14 stocks in the list; about 12 pass the liquidity filter.

### Week rebalance, top 3 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| first model (technical score) | +10.9% total, +5.3%/yr, max drawdown -16.5% | 0.35 | 52.5% | 0.37 |
| equal weight, all eligible stocks (buy and hold) | +33.7% total, +15.6%/yr, max drawdown -19.4% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Bank Nifty index (buy and hold) | +20.9% total, +9.9%/yr, max drawdown -18.3% | | | |

Model weights fitted on training years: none significant
Sentiment filter chosen on training years: None

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | +nan (nan) | n/a |
| 1-month return | +nan (nan) | n/a |
| 3-month return | +nan (nan) | n/a |
| 6-month momentum (skip last month) | +nan (nan) | n/a |
| RSI 14 | +nan (nan) | n/a |
| MACD histogram / price | +nan (nan) | n/a |
| distance from 50-day average | +nan (nan) | n/a |
| distance from 200-day average | +nan (nan) | n/a |
| position in 55-day range | +nan (nan) | n/a |
| distance from 52-week high | +nan (nan) | n/a |
| volume surge (20d vs 100d) | +nan (nan) | n/a |
| ATR % (volatility) | +nan (nan) | n/a |
| 60-day realised volatility | +nan (nan) | n/a |
| 3-month relative strength vs Nifty | +nan (nan) | n/a |
| room to resistance vs support | +nan (nan) | n/a |
| volume flow (up-volume share, OBV) | +nan (nan) | n/a |
| trend component | +nan (nan) | n/a |
| short momentum component | +nan (nan) | n/a |
| long momentum component | +nan (nan) | n/a |
| structure component | +nan (nan) | n/a |
| current model: week technical score | +nan (nan) | n/a |
| current model: month technical score | +nan (nan) | n/a |
| earnings yield (1 / PE) | +nan (nan) | n/a |
| book / price (1 / PB) | +nan (nan) | n/a |
| return on equity | +nan (nan) | n/a |
| revenue growth (annual) | +nan (nan) | n/a |
| net income growth (annual) | +nan (nan) | n/a |
| debt / equity | +nan (nan) | n/a |
| net margin | +nan (nan) | n/a |

### Month rebalance, top 3 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| first model (technical score) | +6.2% total, +3.1%/yr, max drawdown -16.4% | 0.25 | 43.5% | 0.51 |
| equal weight, all eligible stocks (buy and hold) | +33.7% total, +15.6%/yr, max drawdown -19.4% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Bank Nifty index (buy and hold) | +20.9% total, +9.9%/yr, max drawdown -18.3% | | | |

Model weights fitted on training years: none significant
Sentiment filter chosen on training years: None

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | +nan (nan) | n/a |
| 1-month return | +nan (nan) | n/a |
| 3-month return | +nan (nan) | n/a |
| 6-month momentum (skip last month) | +nan (nan) | n/a |
| RSI 14 | +nan (nan) | n/a |
| MACD histogram / price | +nan (nan) | n/a |
| distance from 50-day average | +nan (nan) | n/a |
| distance from 200-day average | +nan (nan) | n/a |
| position in 55-day range | +nan (nan) | n/a |
| distance from 52-week high | +nan (nan) | n/a |
| volume surge (20d vs 100d) | +nan (nan) | n/a |
| ATR % (volatility) | +nan (nan) | n/a |
| 60-day realised volatility | +nan (nan) | n/a |
| 3-month relative strength vs Nifty | +nan (nan) | n/a |
| room to resistance vs support | +nan (nan) | n/a |
| volume flow (up-volume share, OBV) | +nan (nan) | n/a |
| trend component | +nan (nan) | n/a |
| short momentum component | +nan (nan) | n/a |
| long momentum component | +nan (nan) | n/a |
| structure component | +nan (nan) | n/a |
| current model: week technical score | +nan (nan) | n/a |
| current model: month technical score | +nan (nan) | n/a |
| earnings yield (1 / PE) | +nan (nan) | n/a |
| book / price (1 / PB) | +nan (nan) | n/a |
| return on equity | +nan (nan) | n/a |
| revenue growth (annual) | +nan (nan) | n/a |
| net income growth (annual) | +nan (nan) | n/a |
| debt / equity | +nan (nan) | n/a |
| net margin | +nan (nan) | n/a |

## Market sentiment today

nifty_above_200: 1.0, nifty_ret_21: 0.088, vix: 15.778, vix_pctile: 0.69, breadth_200: 0.493, breadth_50: 0.633

Caveats: today's index members are used for past years (survivorship bias, strongest in midcaps); fundamentals use Yahoo annual statements with a 75-day reporting lag and only ~18 months of training; Yahoo data is unofficial.
