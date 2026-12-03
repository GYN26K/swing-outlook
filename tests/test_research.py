import numpy as np
import pandas as pd

from swingoutlook import research as R
from swingoutlook import study


def make_data(n_stocks=40, n=1500, seed=0, momentum=0.0):
    """Random stocks; with momentum>0, last month's winners drift up next month."""
    rng = np.random.default_rng(seed)
    idx = pd.bdate_range("2019-01-01", periods=n)
    data = {}
    for k in range(n_stocks):
        r = rng.normal(0.0003, 0.018, n)
        if momentum:
            r[21:] += momentum * pd.Series(r).rolling(21).sum().shift(1).fillna(0).to_numpy()[21:] / 21
        c = 100 * np.exp(np.cumsum(r))
        o = c * np.exp(rng.normal(0, 0.003, n))
        data[f"S{k}"] = pd.DataFrame({"open": o, "high": np.maximum(o, c) * 1.005, "low": np.minimum(o, c) * 0.995,
                                      "close": c, "volume": 5_000_000}, index=idx)
    data["NIFTY50"] = data["S0"].copy()
    data["INDIAVIX"] = data["S1"].copy() / 5
    return data


def test_rank_ic_perfect_and_inverse():
    idx = pd.bdate_range("2024-01-01", periods=3)
    x = pd.DataFrame(np.tile(np.arange(25.0), (3, 1)), index=idx)
    assert np.allclose(R.rank_ic(x, x * 2), 1)
    assert np.allclose(R.rank_ic(x, -x), -1)


def test_study_runs_and_finds_planted_momentum():
    data = make_data(momentum=0.6)
    syms = [s for s in data if s.startswith("S")]
    meta = pd.DataFrame({"symbol": syms, "index": "nifty50", "industry": "x"})
    u = R.build_universe(syms, lambda s: data[s], meta, start="2019-06-01")
    groups = {"G": (["nifty50"], 0.0)}
    res = study.run(u, lambda s: data[s], groups, with_fundamentals=False,
                    train=("2019-06-01", "2022-12-31"), test=("2023-01-01", "2025-12-31"))
    m = res["groups"]["G"]["horizons"]["month"]
    ic = {r["feature"]: r for r in m["ic_train"]}
    assert ic["ret_21"]["ic"] > 0.02          # planted effect detected in training
    assert m["weights"]                        # and used by the model
    assert m["test"]["new model (top 10)"]["periods"] > 5
    md = study.render(__import__("json").loads(__import__("json").dumps(res, default=lambda o: None)))
    assert "Last 2 years" in md


def test_portfolio_costs_only_on_turnover():
    data = make_data(n_stocks=25, n=600)
    syms = [s for s in data if s.startswith("S")]
    u = R.build_universe(syms, lambda s: data[s], start="2019-06-01")
    const = pd.DataFrame(np.tile(np.arange(len(u.close.columns), dtype=float), (len(u.close), 1)),
                         index=u.close.index, columns=u.close.columns)
    p = R.portfolio(u, const, 5, 5, "2019-06-01", "2021-06-01", cost_pct=0.5)
    log = p["log"]
    assert log["turnover"].iloc[0] == 0.5 and (log["turnover"].iloc[1:] == 0).all()   # same picks every time
