# Universe study: which indicators work, and the last 2 years out of sample

Training (all choices made here): 2012-01-01 to 2024-11-30. Test (untouched): 2024-12-01 onwards. Costs: delivery charges + slippage on every trade.

## Nifty 100 (large caps)

100 stocks in the list; about 86 pass the liquidity filter.

### Week rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 10) | +8.5% total, +4.2%/yr, max drawdown -15.0% | 0.38 | 53.5% | 0.52 |
| first model (technical score) | -2.6% total, -1.3%/yr, max drawdown -21.0% | 0.01 | 51.5% | 0.52 |
| equal weight, all eligible stocks (buy and hold) | +20.0% total, +9.5%/yr, max drawdown -13.7% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |

New model's ranking skill in the test years: IC +0.022 (t = 1.06, 99 periods).

Model weights fitted on training years: vol_annual_pct -0.025, ret_5 -0.022, atr_pct -0.021
Sentiment filter chosen on training years: always invested

Sentiment filters tried on training years (new model):

| Filter | CAGR | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| always invested | 11.1% | 0.81 | -34.8% |
| Nifty above 200-day avg | 7.0% | 0.67 | -29.5% |
| breadth: >50% of stocks above 200-day avg | 6.3% | 0.62 | -22.7% |
| VIX below its 1-year 80th percentile | 8.5% | 0.77 | -20.6% |

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.022 (-3.05) | -0.020 (-1.14) |
| 1-month return | -0.007 (-0.89) | -0.003 (-0.16) |
| 3-month return | -0.002 (-0.18) | -0.003 (-0.13) |
| 6-month momentum (skip last month) | +0.004 (0.51) | -0.005 (-0.3) |
| RSI 14 | -0.010 (-1.3) | +0.007 (0.34) |
| MACD histogram / price | -0.010 (-1.39) | -0.010 (-0.64) |
| distance from 50-day average | -0.008 (-0.92) | +0.008 (0.39) |
| distance from 200-day average | +0.003 (0.34) | -0.004 (-0.19) |
| position in 55-day range | -0.004 (-0.47) | +0.003 (0.15) |
| distance from 52-week high | +0.010 (1.02) | +0.020 (1.03) |
| volume surge (20d vs 100d) | -0.002 (-0.32) | +0.035 (2.32) |
| ATR % (volatility) | -0.021 (-2.06) | -0.016 (-0.71) |
| 60-day realised volatility | -0.025 (-2.47) | -0.016 (-0.73) |
| 3-month relative strength vs Nifty | -0.002 (-0.18) | -0.003 (-0.13) |
| room to resistance vs support | -0.007 (-1.3) | -0.026 (-2.45) |
| volume flow (up-volume share, OBV) | +0.000 (0.06) | -0.003 (-0.19) |
| trend component | +0.000 (0.02) | +0.000 (0.02) |
| short momentum component | -0.007 (-0.95) | -0.009 (-0.52) |
| long momentum component | +0.004 (0.41) | -0.002 (-0.12) |
| structure component | -0.009 (-1.47) | -0.018 (-1.21) |
| current model: week technical score | -0.005 (-0.65) | -0.009 (-0.43) |
| current model: month technical score | -0.003 (-0.37) | -0.005 (-0.27) |
| earnings yield (1 / PE) | +0.030 (1.55) | +0.001 (0.07) |
| book / price (1 / PB) | +0.024 (1.09) | +0.005 (0.28) |
| return on equity | -0.002 (-0.11) | -0.004 (-0.29) |
| revenue growth (annual) | +0.021 (0.62) | +0.015 (0.99) |
| net income growth (annual) | -0.026 (-0.84) | -0.002 (-0.13) |
| debt / equity | -0.018 (-0.89) | +0.019 (1.09) |
| net margin | +0.009 (0.63) | -0.007 (-0.48) |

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
| 1-week return | -0.016 (-1.1) | -0.015 (-0.54) |
| 1-month return | +0.001 (0.04) | -0.010 (-0.26) |
| 3-month return | +0.004 (0.24) | -0.033 (-0.88) |
| 6-month momentum (skip last month) | +0.012 (0.68) | -0.017 (-0.48) |
| RSI 14 | -0.001 (-0.05) | +0.008 (0.23) |
| MACD histogram / price | +0.005 (0.29) | +0.023 (0.72) |
| distance from 50-day average | -0.002 (-0.11) | -0.004 (-0.09) |
| distance from 200-day average | +0.019 (0.93) | -0.013 (-0.36) |
| position in 55-day range | -0.003 (-0.16) | -0.012 (-0.32) |
| distance from 52-week high | +0.022 (1.03) | +0.014 (0.36) |
| volume surge (20d vs 100d) | +0.006 (0.45) | +0.009 (0.3) |
| ATR % (volatility) | -0.014 (-0.63) | +0.005 (0.12) |
| 60-day realised volatility | -0.018 (-0.81) | -0.014 (-0.31) |
| 3-month relative strength vs Nifty | +0.004 (0.24) | -0.033 (-0.87) |
| room to resistance vs support | -0.003 (-0.26) | -0.009 (-0.4) |
| volume flow (up-volume share, OBV) | -0.002 (-0.15) | -0.046 (-1.51) |
| trend component | +0.004 (0.2) | -0.024 (-0.63) |
| short momentum component | +0.000 (0.02) | -0.002 (-0.08) |
| long momentum component | +0.014 (0.74) | -0.030 (-0.85) |
| structure component | -0.008 (-0.66) | -0.001 (-0.05) |
| current model: week technical score | -0.001 (-0.04) | -0.025 (-0.7) |
| current model: month technical score | +0.006 (0.36) | -0.029 (-0.79) |
| earnings yield (1 / PE) | +0.051 (1.3) | +0.005 (0.13) |
| book / price (1 / PB) | +0.036 (0.81) | +0.006 (0.17) |
| return on equity | +0.003 (0.09) | -0.009 (-0.31) |
| revenue growth (annual) | +nan (nan) | +0.037 (1.2) |
| net income growth (annual) | +nan (nan) | +0.013 (0.38) |
| debt / equity | +0.001 (0.01) | +0.051 (1.5) |
| net margin | +0.021 (0.84) | -0.025 (-0.91) |

