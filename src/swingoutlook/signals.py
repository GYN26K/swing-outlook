"""Classic chart indicators, each turned into a daily Buy (+1) / Sell (-1) / Hold (0) vote with the
textbook rule, plus a plain-language reason for the latest day. All causal (day t uses days <= t).

The rules are the standard ones traders quote; whether any of them actually predicts anything is
measured separately (reliability.py) and shown next to every vote.
"""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np
import pandas as pd

from swingoutlook import indicators as I

GROUPS = {"Trend": [], "Momentum": [], "Volatility": [], "Volume": [], "Price levels": []}


@dataclass(frozen=True)
class Spec:
    key: str
    name: str
    group: str
    rule: str          # one line: how the vote is decided


SPECS = [
    Spec("sma20", "Price vs 20-day average", "Trend", "Buy above, Sell below"),
    Spec("sma50", "Price vs 50-day average", "Trend", "Buy above, Sell below"),
    Spec("sma200", "Price vs 200-day average", "Trend", "Buy above, Sell below"),
    Spec("golden_cross", "50-day vs 200-day average", "Trend", "Buy if 50 above 200 (golden cross), Sell if below (death cross)"),
    Spec("ema_9_21", "EMA 9 vs EMA 21", "Trend", "Buy if fast above slow, Sell if below"),
    Spec("adx", "ADX / DMI (14)", "Trend", "Buy if ADX>20 and +DI>-DI, Sell if ADX>20 and -DI>+DI, else Hold (no trend)"),
    Spec("supertrend", "Supertrend (10, 3)", "Trend", "Buy in uptrend, Sell in downtrend"),
    Spec("psar", "Parabolic SAR", "Trend", "Buy when SAR below price, Sell when above"),
    Spec("ichimoku", "Ichimoku cloud", "Trend", "Buy above the cloud, Sell below, Hold inside"),
    Spec("rsi", "RSI (14)", "Momentum", "Buy below 30 (oversold), Sell above 70 (overbought), else Hold"),
    Spec("macd", "MACD vs signal line", "Momentum", "Buy if MACD above signal, Sell if below"),
    Spec("macd_hist", "MACD histogram direction", "Momentum", "Buy if rising 3 days, Sell if falling 3 days"),
    Spec("stoch", "Stochastic (14, 3)", "Momentum", "Buy if below 20 and %K crosses above %D, Sell if above 80 and %K below %D"),
    Spec("williams", "Williams %R (14)", "Momentum", "Buy below -80, Sell above -20"),
    Spec("cci", "CCI (20)", "Momentum", "Buy below -100 (oversold), Sell above +100 (overbought)"),
    Spec("roc", "Rate of change (12)", "Momentum", "Buy if positive, Sell if negative"),
    Spec("mom_6m", "6-month momentum (skip last month)", "Momentum", "Buy if positive, Sell if negative"),
    Spec("bollinger", "Bollinger Bands (20, 2)", "Volatility", "Buy below lower band, Sell above upper band"),
    Spec("obv", "On-balance volume (20-day trend)", "Volume", "Buy if OBV rising, Sell if falling"),
    Spec("mfi", "Money flow index (14)", "Volume", "Buy below 20, Sell above 80"),
    Spec("vol_breakout", "Breakout on volume", "Volume", "Buy on close above 20-day high with 1.5x volume, Sell on breakdown below 20-day low with 1.5x volume"),
    Spec("high_52w", "Near 52-week high", "Price levels", "Buy within 5% of the 52-week high, Sell if more than 30% below it"),
    Spec("sup_res", "Support / resistance", "Price levels", "Buy within 1 ATR above support, Sell within 1 ATR below resistance"),
    Spec("candle", "Last candle pattern", "Price levels", "Buy on bullish engulfing or hammer, Sell on bearish engulfing or shooting star"),
]
BY_KEY = {s.key: s for s in SPECS}


