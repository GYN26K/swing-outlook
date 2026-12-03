"""Fundamental snapshot and score from free data (Yahoo Finance via yfinance).

Limits, stated plainly:
- Yahoo's Indian fundamentals are sometimes missing or stale; every missing field is reported.
- Only the CURRENT snapshot is available for free, so fundamentals cannot be backtested
  point-in-time. The backtest therefore tests technicals only.
- Thresholds are absolute, not sector-relative (a PE of 40 means different things for FMCG and
  for a cyclical). Banks and NBFCs skip the debt test, which does not apply to lenders.
"""
from __future__ import annotations

from dataclasses import dataclass, field

FIELDS = {
    "trailingPE": "PE (trailing)",
    "forwardPE": "PE (forward)",
    "priceToBook": "Price / book",
    "returnOnEquity": "ROE",
    "debtToEquity": "Debt / equity",
    "revenueGrowth": "Revenue growth (YoY, latest quarter)",
    "earningsGrowth": "Earnings growth (YoY, latest quarter)",
    "profitMargins": "Net margin",
    "marketCap": "Market cap",
    "sector": "Sector",
    "industry": "Industry",
}
FINANCIAL_SECTORS = {"Financial Services"}


@dataclass
class FundamentalView:
    score: float | None                      # -100..100, None when nothing usable
    coverage: int                            # how many of the 5 tests had data
    reasons: list[str] = field(default_factory=list)
    flags: list[str] = field(default_factory=list)   # major risks
    snapshot: dict = field(default_factory=dict)


def fetch_snapshot(symbol: str) -> dict:
    import yfinance as yf

    from swingoutlook.data import to_yahoo

    info = yf.Ticker(to_yahoo(symbol)).info or {}
    return {k: info.get(k) for k in FIELDS}


def _num(x):
    try:
        x = float(x)
    except (TypeError, ValueError):
        return None
    return None if x != x else x  # NaN -> None


def _band(x: float, bands: list[tuple[float, float]], last: float) -> float:
    """First (upper_limit, score) whose limit is above x, else `last`."""
    for limit, s in bands:
        if x < limit:
            return s
    return last


def score(snap: dict) -> FundamentalView:
    reasons, flags, parts = [], [], []
    financial = snap.get("sector") in FINANCIAL_SECTORS

    pe = _num(snap.get("trailingPE"))
    fpe = _num(snap.get("forwardPE"))
    pb = _num(snap.get("priceToBook"))
    if pe is not None and pe > 0:
        s = _band(pe, [(15, 1.0), (25, 0.5), (40, 0.0), (60, -0.5)], -1.0)
        parts.append(("valuation", s))
        reasons.append(f"Valuation: PE {pe:.1f}" + (f" (forward {fpe:.1f})" if fpe and fpe > 0 else "")
                       + (f", P/B {pb:.1f}" if pb else "") + f" -> {_word(s)}.")
    elif pe is not None or (fpe is not None and fpe < 0):
        parts.append(("valuation", -1.0))
        reasons.append("Valuation: loss-making on trailing earnings (negative PE) -> weak.")
        flags.append("loss-making")
    else:
        reasons.append("Valuation: PE not available.")

    rg, eg = _num(snap.get("revenueGrowth")), _num(snap.get("earningsGrowth"))
    g = [x for x in (rg, eg) if x is not None]
    if g:
        s = sum(_band(x, [(-0.05, -1.0), (0.0, -0.5), (0.08, 0.0), (0.15, 0.5)], 1.0) for x in g) / len(g)
        parts.append(("growth", s))
        reasons.append("Growth: " + ", ".join(
            f"{n} {x * 100:+.0f}%" for n, x in (("revenue", rg), ("earnings", eg)) if x is not None)
            + f" year on year -> {_word(s)}.")
    else:
        reasons.append("Growth: not available.")

    roe = _num(snap.get("returnOnEquity"))
    if roe is not None:
        s = _band(roe, [(0.0, -1.0), (0.08, -0.5), (0.12, 0.0), (0.18, 0.5)], 1.0)
        parts.append(("profitability", s))
        pm = _num(snap.get("profitMargins"))
        reasons.append(f"Profitability: ROE {roe * 100:.0f}%" + (f", net margin {pm * 100:.0f}%" if pm is not None else "")
                       + f" -> {_word(s)}.")
    else:
        reasons.append("Profitability: ROE not available.")

    de = _num(snap.get("debtToEquity"))
    if financial:
        reasons.append("Debt: not scored (lender; debt is its raw material).")
    elif de is not None:
        ratio = de / 100  # Yahoo reports D/E in percent
        s = _band(ratio, [(0.3, 1.0), (0.8, 0.5), (1.5, -0.3), (2.5, -0.7)], -1.0)
        parts.append(("debt", s))
        reasons.append(f"Debt: debt/equity {ratio:.2f} -> {_word(s)}.")
        if ratio >= 2.5:
            flags.append(f"high debt (D/E {ratio:.1f})")
    else:
        reasons.append("Debt: not available.")

    if not parts:
        return FundamentalView(None, 0, reasons + ["No usable fundamental data: verdict uses technicals only."], flags, snap)
    value = 100 * sum(s for _, s in parts) / len(parts)
    return FundamentalView(round(value, 1), len(parts), reasons, flags, snap)


def _word(s: float) -> str:
    return "strong" if s >= 0.75 else "good" if s >= 0.25 else "neutral" if s > -0.25 else "weak" if s > -0.75 else "poor"
