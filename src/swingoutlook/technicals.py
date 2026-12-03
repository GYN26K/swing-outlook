"""Technical features and scores on daily bars. Everything is causal (day t sees only days <= t),
so the same code drives today's outlook and the historical backtest.

Input: DataFrame indexed by date with open, high, low, close, volume (split-adjusted).
Each component score is in [-1, 1]; the technical score is 100 x their weighted mean.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from swingoutlook.config import load
from swingoutlook.indicators import atr, macd, obv, pivots, rsi, sma

COMPONENTS = ["trend", "momentum_short", "momentum_long", "structure", "volume", "relative_strength"]


def _clip(x, scale: float):
    return (x / scale).clip(-1, 1)


def _rsi_score(r: pd.Series) -> pd.Series:
    """50->0, 70->+1. Above 75 the stock is stretched, so the score fades (0 at 85, negative after);
    mirrored below 25."""
    base = _clip(r - 50, 20)
    hi = (1 - (r - 75) / 10).clip(-1, 1)
    lo = (-1 + (25 - r) / 10).clip(-1, 1)
    return base.where(r <= 75, hi).where(r >= 25, lo)


def support_resistance(df: pd.DataFrame, at: pd.Series, k: int = 5, lookback: int = 250,
                       merge_atr: float = 0.5) -> pd.DataFrame:
    """Nearest and second-nearest support below / resistance above the close on every day, using
    swing pivots confirmed by that day within `lookback` days. Levels closer than merge_atr x ATR
    are merged. NaN when no level exists on that side."""
    pv = pivots(df, k)
    levels = pd.concat([pv["ph_known"], pv["pl_known"]], axis=1).max(axis=1)  # one level per day max
    lv = levels.to_numpy()
    close, atr_v = df["close"].to_numpy(), at.to_numpy()
    n = len(df)
    out = np.full((n, 4), np.nan)
    known_idx: list[int] = []
    for i in range(n):
        if not np.isnan(lv[i]):
            known_idx.append(i)
        while known_idx and known_idx[0] < i - lookback:
            known_idx.pop(0)
        if not known_idx or np.isnan(atr_v[i]):
            continue
        lvls = np.sort(lv[known_idx])
        merged: list[float] = []
        for x in lvls:
            if merged and x - merged[-1] < merge_atr * atr_v[i]:
                merged[-1] = (merged[-1] + x) / 2
            else:
                merged.append(x)
        m = np.array(merged)
        c = close[i]
        above, below = m[m > c], m[m < c][::-1]
        if len(above):
            out[i, 0] = above[0]
            if len(above) > 1:
                out[i, 1] = above[1]
        if len(below):
            out[i, 2] = below[0]
            if len(below) > 1:
                out[i, 3] = below[1]
    return pd.DataFrame(out, index=df.index, columns=["res1", "res2", "sup1", "sup2"])


def compute(df: pd.DataFrame, index_close: pd.Series | None = None) -> pd.DataFrame:
    """All features and component scores for every day."""
    c, v = df["close"], df["volume"].astype(float)
    f = pd.DataFrame(index=df.index)
    f["close"] = c
    f["sma20"], f["sma50"], f["sma200"] = sma(c, 20), sma(c, 50), sma(c, 200)
    f["atr"] = atr(df, 14)
    f["atr_pct"] = f["atr"] / c * 100
    logret = np.log(c).diff()
    f["vol_annual_pct"] = logret.rolling(60, min_periods=40).std() * np.sqrt(252) * 100
    f["daily_sigma"] = logret.rolling(60, min_periods=40).std()
    f["rsi"] = rsi(c, 14)
    m = macd(c)
    f["macd_hist"] = m["macd_hist"]
    f["ret_5"] = c / c.shift(5) - 1
    f["ret_21"] = c / c.shift(21) - 1
    f["ret_63"] = c / c.shift(63) - 1
    f["ret_126_skip21"] = c.shift(21) / c.shift(126) - 1
    f["high_52w"] = df["high"].rolling(252, min_periods=120).max()
    f["drawdown_52w_pct"] = (c / f["high_52w"] - 1) * 100
    hi55, lo55 = df["high"].rolling(55).max(), df["low"].rolling(55).min()
    prior_hi20, prior_lo20 = df["high"].rolling(20).max().shift(1), df["low"].rolling(20).min().shift(1)
    f["prior_high20"], f["prior_low20"] = prior_hi20, prior_lo20
    sr = support_resistance(df, f["atr"])
    f = f.join(sr)

    # --- trend
    slope50 = f["sma50"] / f["sma50"].shift(20) - 1
    f["s_trend"] = pd.concat([
        _clip(c / f["sma50"] - 1, 0.05),
        _clip(c / f["sma200"] - 1, 0.10),
        _clip(slope50, 0.03),
        np.sign(f["sma20"] - f["sma50"]) * 0.5,
    ], axis=1).mean(axis=1, skipna=False)

    # --- short momentum
    hist_norm = _clip(f["macd_hist"] / c, 0.005)
    hist_rising = np.sign(f["macd_hist"] - f["macd_hist"].shift(3)) * 0.5
    f["s_momentum_short"] = pd.concat([_rsi_score(f["rsi"]), hist_norm, hist_rising,
                                       _clip(f["ret_21"], 0.08)], axis=1).mean(axis=1, skipna=False)

    # --- long momentum (6-month return skipping the last month, the classic momentum factor)
    f["s_momentum_long"] = pd.concat([_clip(f["ret_63"], 0.15), _clip(f["ret_126_skip21"], 0.25)],
                                     axis=1).mean(axis=1, skipna=False)

    # --- structure: where price sits in its range, breakouts, room to resistance vs support
    pos55 = ((c - lo55) / (hi55 - lo55).replace(0, np.nan)) * 2 - 1
    breakout = pd.Series(np.select([c > prior_hi20, c < prior_lo20], [1.0, -1.0], 0.0), index=df.index)
    room_up = (f["res1"] - c).fillna(3 * f["atr"])     # no resistance overhead: plenty of room
    room_dn = (c - f["sup1"]).fillna(3 * f["atr"])
    rr = _clip(np.log((room_up.clip(lower=1e-9)) / room_dn.clip(lower=1e-9)), np.log(3))
    f["s_structure"] = pd.concat([pos55, breakout, rr], axis=1).mean(axis=1, skipna=False)

    # --- volume: is volume confirming the move?
    up_share = (v.where(c.diff() > 0, 0).rolling(20).sum() / v.rolling(20).sum().replace(0, np.nan))
    obv_slope = (obv(df) - obv(df).shift(20)) / (v.rolling(20).mean() * 20).replace(0, np.nan)
    f["vol_ratio_20_100"] = v.rolling(20).mean() / v.rolling(100).mean()
    f["s_volume"] = pd.concat([_clip(up_share - 0.5, 0.15), _clip(obv_slope, 0.3)], axis=1).mean(axis=1, skipna=False)

    # --- relative strength vs the index
    if index_close is not None:
        ic = index_close.reindex(df.index).ffill()
        f["rs_63"] = f["ret_63"] - (ic / ic.shift(63) - 1)
        f["s_relative_strength"] = _clip(f["rs_63"], 0.10)
    else:
        f["rs_63"] = np.nan
        f["s_relative_strength"] = np.nan
    return f


def technical_score(f: pd.DataFrame, horizon: str, weights: dict | None = None) -> pd.Series:
    """Weighted mean of the available component scores x 100. NaN until trend data exists."""
    w = weights or load()["technical_weights"][horizon]
    num = pd.Series(0.0, index=f.index)
    den = pd.Series(0.0, index=f.index)
    for comp in COMPONENTS:
        s = f[f"s_{comp}"]
        ok = s.notna()
        num = num + s.fillna(0) * w[comp]
        den = den + ok * w[comp]
    out = 100 * num / den.replace(0, np.nan)
    return out.where(f["s_trend"].notna() & f["s_momentum_short"].notna())


def risk_flags(row: pd.Series, cfg: dict | None = None) -> list[str]:
    v = (cfg or load())["verdict"]
    flags = []
    if row.get("vol_annual_pct", np.nan) > v["max_annual_vol_pct"]:
        flags.append(f"very volatile: {row['vol_annual_pct']:.0f}% annualised volatility")
    if row.get("atr_pct", np.nan) > v["max_atr_pct"]:
        flags.append(f"large daily swings: average range {row['atr_pct']:.1f}% of price")
    return flags


def risky_series(f: pd.DataFrame, cfg: dict | None = None) -> pd.Series:
    v = (cfg or load())["verdict"]
    return (f["vol_annual_pct"] > v["max_annual_vol_pct"]) | (f["atr_pct"] > v["max_atr_pct"])


def explain(row: pd.Series) -> list[str]:
    """Plain-language reasons from the latest row of features."""
    r: list[str] = []
    c = row["close"]
    if pd.notna(row["sma200"]):
        side50 = "above" if c > row["sma50"] else "below"
        side200 = "above" if c > row["sma200"] else "below"
        r.append(f"Trend: price {c:.2f} is {side50} its 50-day average ({row['sma50']:.2f}) and {side200} "
                 f"its 200-day average ({row['sma200']:.2f}).")
    r.append(f"Momentum: RSI {row['rsi']:.0f}"
             + (" (overbought, pullback risk)" if row["rsi"] > 75 else " (oversold)" if row["rsi"] < 25 else "")
             + f", MACD histogram {'positive' if row['macd_hist'] > 0 else 'negative'}"
             + f", 1-month return {row['ret_21'] * 100:+.1f}%, 3-month {row['ret_63'] * 100:+.1f}%.")
    if pd.notna(row.get("rs_63")):
        r.append(f"Relative strength: {row['rs_63'] * 100:+.1f}% vs Nifty 50 over 3 months.")
    lv = []
    if pd.notna(row["sup1"]):
        lv.append(f"support near {row['sup1']:.2f}")
    if pd.notna(row["res1"]):
        lv.append(f"resistance near {row['res1']:.2f}")
    else:
        lv.append("no swing resistance overhead in the last year")
    if c > row["prior_high20"]:
        lv.append("just broke out above its 20-day high")
    elif c < row["prior_low20"]:
        lv.append("just broke down below its 20-day low")
    r.append("Levels: " + ", ".join(lv) + ".")
    vr = row["vol_ratio_20_100"]
    r.append(f"Volume: 20-day average is {vr:.1f}x the 100-day average; volume flow "
             f"{'supports' if row['s_volume'] > 0.1 else 'works against' if row['s_volume'] < -0.1 else 'is neutral for'} the price move.")
    r.append(f"Volatility: {row['vol_annual_pct']:.0f}% annualised, ATR {row['atr_pct']:.1f}% of price; "
             f"{row['drawdown_52w_pct']:.0f}% from the 52-week high.")
    return r