## Nifty Midcap 150

150 stocks in the list; about 119 pass the liquidity filter.

### Week rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 10) | -16.9% total, -8.8%/yr, max drawdown -26.4% | -0.39 | 47.5% | 0.72 |
| first model (technical score) | -16.9% total, -8.8%/yr, max drawdown -23.9% | -0.42 | 44.4% | 0.56 |
| equal weight, all eligible stocks (buy and hold) | +8.5% total, +4.2%/yr, max drawdown -17.3% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Nifty Midcap index (buy and hold) | +12.0% total, +5.8%/yr, max drawdown -18.3% | | | |

New model's ranking skill in the test years: IC +0.021 (t = 1.62, 99 periods).

Model weights fitted on training years: ret_5 -0.030, macd_hist_pct -0.025, vol_annual_pct -0.022, s_momentum_short -0.019, rsi -0.019, ret_21 -0.017, dist_sma50 -0.016, ret_126_skip21 +0.016
Sentiment filter chosen on training years: always invested

Sentiment filters tried on training years (new model):

| Filter | CAGR | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| always invested | 8.0% | 0.47 | -50.2% |
| Nifty above 200-day avg | 2.4% | 0.22 | -42.2% |
| breadth: >50% of stocks above 200-day avg | 2.5% | 0.23 | -38.5% |
| VIX below its 1-year 80th percentile | 6.0% | 0.41 | -29.4% |

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.030 (-4.42) | -0.022 (-1.65) |
| 1-month return | -0.017 (-2.33) | -0.013 (-0.94) |
| 3-month return | -0.000 (-0.05) | +0.005 (0.3) |
| 6-month momentum (skip last month) | +0.016 (2.09) | +0.017 (1.0) |
| RSI 14 | -0.019 (-2.64) | -0.008 (-0.58) |
| MACD histogram / price | -0.025 (-3.81) | -0.020 (-1.62) |
| distance from 50-day average | -0.016 (-2.15) | -0.002 (-0.16) |
| distance from 200-day average | +0.006 (0.76) | +0.007 (0.42) |
| position in 55-day range | -0.010 (-1.43) | -0.000 (-0.02) |
| distance from 52-week high | +0.014 (1.7) | +0.030 (1.62) |
| volume surge (20d vs 100d) | +0.015 (2.21) | -0.004 (-0.3) |
| ATR % (volatility) | -0.013 (-1.68) | -0.010 (-0.59) |
| 60-day realised volatility | -0.022 (-2.69) | -0.014 (-0.82) |
| 3-month relative strength vs Nifty | -0.000 (-0.05) | +0.005 (0.3) |
| room to resistance vs support | +0.002 (0.27) | -0.003 (-0.26) |
| volume flow (up-volume share, OBV) | -0.009 (-1.47) | -0.027 (-2.09) |
| trend component | +0.004 (0.6) | +0.007 (0.41) |
| short momentum component | -0.019 (-2.9) | -0.016 (-1.25) |
| long momentum component | +0.011 (1.49) | +0.014 (0.8) |
| structure component | -0.006 (-0.92) | -0.004 (-0.35) |
| current model: week technical score | -0.005 (-0.7) | -0.006 (-0.42) |
| current model: month technical score | +0.001 (0.09) | +0.003 (0.19) |
| earnings yield (1 / PE) | +0.020 (1.2) | +0.021 (1.6) |
| book / price (1 / PB) | +0.028 (1.32) | +0.018 (1.38) |
| return on equity | -0.008 (-0.57) | -0.000 (-0.03) |
| revenue growth (annual) | +0.019 (0.87) | +0.015 (1.31) |
| net income growth (annual) | -0.017 (-1.06) | +0.020 (2.17) |
| debt / equity | -0.001 (-0.09) | +0.023 (1.87) |
| net margin | -0.009 (-0.69) | -0.001 (-0.12) |

