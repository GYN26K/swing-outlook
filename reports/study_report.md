# Universe study: which indicators work, and the last 2 years out of sample

Training (all choices made here): 2012-01-01 to 2024-11-30. Test (untouched): 2024-12-01 onwards. Costs: delivery charges + slippage on every trade.

## Nifty 100 (large caps)

100 stocks in the list; about 95 pass the liquidity filter.

### Week rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 10) | +9.4% total, +4.6%/yr, max drawdown -14.4% | 0.4 | 55.6% | 0.54 |
| first model (technical score) | -6.2% total, -3.2%/yr, max drawdown -23.4% | -0.09 | 52.5% | 0.54 |
| equal weight, all eligible stocks (buy and hold) | +19.5% total, +9.3%/yr, max drawdown -14.4% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |

New model's ranking skill in the test years: IC +0.024 (t = 1.16, 99 periods).

Model weights fitted on training years: vol_annual_pct -0.024, ret_5 -0.021, atr_pct -0.020
Sentiment filter chosen on training years: always invested

Sentiment filters tried on training years (new model):

| Filter | CAGR | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| always invested | 9.7% | 0.71 | -34.2% |
| Nifty above 200-day avg | 5.6% | 0.55 | -29.0% |
| breadth: >50% of stocks above 200-day avg | 4.8% | 0.49 | -26.2% |
| VIX below its 1-year 80th percentile | 7.2% | 0.68 | -22.9% |

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.021 (-3.04) | -0.023 (-1.32) |
| 1-month return | -0.008 (-1.07) | -0.008 (-0.4) |
| 3-month return | -0.003 (-0.3) | -0.007 (-0.34) |
| 6-month momentum (skip last month) | +0.004 (0.53) | -0.004 (-0.24) |
| RSI 14 | -0.013 (-1.66) | +0.003 (0.13) |
| MACD histogram / price | -0.011 (-1.56) | -0.009 (-0.56) |
| distance from 50-day average | -0.011 (-1.35) | +0.005 (0.22) |
| distance from 200-day average | +0.001 (0.08) | -0.005 (-0.29) |
| position in 55-day range | -0.006 (-0.76) | +0.001 (0.04) |
| distance from 52-week high | +0.009 (0.92) | +0.019 (0.95) |
| volume surge (20d vs 100d) | -0.001 (-0.22) | +0.028 (1.88) |
| ATR % (volatility) | -0.020 (-2.0) | -0.015 (-0.68) |
| 60-day realised volatility | -0.024 (-2.39) | -0.016 (-0.72) |
| 3-month relative strength vs Nifty | -0.003 (-0.3) | -0.007 (-0.34) |
| room to resistance vs support | -0.006 (-1.16) | -0.022 (-2.21) |
| volume flow (up-volume share, OBV) | +0.001 (0.15) | -0.006 (-0.38) |
| trend component | -0.002 (-0.25) | -0.003 (-0.12) |
| short momentum component | -0.009 (-1.24) | -0.011 (-0.6) |
| long momentum component | +0.004 (0.41) | -0.003 (-0.18) |
| structure component | -0.010 (-1.67) | -0.017 (-1.13) |
| current model: week technical score | -0.006 (-0.77) | -0.011 (-0.54) |
| current model: month technical score | -0.004 (-0.49) | -0.008 (-0.4) |
| earnings yield (1 / PE) | +0.032 (1.69) | +0.006 (0.39) |
| book / price (1 / PB) | +0.024 (1.07) | +0.012 (0.7) |
| return on equity | +0.003 (0.17) | -0.009 (-0.72) |
| revenue growth (annual) | +0.018 (0.52) | +0.018 (1.2) |
| net income growth (annual) | -0.035 (-1.04) | -0.006 (-0.46) |
| debt / equity | -0.020 (-1.04) | +0.021 (1.2) |
| net margin | +0.010 (0.68) | -0.009 (-0.69) |

### Month rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| first model (technical score) | +5.5% total, +2.8%/yr, max drawdown -12.2% | 0.26 | 52.2% | 0.61 |
| equal weight, all eligible stocks (buy and hold) | +19.5% total, +9.3%/yr, max drawdown -14.4% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |

