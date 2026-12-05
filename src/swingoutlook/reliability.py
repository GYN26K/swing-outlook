"""Track record of every indicator vote across the stock universe.

For each indicator and horizon: when it said Buy, did the stock beat the average stock of the
universe over the next 5 / 21 trading days (entry next open)? When it said Sell, did it lag?
Measured separately on the training years (2012 to Nov 2024) and the last 2 years. The judge in
debate.py only gives weight to indicators whose training-years edge passed t >= 2.
"""
from __future__ import annotations

import json
import math
from pathlib import Path

import numpy as np
import pandas as pd

from swingoutlook import signals, technicals
from swingoutlook.config import PROJECT_ROOT

PATH = PROJECT_ROOT / "reports" / "indicator_reliability.json"
PERIODS = {"train": ("2012-01-01", "2024-11-30"), "test": ("2024-12-01", "2026-12-31")}
HORIZONS = {"week": 5, "month": 21}


def _stats(votes: pd.DataFrame, excess: pd.DataFrame, days: int) -> dict:
    v, e = votes.align(excess, join="inner")
    ok = v.notna() & e.notna()
    buy, sell = e.where(ok & (v > 0)), e.where(ok & (v < 0))
    b_mean, s_mean = buy.mean(axis=1), sell.mean(axis=1)
    spread = (b_mean - s_mean).dropna().iloc[::days]
    t = spread.mean() / spread.std() * math.sqrt(len(spread)) if len(spread) > 2 and spread.std() > 0 else float("nan")
    bvals, svals = buy.stack().dropna(), sell.stack().dropna()
    return {
        "buy_n": int(bvals.size), "buy_excess_pct": round(float(bvals.mean()), 3) if bvals.size else None,
        "buy_hit_pct": round(float((bvals > 0).mean() * 100), 1) if bvals.size else None,
        "sell_n": int(svals.size), "sell_excess_pct": round(float(svals.mean()), 3) if svals.size else None,
        "sell_hit_pct": round(float((svals < 0).mean() * 100), 1) if svals.size else None,
        "spread_pct": round(float(spread.mean()), 3) if len(spread) else None,
        "t": round(float(t), 2) if t == t else None, "periods": int(len(spread)),
    }


def build(symbols: list[str], loader, out: Path | None = None) -> dict:
    votes: dict[str, dict[str, pd.Series]] = {s.key: {} for s in signals.SPECS}
    fwd: dict[int, dict[str, pd.Series]] = {d: {} for d in HORIZONS.values()}
    for sym in symbols:
        try:
            df = loader(sym)
        except Exception:  # noqa: BLE001
            continue
        if len(df) < 300:
            continue
        sr = technicals.support_resistance(df, technicals.atr(df, 14))
        vt, _ = signals.compute(df, sr["sup1"], sr["res1"])
        for k in vt.columns:
            votes[k][sym] = vt[k]
        for d in HORIZONS.values():
            fwd[d][sym] = (df["close"].shift(-d) / df["open"].shift(-1) - 1) * 100
    result = {"periods": PERIODS, "stocks": len(fwd[5]), "indicators": {}}
    excess = {}
    for d, m in fwd.items():
        f = pd.DataFrame(m).sort_index()
        excess[d] = f.sub(f.mean(axis=1), axis=0)  # vs the average stock that day
    for spec in signals.SPECS:
        V = pd.DataFrame(votes[spec.key]).sort_index()
        res = {}
        for h, d in HORIZONS.items():
            res[h] = {p: _stats(V.loc[a:b], excess[d].loc[a:b], d) for p, (a, b) in PERIODS.items()}
        result["indicators"][spec.key] = {"name": spec.name, "group": spec.group, "rule": spec.rule, **res}
    out = out or PATH
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(result, indent=2))
    return result


def load() -> dict | None:
    return json.loads(PATH.read_text()) if PATH.exists() else None


def render(rel: dict) -> str:
    L = [f"# Indicator track record ({rel['stocks']} NSE stocks)", "",
         "Spread = average excess return after a Buy vote minus after a Sell vote, vs the average stock, "
         "before costs. t >= 2 means unlikely to be luck. Train: 2012 to Nov 2024; Test: Dec 2024 onwards.", ""]
    for h in HORIZONS:
        L += [f"## Next {h}", "", "| Indicator | Buy right % (train / test) | Sell right % (train / test) | Spread train (t) | Spread test (t) |",
              "| --- | --- | --- | --- | --- |"]
        for k, r in rel["indicators"].items():
            tr, te = r[h]["train"], r[h]["test"]
            L.append(f"| {r['name']} | {tr['buy_hit_pct']} / {te['buy_hit_pct']} | {tr['sell_hit_pct']} / {te['sell_hit_pct']} | "
                     f"{tr['spread_pct']:+.2f}% ({tr['t']}) | {te['spread_pct']:+.2f}% ({te['t']}) |"
                     if tr["spread_pct"] is not None and te["spread_pct"] is not None else f"| {r['name']} | n/a | | | |")
        L.append("")
    return "\n".join(L)
