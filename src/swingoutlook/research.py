"""Cross-sectional research on a stock universe: test every indicator on its own, add a market
sentiment (regime) filter, build a ranking model on TRAINING years only, then measure a top-N
weekly / monthly portfolio on the untouched TEST period after costs.

Wide frames throughout: index = trading dates, columns = symbols.
"""
from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd

from swingoutlook import technicals
from swingoutlook.config import PROJECT_ROOT, load
from swingoutlook.costs import round_trip_pct

log = logging.getLogger(__name__)

# Features tested one by one. Sign is NOT assumed: the training data decides it.
TECH_FEATURES = {
    "ret_5": "1-week return",
    "ret_21": "1-month return",
    "ret_63": "3-month return",
    "ret_126_skip21": "6-month momentum (skip last month)",
    "rsi": "RSI 14",
    "macd_hist_pct": "MACD histogram / price",
    "dist_sma50": "distance from 50-day average",
    "dist_sma200": "distance from 200-day average",
    "pos55": "position in 55-day range",
    "drawdown_52w_pct": "distance from 52-week high",
    "vol_ratio_20_100": "volume surge (20d vs 100d)",
    "atr_pct": "ATR % (volatility)",
    "vol_annual_pct": "60-day realised volatility",
    "rs_63": "3-month relative strength vs Nifty",
    "room_ratio": "room to resistance vs support",
    "s_volume": "volume flow (up-volume share, OBV)",
    "s_trend": "trend component",
    "s_momentum_short": "short momentum component",
    "s_momentum_long": "long momentum component",
    "s_structure": "structure component",
    "tech_week": "current model: week technical score",
    "tech_month": "current model: month technical score",
}
FUND_FEATURES = {
    "earnings_yield": "earnings yield (1 / PE)",
    "book_yield": "book / price (1 / PB)",
    "roe": "return on equity",
    "rev_growth": "revenue growth (annual)",
    "ni_growth": "net income growth (annual)",
    "debt_equity": "debt / equity",
    "net_margin": "net margin",
}


# ----------------------------------------------------------------------------- features

def stock_features(df: pd.DataFrame, index_close: pd.Series | None) -> pd.DataFrame:
    f = technicals.compute(df, index_close)
    c = f["close"]
    f["macd_hist_pct"] = f["macd_hist"] / c
    f["dist_sma50"] = c / f["sma50"] - 1
    f["dist_sma200"] = c / f["sma200"] - 1
    hi55, lo55 = df["high"].rolling(55).max(), df["low"].rolling(55).min()
    f["pos55"] = (c - lo55) / (hi55 - lo55).replace(0, np.nan)
    room_up = (f["res1"] - c).fillna(3 * f["atr"])
    room_dn = (c - f["sup1"]).fillna(3 * f["atr"])
    f["room_ratio"] = np.log(room_up.clip(lower=1e-9) / room_dn.clip(lower=1e-9))
    f["tech_week"] = technicals.technical_score(f, "week")
    f["tech_month"] = technicals.technical_score(f, "month")
    f["traded_value_cr"] = (df["close"] * df["volume"]).rolling(20).median() / 1e7
    return f


