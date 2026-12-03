"""Turn technical and fundamental scores into a 1-week and 1-month outlook for one stock."""
from __future__ import annotations

import json
import math
from dataclasses import asdict, dataclass, field

import numpy as np
import pandas as pd

from swingoutlook import technicals
from swingoutlook.config import PROJECT_ROOT, load
from swingoutlook.fundamentals import FundamentalView

HORIZON_LABEL = {"week": "1 week", "month": "1 month"}


@dataclass
class Plan:
    direction: str               # "long", "exit/avoid" or "none"
    entry_ref: float
    target1: float | None
    target2: float | None
    stop: float | None           # long: exit below; exit/avoid: view is wrong above
    reward_risk: float | None
    likely_low: float
    likely_high: float


@dataclass
class HorizonOutlook:
    horizon: str
    verdict: str                 # Buy / Sell / Risky / Mixed
    confidence: str
    blended_score: float
    technical_score: float
    fundamental_score: float | None
    plan: Plan
    summary: str
    risks: list[str] = field(default_factory=list)
    history: str | None = None


@dataclass
class Outlook:
    symbol: str
    as_of: str
    price: float
    week: HorizonOutlook
    month: HorizonOutlook
    technical_reasons: list[str]
    fundamental_reasons: list[str]
    notes: list[str]

    def to_json(self) -> str:
        return json.dumps(asdict(self), indent=2, default=lambda x: None if x != x else x)


def expected_move(row: pd.Series, days: int) -> float:
    """One standard deviation of price over `days` trading days, from 60-day realised volatility."""
    return float(row["close"] * row["daily_sigma"] * math.sqrt(days))


def long_levels(row: pd.Series, days: int) -> tuple[float, float, float]:
    """(target1, target2, stop) for a long held `days` trading days. Shared with the backtest."""
    c, a, mv = row["close"], row["atr"], expected_move(row, days)
    t1 = c + mv
    if pd.notna(row["res1"]) and c + 0.5 * mv <= row["res1"] < t1:
        t1 = row["res1"]                       # likely to stall at resistance first
    t2 = c + 2 * mv
    if pd.notna(row["res2"]) and t1 < row["res2"] < t2:
        t2 = row["res2"]
    stop = (row["sup1"] - 0.5 * a) if pd.notna(row["sup1"]) else c - mv
    stop = min(max(stop, c - 1.5 * mv), c - 0.6 * mv)
    return float(t1), float(t2), float(stop)


def short_levels(row: pd.Series, days: int) -> tuple[float, float, float]:
    """(downside target1, target2, invalidation) for a bearish view."""
    c, a, mv = row["close"], row["atr"], expected_move(row, days)
    t1 = c - mv
    if pd.notna(row["sup1"]) and t1 < row["sup1"] <= c - 0.5 * mv:
        t1 = row["sup1"]
    t2 = c - 2 * mv
    if pd.notna(row["sup2"]) and t2 < row["sup2"] < t1:
        t2 = row["sup2"]
    inval = (row["res1"] + 0.5 * a) if pd.notna(row["res1"]) else c + mv
    inval = max(min(inval, c + 1.5 * mv), c + 0.6 * mv)
    return float(t1), float(t2), float(inval)


def decide(tech: float, fund: FundamentalView, tech_flags: list[str], horizon: str,
           cfg: dict | None = None) -> tuple[str, float, list[str]]:
    cfg = cfg or load()
    v, b = cfg["verdict"], cfg["blend"][horizon]
    blended = tech if fund.score is None else b["technical"] * tech + b["fundamental"] * fund.score
    risks = list(tech_flags) + list(fund.flags)
    if blended <= v["sell_score"]:
        verdict = "Sell"
    elif blended >= v["buy_score"]:
        verdict = "Buy"
        if risks:
            verdict = "Risky"
        elif fund.score is not None and fund.score <= -50:
            verdict = "Risky"
            risks.append("chart is strong but the business numbers are weak (speculative move)")
    else:
        verdict = "Risky" if tech_flags else "Mixed"
        if fund.score is not None and (tech >= 25 and fund.score <= -25 or tech <= -25 and fund.score >= 25):
            risks.append("technicals and fundamentals point in opposite directions")
    return verdict, round(float(blended), 1), risks


def _confidence(blended: float, tech: float, fund: float | None) -> str:
    agree = fund is None or np.sign(tech) == np.sign(fund) or abs(fund) < 15
    if abs(blended) >= 50 and agree:
        return "high"
    if abs(blended) >= 30 and agree:
        return "medium"
    return "low"


def _history_note(horizon: str, verdict: str) -> str | None:
    """One line from the last backtest run, so every outlook carries its own track record."""
    path = PROJECT_ROOT / "reports" / "backtest_summary.json"
    if not path.exists():
        return None
    try:
        s = json.loads(path.read_text())[horizon]
    except (KeyError, ValueError):
        return None
    if verdict == "Sell":
        return (f"Backtest of the technical Sell signal ({s['period']}, {s['symbols']} stocks): stocks went on to "
                f"return {s['sell_fwd_mean_pct']:+.2f}% over {HORIZON_LABEL[horizon]}, "
                f"{s['sell_excess_vs_universe_pct']:+.2f}% vs all stocks (t={s['sell_excess_t_stat']:.1f}).")
    return (f"Backtest of the technical Buy signal ({s['period']}, {s['symbols']} stocks): Buy signals returned "
            f"{s['buy_fixed_net_mean_pct']:+.2f}% net per {HORIZON_LABEL[horizon]} trade vs "
            f"{s['baseline_net_mean_pct']:+.2f}% for buying any day; excess {s['excess_vs_universe_pct']:+.2f}% "
            f"(t={s['excess_t_stat']:.1f}).")


