import numpy as np
import pandas as pd

from swingoutlook import debate, signals


def test_votes_are_causal_and_valid(daily):
    full, _ = signals.compute(daily)
    part, _ = signals.compute(daily.iloc[:500])
    pd.testing.assert_frame_equal(full.iloc[:500], part, check_exact=False, rtol=1e-9)
    vals = set(np.unique(full.dropna().to_numpy()))
    assert vals <= {-1.0, 0.0, 1.0}
    assert len(full.columns) == len(signals.SPECS) >= 20


def test_judge_uses_only_proven_and_flips_backwards_indicators(daily):
    def rec(train, t, test):
        r = {"spread_pct": train, "t": t}
        return {"train": r, "test": {"spread_pct": test, "t": 1.0}}
    keys = [s.key for s in signals.SPECS]
    rel = {"indicators": {k: {"week": rec(0.0, 0.0, 0.0), "month": rec(0.0, 0.0, 0.0)} for k in keys}}
    rel["indicators"]["sma200"]["month"] = rec(2.0, 3.0, 1.0)          # proven, normal
    rel["indicators"]["psar"]["month"] = rec(-2.0, -3.0, -1.0)          # proven, works backwards
    rel["indicators"]["rsi"]["month"] = rec(5.0, 3.0, -1.0)             # failed last 2 years -> ignored
    d = debate.run("TEST", daily, rel)
    j = d.judge["month"]
    v = {x.key: x.vote for x in d.votes}
    exp = (1 if v["sma200"] == "Buy" else -1 if v["sma200"] == "Sell" else 0) * 1.0 \
        + (1 if v["psar"] == "Buy" else -1 if v["psar"] == "Sell" else 0) * -1.0
    assert abs(j.expected_excess_pct - exp) < 1e-9
    assert not any("RSI" in u for u in j.used)
    assert d.judge["week"].used == []
    assert "JUDGE" in debate.render(d)