def compute(df: pd.DataFrame, sup: pd.Series | None = None, res: pd.Series | None = None) -> tuple[pd.DataFrame, pd.DataFrame]:
    """(votes, values): votes has one column per indicator in {-1, 0, 1} (NaN while warming up)."""
    c, h, lo, o, v = df["close"], df["high"], df["low"], df["open"], df["volume"].astype(float)
    val = pd.DataFrame(index=df.index)
    val["close"] = c
    for n in (20, 50, 200):
        val[f"sma{n}"] = I.sma(c, n)
    val["ema9"], val["ema21"] = I.ema(c, 9), I.ema(c, 21)
    val = val.join(I.adx(df)).join(I.ichimoku(df)).join(I.bollinger(c)).join(I.stochastic(df)).join(I.macd(c))
    val["supertrend"], val["psar"] = I.supertrend(df), I.psar(df)
    val["rsi"], val["williams"], val["cci"], val["mfi"] = I.rsi(c), I.williams_r(df), I.cci(df), I.mfi(df)
    val["roc"] = (c / c.shift(12) - 1) * 100
    val["mom_6m"] = (c.shift(21) / c.shift(126) - 1) * 100
    ob = I.obv(df)
    val["obv_chg"] = (ob - ob.shift(20)) / (v.rolling(20).mean() * 20).replace(0, np.nan)
    val["hi20"], val["lo20"] = h.rolling(20).max().shift(1), lo.rolling(20).min().shift(1)
    val["vol_x"] = v / v.rolling(20).mean().shift(1)
    val["hi52"] = h.rolling(252, min_periods=120).max()
    val["atr"] = I.atr(df)
    val["sup"] = sup if sup is not None else np.nan
    val["res"] = res if res is not None else np.nan

    def sign(cond_buy, cond_sell, ready):
        out = pd.Series(np.select([cond_buy, cond_sell], [1.0, -1.0], 0.0), index=df.index)
        return out.where(ready)

    vt = pd.DataFrame(index=df.index)
    for n in (20, 50, 200):
        m = val[f"sma{n}"]
        vt[f"sma{n}"] = sign(c > m, c < m, m.notna())
    vt["golden_cross"] = sign(val.sma50 > val.sma200, val.sma50 < val.sma200, val.sma200.notna())
    vt["ema_9_21"] = sign(val.ema9 > val.ema21, val.ema9 < val.ema21, val.ema21.notna())
    trend = val.adx > 20
    vt["adx"] = sign(trend & (val.plus_di > val.minus_di), trend & (val.minus_di > val.plus_di), val.adx.notna())
    vt["supertrend"] = val.supertrend
    vt["psar"] = val.psar
    top, bot = val[["span_a", "span_b"]].max(axis=1), val[["span_a", "span_b"]].min(axis=1)
    vt["ichimoku"] = sign(c > top, c < bot, val.span_b.notna())
    vt["rsi"] = sign(val.rsi < 30, val.rsi > 70, val.rsi.notna())
    vt["macd"] = sign(val.macd > val.macd_signal, val.macd < val.macd_signal, val.macd_signal.notna())
    hd = val.macd_hist.diff()
    vt["macd_hist"] = sign((hd > 0) & (hd.shift(1) > 0) & (hd.shift(2) > 0),
                           (hd < 0) & (hd.shift(1) < 0) & (hd.shift(2) < 0), val.macd_hist.notna())
    k, d = val.stoch_k, val.stoch_d
    vt["stoch"] = sign((k < 20) & (k > d), (k > 80) & (k < d), d.notna())
    vt["williams"] = sign(val.williams < -80, val.williams > -20, val.williams.notna())
    vt["cci"] = sign(val.cci < -100, val.cci > 100, val.cci.notna())
    vt["roc"] = sign(val.roc > 0, val.roc < 0, val.roc.notna())
    vt["mom_6m"] = sign(val.mom_6m > 0, val.mom_6m < 0, val.mom_6m.notna())
    vt["bollinger"] = sign(c < val.bb_lo, c > val.bb_up, val.bb_up.notna())
    vt["obv"] = sign(val.obv_chg > 0.05, val.obv_chg < -0.05, val.obv_chg.notna())
    vt["mfi"] = sign(val.mfi < 20, val.mfi > 80, val.mfi.notna())
    vt["vol_breakout"] = sign((c > val.hi20) & (val.vol_x > 1.5), (c < val.lo20) & (val.vol_x > 1.5), val.hi20.notna())
    dist = c / val.hi52 - 1
    vt["high_52w"] = sign(dist > -0.05, dist < -0.30, val.hi52.notna())
    near_sup = (c - val.sup).between(0, val.atr)
    near_res = (val.res - c).between(0, val.atr)
    vt["sup_res"] = sign(near_sup & ~near_res, near_res & ~near_sup, val.atr.notna())
    body = (c - o).abs()
    rng = (h - lo).replace(0, np.nan)
    upper = h - pd.concat([o, c], axis=1).max(axis=1)
    lower = pd.concat([o, c], axis=1).min(axis=1) - lo
    po, pc = o.shift(1), c.shift(1)
    bull = ((pc < po) & (c > o) & (c >= po) & (o <= pc)) | ((lower >= 2 * body) & (upper <= 0.1 * rng) & (body > 0))
    bear = ((pc > po) & (c < o) & (c <= po) & (o >= pc)) | ((upper >= 2 * body) & (lower <= 0.1 * rng) & (body > 0))
    vt["candle"] = sign(bull & ~bear, bear & ~bull, pc.notna())
    return vt[[s.key for s in SPECS]], val