### Month rebalance, top 10 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 10) | +17.7% total, +8.7%/yr, max drawdown -23.8% | 0.54 | 69.6% | 0.66 |
| first model (technical score) | +29.8% total, +14.3%/yr, max drawdown -19.0% | 0.79 | 60.9% | 0.6 |
| equal weight, all eligible stocks (buy and hold) | +8.5% total, +4.2%/yr, max drawdown -17.3% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Nifty Midcap index (buy and hold) | +12.0% total, +5.8%/yr, max drawdown -18.3% | | | |

New model's ranking skill in the test years: IC +0.037 (t = 0.93, 23 periods).

Model weights fitted on training years: s_momentum_long +0.042, drawdown_52w_pct +0.037, ret_5 -0.036, ret_126_skip21 +0.036
Sentiment filter chosen on training years: always invested

Sentiment filters tried on training years (new model):

| Filter | CAGR | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| always invested | 36.5% | 1.55 | -22.3% |
| Nifty above 200-day avg | 27.0% | 1.3 | -26.0% |
| breadth: >50% of stocks above 200-day avg | 25.3% | 1.27 | -23.9% |
| VIX below its 1-year 80th percentile | 25.4% | 1.25 | -22.0% |

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.036 (-2.46) | -0.021 (-0.91) |
| 1-month return | +0.006 (0.37) | -0.011 (-0.3) |
| 3-month return | +0.026 (1.67) | -0.011 (-0.28) |
| 6-month momentum (skip last month) | +0.036 (2.18) | +0.036 (0.93) |
| RSI 14 | +0.010 (0.65) | -0.007 (-0.2) |
| MACD histogram / price | -0.008 (-0.57) | -0.017 (-0.75) |
| distance from 50-day average | +0.010 (0.62) | +0.004 (0.11) |
| distance from 200-day average | +0.034 (1.95) | +0.011 (0.27) |
| position in 55-day range | +0.011 (0.68) | +0.008 (0.21) |
| distance from 52-week high | +0.037 (2.12) | +0.045 (1.03) |
| volume surge (20d vs 100d) | +0.027 (1.97) | -0.017 (-0.64) |
| ATR % (volatility) | +0.011 (0.63) | -0.010 (-0.28) |
| 60-day realised volatility | -0.007 (-0.43) | -0.010 (-0.26) |
| 3-month relative strength vs Nifty | +0.026 (1.67) | -0.012 (-0.28) |
| room to resistance vs support | -0.001 (-0.08) | +0.015 (0.67) |
| volume flow (up-volume share, OBV) | +0.002 (0.13) | -0.045 (-1.54) |
| trend component | +0.030 (1.95) | +0.011 (0.26) |
| short momentum component | -0.007 (-0.52) | -0.007 (-0.26) |
| long momentum component | +0.042 (2.65) | +0.011 (0.26) |
| structure component | +0.008 (0.69) | +0.012 (0.47) |
| current model: week technical score | +0.019 (1.24) | -0.005 (-0.12) |
| current model: month technical score | +0.035 (2.21) | +0.002 (0.04) |
| earnings yield (1 / PE) | +0.022 (0.55) | +0.056 (1.83) |
| book / price (1 / PB) | +0.044 (0.99) | +0.043 (1.24) |
| return on equity | -0.014 (-0.53) | +0.010 (0.4) |
| revenue growth (annual) | +nan (nan) | +0.029 (1.36) |
| net income growth (annual) | +nan (nan) | +0.045 (2.42) |
| debt / equity | +0.014 (0.5) | +0.049 (1.69) |
| net margin | -0.020 (-0.65) | +0.008 (0.37) |

