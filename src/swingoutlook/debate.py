"""Indicator debate for one stock: every indicator votes Buy / Sell / Hold, a bull side and a bear
side make their case, and a judge weighs each vote by that indicator's measured track record.

Judge rule (fixed, see reliability.py): an indicator gets a say only if its Buy-minus-Sell spread
was significant on 2012 to Nov 2024 (|t| >= 2) AND pointed the same way in the last 2 years.
Its weight is that training spread, so an indicator that historically worked backwards
(Buy votes did worse) counts against its own vote. Everything else is shown but has no weight.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

import pandas as pd

from swingoutlook import reliability, signals, technicals
from swingoutlook.costs import round_trip_pct

VOTE = {1.0: "Buy", -1.0: "Sell", 0.0: "Hold"}
HZ_LABEL = {"week": "1 week", "month": "1 month"}


@dataclass
class Vote:
    key: str
    name: str
    group: str
    vote: str
    reading: str
    rule: str
    record: dict = field(default_factory=dict)    # horizon -> {spread_train, t_train, spread_test, t_test, proven, weight}


@dataclass
class Judgement:
    horizon: str
    verdict: str
    expected_excess_pct: float
    used: list[str]
    note: str


@dataclass
class Debate:
    symbol: str
    as_of: str
    close: float
    votes: list[Vote]
    popular: str
    counts: dict
    judge: dict


def record_for(rel: dict | None, key: str, horizon: str) -> dict:
    if not rel or key not in rel["indicators"]:
        return {"proven": False, "weight": 0.0}
    r = rel["indicators"][key][horizon]
    tr, te = r["train"], r["test"]
    st, tt, ss = tr.get("spread_pct"), tr.get("t"), te.get("spread_pct")
    proven = bool(st is not None and tt is not None and abs(tt) >= 2 and ss is not None and ss * st > 0)
    return {"spread_train": st, "t_train": tt, "spread_test": ss, "t_test": te.get("t"), "proven": proven,
            "weight": float(st) if proven else 0.0}


def run(symbol: str, df: pd.DataFrame, rel: dict | None = None) -> Debate:
    rel = rel if rel is not None else reliability.load()
    sr = technicals.support_resistance(df, technicals.atr(df, 14))
    vt, val = signals.compute(df, sr["sup1"], sr["res1"])
    last = vt.dropna(subset=["sma200"]).index[-1] if vt["sma200"].notna().any() else vt.index[-1]
    row_v, row = vt.loc[last], val.loc[last]
    votes = []
    for s in signals.SPECS:
        v = row_v[s.key]
        votes.append(Vote(s.key, s.name, s.group, VOTE.get(v, "n/a"), signals.reason(s.key, row, v), s.rule,
                          {h: record_for(rel, s.key, h) for h in reliability.HORIZONS}))
    counts = {k: sum(1 for x in votes if x.vote == k) for k in ("Buy", "Sell", "Hold")}
    popular = "Buy" if counts["Buy"] > counts["Sell"] + 2 else "Sell" if counts["Sell"] > counts["Buy"] + 2 else "Hold"
    half_cost = round_trip_pct(100_000, 0.05) / 2
    judge = {}
    for h in reliability.HORIZONS:
        used, score = [], 0.0
        for x in votes:
            w = x.record[h]["weight"]
            if w and x.vote in ("Buy", "Sell"):
                sgn = 1 if x.vote == "Buy" else -1
                score += sgn * w / 2  # spread is Buy-minus-Sell, so one side is worth half
                used.append(f"{x.name} says {x.vote}" + (" (historically worked backwards, so it counts the other way)" if w < 0 else ""))
        verdict = "Buy" if score >= half_cost else "Sell" if score <= -half_cost else "Hold"
        if not used:
            note = "None of the indicators with a proven record is giving a signal today."
        else:
            note = f"Expected edge vs the average NSE stock: {score:+.2f}% over {HZ_LABEL[h]}, before costs"
            note += " (weak: smaller than a round trip's costs)." if abs(score) < 2 * half_cost else "."
        judge[h] = Judgement(h, verdict, round(score, 3), used, note)
    return Debate(symbol.upper(), str(pd.Timestamp(last).date()), round(float(row["close"]), 2), votes, popular, counts, judge)


def render(d: Debate) -> str:
    L = [f"INDICATOR DEBATE: {d.symbol}  close {d.close:.2f}  (as of {d.as_of})", ""]

    def rec(x: Vote) -> str:
        r = x.record["month"]
        if r.get("spread_train") is None:
            return ""
        hz = [HZ_LABEL[h] for h in ("week", "month") if x.record[h]["proven"]]
        tag = ("proven for " + " and ".join(hz)) if hz else "no proven edge"
        back = " (works backwards)" if any(x.record[h]["weight"] < 0 for h in ("week", "month")) else ""
        return f"  [{tag}{back}]"

    for side, label in (("Buy", "BULL side"), ("Sell", "BEAR side")):
        xs = [x for x in d.votes if x.vote == side]
        L.append(f"{label}: {len(xs)} indicators say {side}")
        L += [f"  + {x.name}: {x.reading}{rec(x)}" if side == "Buy" else f"  - {x.name}: {x.reading}{rec(x)}" for x in xs]
        L.append("")
    hold = [x for x in d.votes if x.vote == "Hold"]
    L.append(f"NEUTRAL: {len(hold)} say Hold: " + ", ".join(f"{x.name} ({x.reading})" for x in hold))
    L += ["", f"Popular vote: {d.counts['Buy']} Buy / {d.counts['Sell']} Sell / {d.counts['Hold']} Hold -> {d.popular.upper()}",
          "  (a raw head count; most of these indicators have no proven edge on NSE stocks)", ""]
    for h, j in d.judge.items():
        L.append(f"JUDGE, {HZ_LABEL[h]}: {j.verdict.upper()}. {j.note}")
        L += [f"    weighed: {u}" for u in j.used]
    L += ["", "The judge only listens to indicators whose Buy/Sell calls beat the average stock in 2012-2024 "
          "(t >= 2) and still pointed the same way in the last 2 years. Research only, not advice."]
    return "\n".join(L)


def to_dict(d: Debate) -> dict:
    return asdict(d)