Model weights fitted on training years: none significant
Sentiment filter chosen on training years: None

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.021 (-1.49) | -0.007 (-0.24) |
| 1-month return | -0.006 (-0.33) | -0.018 (-0.46) |
| 3-month return | +0.001 (0.04) | -0.039 (-1.08) |
| 6-month momentum (skip last month) | +0.014 (0.78) | -0.007 (-0.18) |
| RSI 14 | -0.007 (-0.46) | +0.006 (0.19) |
| MACD histogram / price | +0.002 (0.11) | +0.028 (0.89) |
| distance from 50-day average | -0.008 (-0.46) | -0.005 (-0.12) |
| distance from 200-day average | +0.014 (0.72) | -0.016 (-0.45) |
| position in 55-day range | -0.009 (-0.5) | -0.014 (-0.38) |
| distance from 52-week high | +0.018 (0.87) | +0.015 (0.39) |
| volume surge (20d vs 100d) | +0.009 (0.68) | +0.007 (0.26) |
| ATR % (volatility) | -0.010 (-0.44) | +0.003 (0.06) |
| 60-day realised volatility | -0.015 (-0.67) | -0.011 (-0.23) |
| 3-month relative strength vs Nifty | +0.001 (0.04) | -0.039 (-1.08) |
| room to resistance vs support | -0.003 (-0.34) | -0.001 (-0.03) |
| volume flow (up-volume share, OBV) | -0.005 (-0.41) | -0.054 (-1.84) |
| trend component | -0.000 (-0.02) | -0.029 (-0.79) |
| short momentum component | -0.005 (-0.32) | +0.000 (0.0) |
| long momentum component | +0.011 (0.63) | -0.026 (-0.78) |
| structure component | -0.010 (-0.85) | +0.001 (0.04) |
| current model: week technical score | -0.005 (-0.33) | -0.027 (-0.75) |
| current model: month technical score | +0.003 (0.15) | -0.033 (-0.9) |
| earnings yield (1 / PE) | +0.059 (1.69) | +0.015 (0.47) |
| book / price (1 / PB) | +0.040 (0.97) | +0.018 (0.53) |
| return on equity | +0.007 (0.22) | -0.016 (-0.58) |
| revenue growth (annual) | +nan (nan) | +0.044 (1.45) |
| net income growth (annual) | +nan (nan) | +0.004 (0.12) |
| debt / equity | -0.003 (-0.08) | +0.059 (1.75) |
| net margin | +0.018 (0.72) | -0.026 (-0.96) |

## Nifty Midcap 150

150 stocks in the list; about 139 pass the liquidity filter.

### Week rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 10) | +0.6% total, +0.3%/yr, max drawdown -17.3% | 0.11 | 51.5% | 0.74 |
| first model (technical score) | -17.4% total, -9.1%/yr, max drawdown -23.6% | -0.47 | 46.5% | 0.58 |
| equal weight, all eligible stocks (buy and hold) | +8.4% total, +4.1%/yr, max drawdown -17.3% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Nifty Midcap index (buy and hold) | +12.0% total, +5.8%/yr, max drawdown -18.3% | | | |

New model's ranking skill in the test years: IC +0.023 (t = 1.86, 99 periods).

Model weights fitted on training years: ret_5 -0.032, macd_hist_pct -0.025, vol_annual_pct -0.023, s_momentum_short -0.021, rsi -0.021, dist_sma50 -0.018, ret_21 -0.018, s_volume -0.013
Sentiment filter chosen on training years: always invested

Sentiment filters tried on training years (new model):