## Nifty Bank

14 stocks in the list; about 12 pass the liquidity filter.

### Week rebalance, top 3 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 3) | +16.9% total, +8.1%/yr, max drawdown -26.5% | 0.46 | 51.5% | 0.45 |
| new model + filter: VIX below its 1-year 80th percentile | +6.4% total, +3.1%/yr, max drawdown -20.9% | 0.27 | 42.4% | 0.41 |
| first model (technical score) | +10.9% total, +5.3%/yr, max drawdown -16.5% | 0.35 | 52.5% | 0.37 |
| equal weight, all eligible stocks (buy and hold) | +33.7% total, +15.6%/yr, max drawdown -19.4% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Bank Nifty index (buy and hold) | +20.9% total, +9.9%/yr, max drawdown -18.3% | | | |

New model's ranking skill in the test years: IC +0.049 (t = 1.48, 99 periods).

Model weights fitted on training years: earnings_yield +0.098, atr_pct -0.055, vol_annual_pct -0.053, ret_5 -0.052, drawdown_52w_pct +0.049, s_momentum_short -0.043, rsi -0.041, macd_hist_pct -0.038
Sentiment filter chosen on training years: VIX below its 1-year 80th percentile

Sentiment filters tried on training years (new model):

| Filter | CAGR | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| always invested | 8.5% | 0.44 | -59.4% |
| Nifty above 200-day avg | 8.7% | 0.5 | -39.2% |
| breadth: >50% of stocks above 200-day avg | 10.8% | 0.6 | -24.3% |
| VIX below its 1-year 80th percentile | 11.4% | 0.61 | -29.6% |

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.052 (-3.34) | -0.065 (-1.84) |
| 1-month return | -0.027 (-1.64) | -0.058 (-1.61) |
| 3-month return | +0.008 (0.47) | -0.054 (-1.48) |
| 6-month momentum (skip last month) | +0.030 (1.79) | +0.012 (0.37) |
| RSI 14 | -0.041 (-2.53) | -0.040 (-1.16) |
| MACD histogram / price | -0.038 (-2.44) | -0.030 (-0.84) |
| distance from 50-day average | -0.029 (-1.69) | -0.038 (-1.12) |
| distance from 200-day average | +0.023 (1.33) | -0.033 (-0.98) |
| position in 55-day range | -0.019 (-1.23) | -0.022 (-0.63) |
| distance from 52-week high | +0.049 (2.71) | -0.022 (-0.67) |
| volume surge (20d vs 100d) | -0.001 (-0.07) | -0.030 (-0.91) |
| ATR % (volatility) | -0.055 (-3.01) | -0.006 (-0.18) |
| 60-day realised volatility | -0.053 (-2.92) | -0.028 (-0.81) |
| 3-month relative strength vs Nifty | +0.008 (0.47) | -0.054 (-1.48) |
| room to resistance vs support | -0.010 (-0.73) | -0.016 (-0.57) |
| volume flow (up-volume share, OBV) | -0.014 (-0.99) | -0.012 (-0.35) |
| trend component | +0.007 (0.42) | -0.014 (-0.41) |
| short momentum component | -0.043 (-2.76) | -0.050 (-1.36) |
| long momentum component | +0.026 (1.51) | -0.021 (-0.57) |
| structure component | -0.022 (-1.6) | -0.045 (-1.48) |
| current model: week technical score | -0.021 (-1.3) | -0.038 (-1.13) |
| current model: month technical score | +0.003 (0.16) | -0.036 (-1.06) |
| earnings yield (1 / PE) | +0.098 (2.1) | +0.019 (0.45) |
| book / price (1 / PB) | +0.087 (1.46) | -0.016 (-0.35) |
| return on equity | +0.046 (1.33) | +0.042 (1.19) |
| revenue growth (annual) | +0.052 (0.77) | -0.015 (-0.4) |
| net income growth (annual) | -0.013 (-0.14) | -0.068 (-2.12) |
| debt / equity | +nan (nan) | n/a |
| net margin | +0.044 (1.02) | +0.040 (1.26) |

### Month rebalance, top 3 picks

