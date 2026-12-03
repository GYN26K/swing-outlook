import pandas as pd

from swingoutlook import outlook, technicals
from swingoutlook.fundamentals import FundamentalView


def fv(s, flags=()):
    return FundamentalView(s, 4 if s is not None else 0, [], list(flags))


def test_verdicts():
    assert outlook.decide(60, fv(40), [], "month")[0] == "Buy"
    assert outlook.decide(-60, fv(0), [], "week")[0] == "Sell"
    assert outlook.decide(10, fv(0), [], "week")[0] == "Mixed"
    assert outlook.decide(60, fv(40), ["very volatile"], "week")[0] == "Risky"
    assert outlook.decide(60, fv(20, ["loss-making"]), [], "week")[0] == "Risky"
    v, _, risks = outlook.decide(70, fv(-80), [], "week")       # week leans on technicals
    assert v == "Risky" and any("weak" in r for r in risks)
    assert outlook.decide(40, fv(None), [], "month")[0] == "Buy"  # no fundamentals -> technicals only


def test_levels_bracket_the_price(daily):
    f = technicals.compute(daily).dropna(subset=["atr", "daily_sigma"])
    for _, row in f.iloc[::25].iterrows():
        for days in (5, 21):
            t1, t2, stop = outlook.long_levels(row, days)
            assert stop < row["close"] < t1 <= t2
            d1, d2, inval = outlook.short_levels(row, days)
            assert d2 <= d1 < row["close"] < inval


def test_build_and_render(daily, index_daily):
    f = technicals.compute(daily, index_daily["close"])
    o = outlook.build("TEST", f, fv(30))
    text = outlook.render(o)
    assert "1 WEEK" in text and "1 MONTH" in text
    assert o.week.verdict in {"Buy", "Sell", "Risky", "Mixed"}
    assert '"symbol": "TEST"' in o.to_json()


def test_old_symbols_map_to_current():
    from swingoutlook.data import canonical, to_yahoo

    assert canonical("tatamotors") == "TMPV"
    assert to_yahoo("LTIM") == "LTM.NS"
    assert to_yahoo("MCDOWELL-N.NS") == "UNITDSPR.NS"
    assert to_yahoo("NIFTY50") == "^NSEI"