| Filter | CAGR | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| always invested | 8.1% | 0.47 | -46.4% |
| Nifty above 200-day avg | 2.6% | 0.24 | -35.7% |
| breadth: >50% of stocks above 200-day avg | 1.9% | 0.2 | -42.9% |
| VIX below its 1-year 80th percentile | 6.6% | 0.45 | -28.4% |

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.032 (-5.08) | -0.024 (-1.95) |
| 1-month return | -0.018 (-2.62) | -0.017 (-1.32) |
| 3-month return | -0.003 (-0.39) | -0.004 (-0.22) |
| 6-month momentum (skip last month) | +0.013 (1.89) | +0.008 (0.52) |
| RSI 14 | -0.021 (-3.13) | -0.015 (-1.1) |
| MACD histogram / price | -0.025 (-4.08) | -0.017 (-1.38) |
| distance from 50-day average | -0.018 (-2.63) | -0.009 (-0.59) |
| distance from 200-day average | +0.003 (0.44) | -0.001 (-0.05) |
| position in 55-day range | -0.012 (-1.81) | -0.009 (-0.64) |
| distance from 52-week high | +0.012 (1.54) | +0.022 (1.21) |
| volume surge (20d vs 100d) | +0.011 (1.89) | +0.004 (0.29) |
| ATR % (volatility) | -0.014 (-1.82) | -0.008 (-0.53) |
| 60-day realised volatility | -0.023 (-2.96) | -0.014 (-0.92) |
| 3-month relative strength vs Nifty | -0.003 (-0.39) | -0.004 (-0.22) |
| room to resistance vs support | +0.003 (0.54) | -0.001 (-0.06) |
| volume flow (up-volume share, OBV) | -0.013 (-2.25) | -0.028 (-2.41) |
| trend component | +0.001 (0.12) | -0.002 (-0.12) |
| short momentum component | -0.021 (-3.44) | -0.018 (-1.44) |
| long momentum component | +0.009 (1.18) | +0.005 (0.27) |
| structure component | -0.007 (-1.22) | -0.005 (-0.51) |
| current model: week technical score | -0.008 (-1.19) | -0.012 (-0.81) |
| current model: month technical score | -0.002 (-0.34) | -0.006 (-0.37) |
| earnings yield (1 / PE) | +0.017 (1.11) | +0.022 (1.72) |
| book / price (1 / PB) | +0.030 (1.67) | +0.021 (1.75) |
| return on equity | -0.018 (-1.44) | -0.000 (-0.03) |
| revenue growth (annual) | +0.016 (0.88) | +0.013 (1.23) |
| net income growth (annual) | -0.016 (-1.07) | +0.019 (2.4) |
| debt / equity | -0.001 (-0.05) | +0.017 (1.42) |
| net margin | -0.014 (-1.09) | +0.004 (0.34) |

### Month rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 10) | +3.9% total, +2.0%/yr, max drawdown -21.4% | 0.2 | 60.9% | 0.79 |
| first model (technical score) | +26.8% total, +13.0%/yr, max drawdown -19.1% | 0.7 | 60.9% | 0.62 |
| equal weight, all eligible stocks (buy and hold) | +8.4% total, +4.1%/yr, max drawdown -17.3% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Nifty Midcap index (buy and hold) | +12.0% total, +5.8%/yr, max drawdown -18.3% | | | |

New model's ranking skill in the test years: IC +0.016 (t = 0.49, 23 periods).

Model weights fitted on training years: ret_5 -0.039, s_momentum_long +0.037, ret_126_skip21 +0.033
Sentiment filter chosen on training years: always invested

Sentiment filters tried on training years (new model):

| Filter | CAGR | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| always invested | 34.9% | 1.41 | -24.7% |
| Nifty above 200-day avg | 23.6% | 1.13 | -24.0% |
| breadth: >50% of stocks above 200-day avg | 21.7% | 1.08 | -28.6% |
| VIX below its 1-year 80th percentile | 24.0% | 1.13 | -20.1% |

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.039 (-2.86) | -0.020 (-0.9) |
| 1-month return | -0.003 (-0.18) | -0.016 (-0.45) |
| 3-month return | +0.020 (1.28) | -0.024 (-0.58) |
| 6-month momentum (skip last month) | +0.033 (2.08) | +0.022 (0.59) |
| RSI 14 | +0.002 (0.12) | -0.014 (-0.43) |
| MACD histogram / price | -0.013 (-0.97) | -0.015 (-0.65) |
| distance from 50-day average | +0.001 (0.07) | -0.003 (-0.07) |
| distance from 200-day average | +0.030 (1.7) | -0.000 (-0.01) |
| position in 55-day range | +0.005 (0.35) | -0.001 (-0.02) |
| distance from 52-week high | +0.030 (1.73) | +0.035 (0.8) |
| volume surge (20d vs 100d) | +0.023 (1.8) | -0.009 (-0.35) |
| ATR % (volatility) | +0.011 (0.68) | -0.009 (-0.25) |
| 60-day realised volatility | -0.006 (-0.35) | -0.012 (-0.35) |
| 3-month relative strength vs Nifty | +0.020 (1.28) | -0.024 (-0.58) |
| room to resistance vs support | +0.001 (0.13) | +0.010 (0.45) |
| volume flow (up-volume share, OBV) | -0.004 (-0.3) | -0.042 (-1.5) |
| trend component | +0.023 (1.48) | -0.002 (-0.05) |
| short momentum component | -0.014 (-1.04) | -0.011 (-0.41) |
| long momentum component | +0.037 (2.37) | +0.001 (0.01) |
| structure component | +0.007 (0.61) | +0.004 (0.17) |
| current model: week technical score | +0.012 (0.79) | -0.013 (-0.34) |
| current model: month technical score | +0.027 (1.7) | -0.009 (-0.22) |
| earnings yield (1 / PE) | +0.015 (0.39) | +0.051 (1.72) |
| book / price (1 / PB) | +0.047 (1.27) | +0.041 (1.32) |
| return on equity | -0.033 (-1.34) | +0.010 (0.44) |
| revenue growth (annual) | +nan (nan) | +0.030 (1.75) |
| net income growth (annual) | +nan (nan) | +0.040 (2.73) |
| debt / equity | +0.024 (0.89) | +0.036 (1.29) |
| net margin | -0.026 (-0.9) | +0.011 (0.49) |