def fundamentals_pit(symbol: str, dates: pd.DatetimeIndex, close: pd.Series, fund_dir: Path,
                     lag_days: int = 75) -> pd.DataFrame:
    """Approximate point-in-time fundamentals from Yahoo annual statements. A fiscal year's
    numbers are used only from period end + lag_days (Indian companies report annual results
    within ~60 days). Market cap uses today's share count on split-adjusted prices."""
    out = pd.DataFrame(index=dates, columns=list(FUND_FEATURES), dtype=float)
    try:
        inc = pd.read_csv(fund_dir / f"{symbol}_income_stmt.csv", index_col=0)
        bal = pd.read_csv(fund_dir / f"{symbol}_balance_sheet.csv", index_col=0)
        info = json.loads((fund_dir / f"{symbol}_info.json").read_text())
    except (FileNotFoundError, ValueError):
        return out
    inc.columns, bal.columns = pd.to_datetime(inc.columns), pd.to_datetime(bal.columns)

    def row(df, *names):
        for n in names:
            if n in df.index:
                return pd.to_numeric(df.loc[n], errors="coerce")
        return pd.Series(np.nan, index=df.columns)

    rev = row(inc, "Total Revenue", "Operating Revenue")
    ni = row(inc, "Net Income Common Stockholders", "Net Income", "Net Income From Continuing Operation Net Minority Interest")
    eq = row(bal, "Stockholders Equity", "Common Stock Equity", "Total Equity Gross Minority Interest")
    debt = row(bal, "Total Debt")
    shares = info.get("sharesOutstanding") or info.get("impliedSharesOutstanding")
    periods = sorted(set(inc.columns) | set(bal.columns))
    rows = []
    for p in periods:
        prev = [q for q in periods if q < p - pd.Timedelta(days=300)]
        pp = prev[-1] if prev else None
        r = {"available": p + pd.Timedelta(days=lag_days)}
        r["ni"] = ni.get(p, np.nan)
        r["eq"] = eq.get(p, np.nan)
        r["roe"] = r["ni"] / r["eq"] if r["eq"] and r["eq"] > 0 else np.nan
        r["rev_growth"] = rev.get(p, np.nan) / rev.get(pp, np.nan) - 1 if pp is not None else np.nan
        prev_ni = ni.get(pp, np.nan) if pp is not None else np.nan
        r["ni_growth"] = (r["ni"] - prev_ni) / abs(prev_ni) if prev_ni and prev_ni == prev_ni and prev_ni != 0 else np.nan
        r["debt_equity"] = debt.get(p, np.nan) / r["eq"] if r["eq"] and r["eq"] > 0 else np.nan
        r["net_margin"] = r["ni"] / rev.get(p, np.nan) if rev.get(p, np.nan) else np.nan
        rows.append(r)
    if not rows:
        return out
    st = pd.DataFrame(rows).sort_values("available").set_index("available")
    st = st[~st.index.duplicated(keep="last")]
    st = st.reindex(dates, method="ffill")
    for k in ("roe", "rev_growth", "ni_growth", "debt_equity", "net_margin"):
        out[k] = st[k].astype(float)
    if shares:
        mcap = close.reindex(dates) * float(shares)
        out["earnings_yield"] = st["ni"].astype(float) / mcap
        out["book_yield"] = st["eq"].astype(float) / mcap
    if info.get("sector") == "Financial Services":
        out["debt_equity"] = np.nan
    return out.clip(-5, 5)


@dataclass
class Universe:
    prices: dict[str, pd.DataFrame]
    feats: dict[str, pd.DataFrame]          # feature name -> wide frame
    open_: pd.DataFrame
    close: pd.DataFrame
    meta: pd.DataFrame                      # symbol, industry, index membership
    market: dict[str, pd.Series] = field(default_factory=dict)


def build_universe(symbols: list[str], loader, meta: pd.DataFrame | None = None,
                   fund_dir: Path | None = None, start: str = "2011-01-01") -> Universe:
    try:
        nifty = loader("NIFTY50")
    except Exception:  # noqa: BLE001
        nifty = None
    ic = nifty["close"] if nifty is not None else None
    per = {}
    prices = {}
    for s in symbols:
        try:
            df = loader(s)
        except Exception as e:  # noqa: BLE001
            log.warning("skip %s: %s", s, e)
            continue
        if len(df) < 300:
            continue
        prices[s] = df
        f = stock_features(df, ic)
        if fund_dir is not None:
            f = f.join(fundamentals_pit(s, df.index, df["close"], fund_dir))
        per[s] = f
    cols = list(TECH_FEATURES) + ["traded_value_cr", "close", "res1", "res2", "sup1", "sup2", "atr",
                                  "daily_sigma", "sma50", "sma200"]
    if fund_dir is not None:
        cols += list(FUND_FEATURES)
    feats = {c: pd.DataFrame({s: f[c] for s, f in per.items() if c in f}) for c in cols}
    feats = {c: v.sort_index() for c, v in feats.items()}
    feats = {c: v[v.index >= pd.Timestamp(start)] for c, v in feats.items()}
    idx = feats["close"].index
    open_ = pd.DataFrame({s: p["open"] for s, p in prices.items()}).reindex(idx)
    close = pd.DataFrame({s: p["close"] for s, p in prices.items()}).reindex(idx)
    u = Universe(prices, feats, open_, close,
                 meta if meta is not None else pd.DataFrame({"symbol": list(prices)}))
    u.market = market_regime(u, loader)
    return u


# ----------------------------------------------------------------------------- sentiment

SECTOR_INDEX = {  # NSE industry (from constituent lists) -> sector index
    "Information Technology": "NIFTYIT", "Automobile and Auto Components": "NIFTYAUTO",
    "Healthcare": "NIFTYPHARMA", "Fast Moving Consumer Goods": "NIFTYFMCG", "Metals & Mining": "NIFTYMETAL",
    "Realty": "NIFTYREALTY", "Oil Gas & Consumable Fuels": "NIFTYENERGY", "Power": "NIFTYENERGY",
    "Financial Services": "BANKNIFTY", "Media Entertainment & Publication": "NIFTYMEDIA",
    "Construction": "NIFTYINFRA", "Capital Goods": "NIFTYINFRA",
}