def reason(key: str, r: pd.Series, vote: float) -> str:
    """Short reading of the indicator on the latest day."""
    c = r["close"]
    f = {
        "sma20": lambda: f"price {c:.2f} vs 20-day avg {r.sma20:.2f}",
        "sma50": lambda: f"price {c:.2f} vs 50-day avg {r.sma50:.2f}",
        "sma200": lambda: f"price {c:.2f} vs 200-day avg {r.sma200:.2f}",
        "golden_cross": lambda: f"50-day {r.sma50:.2f} vs 200-day {r.sma200:.2f}",
        "ema_9_21": lambda: f"EMA9 {r.ema9:.2f} vs EMA21 {r.ema21:.2f}",
        "adx": lambda: f"ADX {r.adx:.0f}, +DI {r.plus_di:.0f}, -DI {r.minus_di:.0f}",
        "supertrend": lambda: "uptrend" if r.supertrend > 0 else "downtrend",
        "psar": lambda: "SAR below price" if r.psar > 0 else "SAR above price",
        "ichimoku": lambda: f"cloud {min(r.span_a, r.span_b):.2f} to {max(r.span_a, r.span_b):.2f}",
        "rsi": lambda: f"RSI {r.rsi:.0f}",
        "macd": lambda: f"MACD {r.macd:.2f} vs signal {r.macd_signal:.2f}",
        "macd_hist": lambda: f"histogram {r.macd_hist:.2f}",
        "stoch": lambda: f"%K {r.stoch_k:.0f}, %D {r.stoch_d:.0f}",
        "williams": lambda: f"%R {r.williams:.0f}",
        "cci": lambda: f"CCI {r.cci:.0f}",
        "roc": lambda: f"12-day change {r.roc:+.1f}%",
        "mom_6m": lambda: f"6-month return (ex last month) {r.mom_6m:+.1f}%",
        "bollinger": lambda: f"bands {r.bb_lo:.2f} to {r.bb_up:.2f}",
        "obv": lambda: f"OBV 20-day change {r.obv_chg:+.2f}x avg volume",
        "mfi": lambda: f"MFI {r.mfi:.0f}",
        "vol_breakout": lambda: f"20-day range {r.lo20:.2f} to {r.hi20:.2f}, volume {r.vol_x:.1f}x",
        "high_52w": lambda: f"{(c / r.hi52 - 1) * 100:+.1f}% from 52-week high {r.hi52:.2f}",
        "sup_res": lambda: (f"support {r.sup:.2f}" if pd.notna(r.sup) else "no support") + ", "
                           + (f"resistance {r.res:.2f}" if pd.notna(r.res) else "no resistance"),
        "candle": lambda: {1: "bullish pattern", -1: "bearish pattern"}.get(int(vote) if vote == vote else 0, "no pattern"),
    }
    try:
        return f[key]()
    except Exception:  # noqa: BLE001
        return "n/a"