**Last 2 years (test):**

| Strategy | Return | Sharpe | Win periods | Turnover |
| --- | --- | --- | --- | --- |
| new model (top 3) | +20.6% total, +10.1%/yr, max drawdown -21.6% | 0.54 | 47.8% | 0.34 |
| first model (technical score) | +6.2% total, +3.1%/yr, max drawdown -16.4% | 0.25 | 43.5% | 0.51 |
| equal weight, all eligible stocks (buy and hold) | +33.7% total, +15.6%/yr, max drawdown -19.4% | | | |
| Nifty 50 index (buy and hold) | +5.1% total, +2.5%/yr, max drawdown -15.6% | | | |
| Bank Nifty index (buy and hold) | +20.9% total, +9.9%/yr, max drawdown -18.3% | | | |

New model's ranking skill in the test years: IC +0.023 (t = 0.33, 23 periods).

Model weights fitted on training years: book_yield +0.242, vol_annual_pct -0.126, atr_pct -0.109, drawdown_52w_pct +0.091
Sentiment filter chosen on training years: always invested

Sentiment filters tried on training years (new model):

| Filter | CAGR | Sharpe | Max drawdown |
| --- | --- | --- | --- |
| always invested | 22.2% | 0.97 | -38.3% |
| Nifty above 200-day avg | 11.6% | 0.65 | -35.1% |
| breadth: >50% of stocks above 200-day avg | 12.9% | 0.72 | -28.2% |
| VIX below its 1-year 80th percentile | 15.5% | 0.82 | -24.9% |

Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):

| Indicator | Train IC (t) | Test IC (t) |
| --- | --- | --- |
| 1-week return | -0.001 (-0.02) | -0.093 (-1.24) |
| 1-month return | -0.027 (-0.79) | -0.096 (-1.33) |
| 3-month return | +0.024 (0.64) | -0.109 (-1.56) |
| 6-month momentum (skip last month) | +0.043 (1.23) | +0.000 (0.0) |
| RSI 14 | -0.025 (-0.77) | -0.043 (-0.64) |
| MACD histogram / price | -0.008 (-0.25) | -0.051 (-0.74) |
| distance from 50-day average | -0.018 (-0.54) | -0.024 (-0.33) |
| distance from 200-day average | +0.046 (1.26) | -0.040 (-0.58) |
| position in 55-day range | -0.023 (-0.69) | -0.059 (-0.79) |
| distance from 52-week high | +0.091 (2.43) | -0.071 (-1.37) |
| volume surge (20d vs 100d) | -0.038 (-1.28) | -0.077 (-0.98) |
| ATR % (volatility) | -0.109 (-2.82) | -0.014 (-0.21) |
| 60-day realised volatility | -0.126 (-3.42) | -0.005 (-0.1) |
| 3-month relative strength vs Nifty | +0.024 (0.64) | -0.109 (-1.56) |
| room to resistance vs support | -0.022 (-0.79) | +0.025 (0.38) |
| volume flow (up-volume share, OBV) | -0.011 (-0.36) | -0.084 (-1.06) |
| trend component | +0.035 (1.0) | -0.048 (-0.72) |
| short momentum component | -0.035 (-1.12) | -0.108 (-1.45) |
| long momentum component | +0.045 (1.32) | -0.032 (-0.47) |
| structure component | -0.032 (-1.06) | -0.012 (-0.17) |
| current model: week technical score | -0.009 (-0.28) | -0.051 (-0.71) |
| current model: month technical score | +0.022 (0.63) | -0.062 (-0.97) |
| earnings yield (1 / PE) | +0.125 (1.66) | +0.049 (0.59) |
| book / price (1 / PB) | +0.242 (2.18) | +0.051 (0.69) |
| return on equity | -0.077 (-1.21) | +0.049 (0.64) |
| revenue growth (annual) | +nan (nan) | -0.047 (-0.85) |
| net income growth (annual) | +nan (nan) | -0.124 (-1.94) |
| debt / equity | +nan (nan) | n/a |
| net margin | -0.100 (-1.01) | +0.022 (0.27) |

## Market sentiment today

nifty_above_200: 1.0, nifty_ret_21: 0.088, vix: 15.778, vix_pctile: 0.69, breadth_200: 0.493, breadth_50: 0.633

Caveats: today's index members are used for past years (survivorship bias, strongest in midcaps); fundamentals use Yahoo annual statements with a 75-day reporting lag and only ~18 months of training; Yahoo data is unofficial.