def market_regime(u: Universe, loader) -> dict[str, pd.Series]:
    """Daily market-sentiment series, each known at that day's close."""
    idx = u.close.index
    out: dict[str, pd.Series] = {}
    try:
        n = loader("NIFTY50")["close"].reindex(idx).ffill()
        out["nifty_above_200"] = (n > n.rolling(200).mean()).astype(float)
        out["nifty_ret_21"] = n / n.shift(21) - 1
    except Exception as e:  # noqa: BLE001
        log.warning("no Nifty for regime: %s", e)
    try:
        v = loader("INDIAVIX")["close"].reindex(idx).ffill()
        out["vix"] = v
        out["vix_pctile"] = v.rolling(252, min_periods=120).rank(pct=True)
    except Exception as e:  # noqa: BLE001
        log.warning("no VIX for regime: %s", e)
    above200 = (u.close > u.feats["sma200"]).where(u.feats["sma200"].notna())
    out["breadth_200"] = above200.mean(axis=1)
    above50 = (u.close > u.feats["sma50"]).where(u.feats["sma50"].notna())
    out["breadth_50"] = above50.mean(axis=1)
    return out


def sector_trend(u: Universe, loader) -> pd.DataFrame:
    """Per stock: +1 when its sector index is above its 50-day average, -1 below, NaN unknown."""
    idx = u.close.index
    cache: dict[str, pd.Series] = {}
    out = pd.DataFrame(index=idx, columns=u.close.columns, dtype=float)
    ind = u.meta.drop_duplicates("symbol").set_index("symbol")["industry"] if "industry" in u.meta else pd.Series(dtype=str)
    for s in u.close.columns:
        code = SECTOR_INDEX.get(ind.get(s, ""), None)
        if not code:
            continue
        if code not in cache:
            try:
                c = loader(code)["close"].reindex(idx).ffill()
                cache[code] = np.sign(c - c.rolling(50).mean())
            except Exception:  # noqa: BLE001
                cache[code] = pd.Series(np.nan, index=idx)
        out[s] = cache[code]
    return out


REGIME_RULES = {
    "always invested": lambda m: pd.Series(True, index=m["breadth_200"].index),
    "Nifty above 200-day avg": lambda m: m["nifty_above_200"] > 0.5,
    "breadth: >50% of stocks above 200-day avg": lambda m: m["breadth_200"] > 0.5,
    "VIX below its 1-year 80th percentile": lambda m: m["vix_pctile"].fillna(0) < 0.8,
}


# ----------------------------------------------------------------------------- statistics

def forward(u: Universe, days: int) -> pd.DataFrame:
    """% return from next open to the close `days` days later, per stock."""
    return (u.close.shift(-days) / u.open_.shift(-1) - 1) * 100


def rank_ic(x: pd.DataFrame, y: pd.DataFrame, min_names: int = 20) -> pd.Series:
    """Daily cross-sectional Spearman correlation between feature and forward return."""
    x, y = x.align(y, join="inner")
    ok = x.notna() & y.notna()
    xr = x.where(ok).rank(axis=1)
    yr = y.where(ok).rank(axis=1)
    xd = xr.sub(xr.mean(axis=1), axis=0)
    yd = yr.sub(yr.mean(axis=1), axis=0)
    num = (xd * yd).sum(axis=1)
    den = np.sqrt((xd ** 2).sum(axis=1) * (yd ** 2).sum(axis=1))
    ic = num / den.replace(0, np.nan)
    return ic.where(ok.sum(axis=1) >= min_names)


def ic_table(u: Universe, features: dict[str, str], days: int, start, end, eligible: pd.DataFrame) -> pd.DataFrame:
    y = forward(u, days).where(eligible)
    rows = []
    for k, label in features.items():
        if k not in u.feats:
            continue
        x = u.feats[k].where(eligible)
        ic = rank_ic(x, y).loc[start:end].dropna()
        s = ic.iloc[::days]  # non-overlapping
        if len(s) < 8:
            rows.append({"feature": k, "label": label, "ic": np.nan, "t": np.nan, "periods": len(s)})
            continue
        t = s.mean() / s.std() * math.sqrt(len(s)) if s.std() > 0 else np.nan
        rows.append({"feature": k, "label": label, "ic": round(float(ic.mean()), 4), "t": round(float(t), 2),
                     "periods": int(len(s)), "hit_pct": round(float((s > 0).mean() * 100), 1)})
    return pd.DataFrame(rows).set_index("feature")


# ----------------------------------------------------------------------------- model

