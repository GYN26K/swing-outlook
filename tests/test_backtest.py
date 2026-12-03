import numpy as np
import pandas as pd

from swingoutlook import backtest, technicals
from tests.conftest import synth


def test_forward_return_enters_next_open():
    idx = pd.bdate_range("2024-01-01", periods=10)
    df = pd.DataFrame({"open": np.arange(10) + 100.0, "close": np.arange(10) + 100.5}, index=idx)
    fwd = backtest.forward_returns(df, 5)
    assert fwd.iloc[0] == (df["close"].iloc[5] / df["open"].iloc[1] - 1) * 100
    assert fwd.iloc[-5:].isna().all()


def test_bracket_stop_wins_same_day_and_trades_do_not_overlap(daily):
    f = technicals.compute(daily)
    buy = pd.Series(True, index=daily.index) & f["daily_sigma"].notna() & f["atr"].notna()
    tr = backtest.simulate_brackets(daily, f, buy, 5, cost_pct=0.34)
    assert len(tr) > 50
    assert (tr["entry_date"].iloc[1:].to_numpy() > tr["exit_date"].iloc[:-1].to_numpy()).all()
    assert (tr["days_held"] <= 5).all()
    stops = tr[tr.exit_reason == "stop"]
    assert (stops["exit"] <= stops["stop"] + 1e-9).all()
    assert np.allclose(tr["gross_pct"] - tr["net_pct"], 0.34)


def test_run_end_to_end_no_edge_on_random_walks():
    data = {f"S{i}": synth(i, n=900) for i in range(6)}
    data["NIFTY50"] = synth(50, n=900, vol=0.01)
    summary, trades = backtest.run(list(data)[:6], lambda s: data[s])
    for h in ("week", "month"):
        s = summary[h]
        assert s["symbols"] == 6 and s["buy_signals"] > 0
        assert abs(s["excess_t_stat"]) < 3      # random walks: no real edge should appear
    md = backtest.render_markdown(summary)
    assert "Excess over universe" in md