## Nifty Bank

14 stocks in the list; about 14 pass the liquidity filter.

### Week rebalance, top 3 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 3) | +32.0% total, +14.9%/yr, max drawdown -15.7% | 0.81 | 56.6% | 0.34 |
| new model + filter: breadth: >50% of stocks above 200-day avg | +5.9% total, +2.9%/yr, max drawdown -10.3% | 0.31 | 35.4% | 0.24 |
| first model (technical score) | +16.5% total, +7.9%/yr, max drawdown -17.6% | 0.49 | 51.5% | 0.38 |
| equal weight, all eligible stocks (buy and hold) | +36.5% total, +16.8%/yr, max drawdown -18.5% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Bank Nifty index (buy and hold) | +20.9% total, +9.9%/yr, max drawdown -18.3% | | | |

New model's ranking skill in the test years: IC +0.036 (t = 1.18, 99 periods).

Model weights fitted on training years: earnings_yield +0.093, vol_annual_pct -0.069, atr_pct -0.063, drawdown_52w_pct +0.056, s_momentum_short -0.043, rsi -0.035, ret_126_skip21 +0.033, macd_hist_pct -0.032
Sentiment filter chosen on training years: breadth: >50% of stocks above 200-day avg

Sentiment filters tried on training years (new model):

| Filter | CAGR | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| always invested | 19.0% | 0.89 | -49.1% |
| Nifty above 200-day avg | 13.1% | 0.77 | -35.1% |
| breadth: >50% of stocks above 200-day avg | 15.7% | 0.92 | -21.2% |
| VIX below its 1-year 80th percentile | 15.8% | 0.89 | -26.7% |

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.026 (-1.85) | -0.066 (-1.96) |
| 1-month return | -0.028 (-1.84) | -0.051 (-1.46) |
| 3-month return | +0.009 (0.59) | -0.056 (-1.54) |
| 6-month momentum (skip last month) | +0.033 (2.14) | +0.007 (0.22) |
| RSI 14 | -0.035 (-2.46) | -0.040 (-1.2) |
| MACD histogram / price | -0.032 (-2.26) | -0.034 (-0.95) |
| distance from 50-day average | -0.018 (-1.2) | -0.032 (-0.97) |
| distance from 200-day average | +0.023 (1.41) | -0.030 (-0.88) |
| position in 55-day range | -0.010 (-0.67) | -0.023 (-0.69) |
| distance from 52-week high | +0.056 (3.29) | -0.025 (-0.76) |
| volume surge (20d vs 100d) | -0.005 (-0.36) | -0.042 (-1.33) |
| ATR % (volatility) | -0.063 (-3.78) | -0.006 (-0.16) |
| 60-day realised volatility | -0.069 (-4.15) | -0.018 (-0.52) |
| 3-month relative strength vs Nifty | +0.009 (0.59) | -0.056 (-1.54) |
| room to resistance vs support | -0.013 (-1.03) | -0.035 (-1.35) |
| volume flow (up-volume share, OBV) | -0.009 (-0.67) | -0.003 (-0.1) |
| trend component | +0.001 (0.04) | -0.017 (-0.49) |
| short momentum component | -0.043 (-3.03) | -0.059 (-1.66) |
| long momentum component | +0.021 (1.34) | -0.024 (-0.68) |
| structure component | -0.013 (-0.97) | -0.060 (-2.07) |
| current model: week technical score | -0.011 (-0.75) | -0.037 (-1.1) |
| current model: month technical score | +0.004 (0.25) | -0.034 (-1.0) |
| earnings yield (1 / PE) | +0.093 (2.11) | +0.025 (0.66) |
| book / price (1 / PB) | +0.068 (1.18) | -0.013 (-0.3) |
| return on equity | +0.060 (1.83) | +0.027 (0.88) |
| revenue growth (annual) | +0.017 (0.29) | -0.013 (-0.37) |
| net income growth (annual) | -0.009 (-0.12) | -0.071 (-2.44) |
| debt / equity | +nan (nan) | n/a |
| net margin | +0.051 (1.26) | +0.034 (1.19) |

