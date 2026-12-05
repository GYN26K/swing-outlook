"""Rank every stock in each group on the latest day with the model fitted by `study`
(reports/model.json), apply the chosen sentiment filter, and give targets/stops for the picks."""
from __future__ import annotations

import json

import pandas as pd

from swingoutlook import research as R
from swingoutlook import study
from swingoutlook.config import PROJECT_ROOT
from swingoutlook.outlook import long_levels


def run(u: R.Universe, loader, top: int = 10) -> dict:
    model = json.loads((PROJECT_ROOT / "reports" / "model.json").read_text())
    # Use the latest day that most stocks have (a partial download can leave a lone newer day).
    counts = u.close.notna().sum(axis=1)
    last = counts[counts >= 0.8 * counts.max()].index[-1]
    out = {"as_of": str(last.date()), "groups": {}, "market": {k: (None if v.dropna().empty else float(v.dropna().iloc[-1]))
                                                              for k, v in u.market.items()}}
    for g, (lists, min_val) in study.GROUPS.items():
        if g not in model["weights"]:
            continue
        syms = sorted(set(u.meta.loc[u.meta["index"].isin(lists), "symbol"]))
        elig = study.eligible_mask(u, syms, min_val)
        gout = {}
        for h, days in study.HORIZONS.items():
            w = model["weights"][g].get(h) or {}
            rule = model["regime"][g].get(h)
            if not w:
                gout[h] = {"note": "no indicator was significant in training; no picks"}
                continue
            score = R.composite(u, w, elig.loc[[last]] if False else elig).loc[last].dropna()
            on = True
            if rule and rule in R.REGIME_RULES:
                on = bool(R.REGIME_RULES[rule](u.market).iloc[-1])
            picks = []
            for s in score.nlargest(top).index:
                row = pd.Series({k: u.feats[k].at[last, s] for k in
                                 ("close", "atr", "daily_sigma", "res1", "res2", "sup1", "sup2")})
                t1, t2, stop = long_levels(row, days)
                picks.append({"symbol": s, "score": round(float(score[s]), 3), "close": round(float(row["close"]), 2),
                              "target1": round(t1, 2), "target2": round(t2, 2), "stop": round(stop, 2)})
            avoid = list(score.nsmallest(top).index)
            gout[h] = {"filter": rule, "market_ok": on, "picks": picks, "avoid": avoid}
        out["groups"][g] = gout
    return out


def render(r: dict) -> str:
    L = [f"Scan as of {r['as_of']} (research only, not advice)",
         "Market: " + ", ".join(f"{k} {v:.2f}" for k, v in r["market"].items() if v is not None), ""]
    for g, gr in r["groups"].items():
        for h, x in gr.items():
            L.append(f"== {g}, {h}")
            if "note" in x:
                L += [f"   {x['note']}", ""]
                continue
            if not x["market_ok"]:
                L.append(f"   Sentiment filter '{x['filter']}' says stay in cash: list shown for reference only.")
            for p in x["picks"]:
                L.append(f"   {p['symbol']:<12} close {p['close']:>10.2f}  target {p['target1']:>10.2f} / {p['target2']:>10.2f}"
                         f"  stop {p['stop']:>10.2f}")
            L += [f"   weakest (avoid): {', '.join(x['avoid'])}", ""]
    return "\n".join(L)