def composite(u: Universe, weights: dict[str, float], eligible: pd.DataFrame) -> pd.DataFrame:
    """Weighted sum of cross-sectional percentile ranks (missing features count as the median)."""
    total = None
    for k, w in weights.items():
        r = u.feats[k].where(eligible).rank(axis=1, pct=True).fillna(0.5).where(eligible)
        total = r * w if total is None else total + r * w
    return total


def fit_weights(ic: pd.DataFrame, min_t: float = 2.0, max_features: int = 8) -> dict[str, float]:
    """IC-weighted: keep features whose training IC is significant, weight = IC (signed)."""
    use = ic[(ic["t"].abs() >= min_t)].copy()
    use = use.reindex(use["ic"].abs().sort_values(ascending=False).index)[:max_features]
    return {k: float(v) for k, v in use["ic"].items()}


# ----------------------------------------------------------------------------- portfolio

def portfolio(u: Universe, score: pd.DataFrame, days: int, top_n: int, start, end,
              invest: pd.Series | None = None, cost_pct: float | None = None) -> dict:
    """Every `days` trading days: hold the top_n scores (equal weight) from the next open until the
    next rebalance. Costs on turnover only. When `invest` is False on a rebalance date: hold cash."""
    bt = load()["backtest"]
    cost = cost_pct if cost_pct is not None else round_trip_pct(bt["notional_inr"], bt["slippage_pct_per_side"])
    dates = score.loc[start:end].index
    rebal = dates[::days]
    o, c = u.open_, u.close
    all_dates = c.index
    held: set[str] = set()
    rets, rows = [], []
    for d in rebal:
        i = all_dates.get_loc(d)
        if i + days >= len(all_dates):
            break
        entry_d, exit_d = all_dates[i + 1], all_dates[i + days]
        on = True if invest is None else bool(invest.get(d, True))
        picks = set(score.loc[d].dropna().nlargest(top_n).index) if on else set()
        new, gone = picks - held, held - picks
        turnover = (len(new) + len(gone)) / (2 * top_n) if top_n else 0
        if picks:
            # held names continue from the previous close; new names enter at the next open
            r = []
            for s in picks:
                px0 = c.at[d, s] if s in held else o.at[entry_d, s]
                r.append(c.at[exit_d, s] / px0 - 1)
            gross = float(np.nanmean(r)) * 100
        else:
            gross = 0.0
        net = gross - turnover * cost
        rets.append(net)
        rows.append({"date": d, "exit": exit_d, "n": len(picks), "gross_pct": gross, "net_pct": net,
                     "turnover": turnover, "picks": ",".join(sorted(picks))})
        held = picks
    log_df = pd.DataFrame(rows)
    if log_df.empty:
        return {"periods": 0}
    eq = (1 + log_df["net_pct"] / 100).cumprod()
    years = (log_df["exit"].iloc[-1] - log_df["date"].iloc[0]).days / 365.25
    dd = (eq / eq.cummax() - 1).min() * 100
    per_year = 252 / days
    sr = log_df["net_pct"].mean() / log_df["net_pct"].std() * math.sqrt(per_year) if log_df["net_pct"].std() > 0 else np.nan
    return {"periods": len(log_df), "total_return_pct": round(float((eq.iloc[-1] - 1) * 100), 1),
            "cagr_pct": round(float((eq.iloc[-1] ** (1 / years) - 1) * 100), 1) if years > 0 else np.nan,
            "max_drawdown_pct": round(float(dd), 1), "sharpe": round(float(sr), 2),
            "avg_turnover": round(float(log_df["turnover"].mean()), 2),
            "win_periods_pct": round(float((log_df["net_pct"] > 0).mean() * 100), 1),
            "start": str(log_df["date"].iloc[0].date()), "end": str(log_df["exit"].iloc[-1].date()),
            "log": log_df}


def benchmark(series: pd.Series, start, end) -> dict:
    s = series.loc[start:end].dropna()
    if len(s) < 2:
        return {}
    years = (s.index[-1] - s.index[0]).days / 365.25
    tot = s.iloc[-1] / s.iloc[0]
    dd = (s / s.cummax() - 1).min() * 100
    return {"total_return_pct": round(float((tot - 1) * 100), 1),
            "cagr_pct": round(float((tot ** (1 / years) - 1) * 100), 1), "max_drawdown_pct": round(float(dd), 1)}


def equal_weight_index(u: Universe, eligible: pd.DataFrame) -> pd.Series:
    r = (u.close / u.close.shift(1) - 1).where(eligible.shift(1, fill_value=False))
    return (1 + r.mean(axis=1).fillna(0)).cumprod()