def build(symbol: str, f: pd.DataFrame, fund: FundamentalView, cfg: dict | None = None) -> Outlook:
    cfg = cfg or load()
    row = f.dropna(subset=["sma50", "atr", "daily_sigma"]).iloc[-1]
    flags = technicals.risk_flags(row, cfg)
    out = {}
    for h in ("week", "month"):
        days = cfg["horizons"][h]["days"]
        tech = float(technicals.technical_score(f.loc[[row.name]], h, cfg["technical_weights"][h]).iloc[0])
        verdict, blended, risks = decide(tech, fund, flags, h, cfg)
        mv = expected_move(row, days)
        c = float(row["close"])
        if verdict == "Sell":
            t1, t2, st = short_levels(row, days)
            plan = Plan("exit/avoid", c, t1, t2, st, round((c - t1) / (st - c), 2), c - mv, c + mv)
            summary = (f"Bearish for {HORIZON_LABEL[h]}: exit or avoid. Downside toward {t1:.2f} (then {t2:.2f}); "
                       f"the bearish view is wrong on a close above {st:.2f}.")
        elif verdict == "Buy" or (verdict == "Risky" and blended >= cfg["verdict"]["buy_score"]):
            t1, t2, st = long_levels(row, days)
            plan = Plan("long", c, t1, t2, st, round((t1 - c) / (c - st), 2), c - mv, c + mv)
            summary = (f"Bullish for {HORIZON_LABEL[h]}: target {t1:.2f} (stretch {t2:.2f}), stop {st:.2f}"
                       + (" but with the risks below; size small or wait." if verdict == "Risky" else "."))
        else:
            up = row["res1"] if pd.notna(row["res1"]) else c + mv
            dn = row["sup1"] if pd.notna(row["sup1"]) else c - mv
            plan = Plan("none", c, None, None, None, None, c - mv, c + mv)
            summary = (f"No clear edge for {HORIZON_LABEL[h]}. Turns bullish on a close above {up:.2f}; "
                       f"weakens on a close below {dn:.2f}.")
        out[h] = HorizonOutlook(h, verdict, _confidence(blended, tech, fund.score), blended, round(tech, 1),
                                fund.score, _round_plan(plan), summary, risks, _history_note(h, verdict))
    notes = [
        "Research tool, not investment advice. Prices are delayed daily closes from Yahoo Finance.",
        "'Sell' means exit or avoid: overnight short selling of cash equities is not possible in India.",
        "Fundamentals are a current snapshot and are not part of the backtest.",
    ]
    if fund.coverage < 3:
        notes.append(f"Only {fund.coverage} of 4 fundamental tests had data; the verdict leans on technicals.")
    return Outlook(symbol.upper(), str(pd.Timestamp(row.name).date()), round(float(row["close"]), 2),
                   out["week"], out["month"], technicals.explain(row), fund.reasons, notes)


def _round_plan(p: Plan) -> Plan:
    r = lambda x: None if x is None else round(float(x), 2)  # noqa: E731
    return Plan(p.direction, r(p.entry_ref), r(p.target1), r(p.target2), r(p.stop), p.reward_risk,
                r(p.likely_low), r(p.likely_high))


def render(o: Outlook) -> str:
    lines = [f"{o.symbol}  close {o.price:.2f}  (as of {o.as_of})", ""]
    for h in (o.week, o.month):
        p = h.plan
        fs = "n/a" if h.fundamental_score is None else f"{h.fundamental_score:+.0f}"
        lines.append(f"== {HORIZON_LABEL[h.horizon].upper()}: {h.verdict.upper()}  (confidence {h.confidence}; "
                     f"score {h.blended_score:+.0f} = technical {h.technical_score:+.0f}, fundamental {fs})")
        lines.append(f"   {h.summary}")
        if p.target1 is not None:
            rr = f", reward:risk {p.reward_risk:.1f}" if p.reward_risk is not None else ""
            lines.append(f"   targets {p.target1:.2f} / {p.target2:.2f}   stop {p.stop:.2f}{rr}")
        lines.append(f"   likely range (1 sigma): {p.likely_low:.2f} to {p.likely_high:.2f}")
        for r in h.risks:
            lines.append(f"   ! {r}")
        if h.history:
            lines.append(f"   {h.history}")
        lines.append("")
    lines.append("Technicals:")
    lines += [f" - {r}" for r in o.technical_reasons]
    lines.append("Fundamentals:")
    lines += [f" - {r}" for r in o.fundamental_reasons]
    lines.append("")
    lines += [f"Note: {n}" for n in o.notes]
    return "\n".join(lines)