### Month rebalance, top 3 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 3) | +24.5% total, +11.9%/yr, max drawdown -13.9% | 0.8 | 56.5% | 0.2 |
| first model (technical score) | -0.6% total, -0.3%/yr, max drawdown -19.4% | 0.07 | 52.2% | 0.54 |
| equal weight, all eligible stocks (buy and hold) | +36.5% total, +16.8%/yr, max drawdown -18.5% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Bank Nifty index (buy and hold) | +20.9% total, +9.9%/yr, max drawdown -18.3% | | | |

New model's ranking skill in the test years: IC +0.025 (t = 0.4, 23 periods).

Model weights fitted on training years: vol_annual_pct -0.086
Sentiment filter chosen on training years: always invested

Sentiment filters tried on training years (new model):

| Filter | CAGR | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| always invested | 22.7% | 1.01 | -37.0% |
| Nifty above 200-day avg | 10.6% | 0.64 | -31.2% |
| breadth: >50% of stocks above 200-day avg | 11.3% | 0.72 | -25.4% |
| VIX below its 1-year 80th percentile | 16.2% | 0.88 | -23.1% |

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.049 (-1.51) | -0.100 (-1.47) |
| 1-month return | -0.044 (-1.35) | -0.077 (-1.17) |
| 3-month return | +0.002 (0.07) | -0.078 (-1.13) |
| 6-month momentum (skip last month) | +0.020 (0.62) | +0.023 (0.34) |
| RSI 14 | -0.055 (-1.77) | -0.046 (-0.79) |
| MACD histogram / price | -0.048 (-1.51) | -0.045 (-0.68) |
| distance from 50-day average | -0.044 (-1.36) | -0.029 (-0.46) |
| distance from 200-day average | +0.009 (0.27) | -0.020 (-0.33) |
| position in 55-day range | -0.039 (-1.3) | -0.059 (-0.88) |
| distance from 52-week high | +0.058 (1.61) | -0.047 (-0.99) |
| volume surge (20d vs 100d) | +0.006 (0.21) | -0.074 (-1.04) |
| ATR % (volatility) | -0.066 (-1.84) | -0.027 (-0.42) |
| 60-day realised volatility | -0.086 (-2.33) | -0.025 (-0.4) |
| 3-month relative strength vs Nifty | +0.002 (0.07) | -0.078 (-1.13) |
| room to resistance vs support | -0.026 (-1.09) | +0.054 (0.95) |
| volume flow (up-volume share, OBV) | +0.005 (0.2) | -0.059 (-0.83) |
| trend component | +0.011 (0.35) | -0.044 (-0.68) |
| short momentum component | -0.027 (-0.86) | -0.122 (-1.86) |
| long momentum component | +0.041 (1.23) | -0.004 (-0.06) |
| structure component | -0.036 (-1.32) | +0.009 (0.14) |
| current model: week technical score | -0.003 (-0.08) | -0.042 (-0.66) |
| current model: month technical score | +0.006 (0.18) | -0.052 (-0.86) |
| earnings yield (1 / PE) | +0.120 (1.62) | +0.047 (0.58) |
| book / price (1 / PB) | +0.206 (1.81) | +0.031 (0.45) |
| return on equity | -0.037 (-0.53) | +0.032 (0.5) |
| revenue growth (annual) | +nan (nan) | -0.034 (-0.61) |
| net income growth (annual) | +nan (nan) | -0.133 (-2.07) |
| debt / equity | +nan (nan) | n/a |
| net margin | -0.072 (-0.81) | +0.018 (0.23) |

## Market sentiment today

nifty_above_200: 1.0, nifty_ret_21: 0.071, vix: 15.778, vix_pctile: 0.688, breadth_200: 0.552, breadth_50: 0.862

Caveats: today's index members are used for past years (survivorship bias, strongest in midcaps); fundamentals use Yahoo annual statements with a 75-day reporting lag and only ~18 months of training; Yahoo data is unofficial.
