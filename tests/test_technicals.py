import numpy as np
import pandas as pd

from swingoutlook import technicals


def test_scores_are_causal(daily, index_daily):
    """Appending future days must not change any past score or level."""
    cut = 600
    full = technicals.compute(daily, index_daily["close"])
    part = technicals.compute(daily.iloc[:cut], index_daily["close"])
    cols = ["s_trend", "s_momentum_short", "s_momentum_long", "s_structure", "s_volume",
            "s_relative_strength", "res1", "sup1", "atr"]
    pd.testing.assert_frame_equal(full[cols].iloc[:cut], part[cols], check_exact=False, rtol=1e-9)
    for h in ("week", "month"):
        a = technicals.technical_score(full, h).iloc[:cut]
        b = technicals.technical_score(part, h)
        pd.testing.assert_series_equal(a, b, check_exact=False, rtol=1e-9)


def test_scores_bounded(daily, index_daily):
    f = technicals.compute(daily, index_daily["close"])
    for h in ("week", "month"):
        s = technicals.technical_score(f, h).dropna()
        assert len(s) > 300
        assert s.between(-100, 100).all()


def test_uptrend_scores_positive_downtrend_negative():
    n = 400
    idx = pd.bdate_range("2020-01-01", periods=n)
    wiggle = np.sin(np.arange(n) / 3) * 0.01
    up = 100 * np.exp(np.arange(n) * 0.003 + wiggle)
    for closes, sign in ((up, 1), (up[::-1].copy(), -1)):
        df = pd.DataFrame({"open": closes * 0.999, "high": closes * 1.01, "low": closes * 0.99,
                           "close": closes, "volume": 1_000_000}, index=idx)
        f = technicals.compute(df)
        assert sign * technicals.technical_score(f, "month").iloc[-1] > 25


def test_support_below_resistance_above(daily):
    f = technicals.compute(daily)
    ok = f.dropna(subset=["res1", "sup1"])
    assert (ok["res1"] > ok["close"]).all()
    assert (ok["sup1"] < ok["close"]).all()
    assert (ok["res2"].dropna() > ok.loc[ok["res2"].notna(), "res1"]).all()
