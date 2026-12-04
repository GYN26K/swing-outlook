"""Full study: per stock group and horizon, test each feature on training years, fit the ranking
model and the sentiment filter on training years, and report the untouched test period."""
from __future__ import annotations

import json
import logging
from pathlib import Path

import numpy as np
import pandas as pd

from swingoutlook import research as R
from swingoutlook.config import PROJECT_ROOT

log = logging.getLogger(__name__)

TRAIN = ("2012-01-01", "2024-11-30")
TEST = ("2024-12-01", "2026-12-31")
FUND_TRAIN = ("2023-06-01", "2024-11-30")   # free annual statements only reach back to ~FY2022
HORIZONS = {"week": 5, "month": 21}
GROUPS = {  # group -> (index lists from constituents.csv, min 20-day median traded value in Rs crore)
    "Nifty 100 (large caps)": (["nifty50", "niftynext50"], 20.0),
    "Nifty Midcap 150": (["midcap150"], 5.0),
    "Nifty Bank": (["niftybank"], 20.0),
}
TOP_N = {"Nifty 100 (large caps)": 10, "Nifty Midcap 150": 10, "Nifty Bank": 3}


def eligible_mask(u: R.Universe, symbols: list[str], min_value_cr: float) -> pd.DataFrame:
    cols = [s for s in symbols if s in u.close.columns]
    m = pd.DataFrame(False, index=u.close.index, columns=u.close.columns)
    sub = (u.feats["traded_value_cr"][cols] >= min_value_cr) & u.feats["sma200"][cols].notna() & u.close[cols].notna()
    m[cols] = sub
    return m


def run(u: R.Universe, loader, groups: dict | None = None, with_fundamentals: bool = True,
        train=TRAIN, test=TEST, fund_train=FUND_TRAIN) -> dict:
    groups = groups or GROUPS
    meta = u.meta
    results: dict = {"train": train, "test": test, "groups": {}}
    feats_all = dict(R.TECH_FEATURES)
    if with_fundamentals:
        feats_all.update(R.FUND_FEATURES)
    for g, (lists, min_val) in groups.items():
        syms = sorted(set(meta.loc[meta["index"].isin(lists), "symbol"])) if "index" in meta else list(u.close.columns)
        elig = eligible_mask(u, syms, min_val)
        n_names = int(elig.loc[test[0]:test[1]].sum(axis=1).median()) if elig.any().any() else 0
        if n_names < 5:
            log.warning("group %s has too few eligible stocks (%d)", g, n_names)
            continue
        gres = {"stocks_in_list": len(syms), "median_eligible_test": n_names, "horizons": {}}
        top_n = min(TOP_N.get(g, 10), max(1, n_names // 3))
        for h, days in HORIZONS.items():
            ic_tr = R.ic_table(u, R.TECH_FEATURES, days, *train, elig)
            ic_te = R.ic_table(u, feats_all, days, *test, elig)
            if with_fundamentals:
                ic_fund = R.ic_table(u, R.FUND_FEATURES, days, *fund_train, elig)
                ic_tr = pd.concat([ic_tr, ic_fund])
            weights = R.fit_weights(ic_tr.drop(index=["tech_week", "tech_month"], errors="ignore"))
            hres = {"ic_train": ic_tr.reset_index().to_dict("records"),
                    "ic_test": ic_te.reset_index().to_dict("records"), "weights": weights}
            # sentiment filter chosen on training years only
            score = R.composite(u, weights, elig) if weights else None
            regime_train = {}
            if score is not None:
                for name, rule in R.REGIME_RULES.items():
                    try:
                        inv = rule(u.market)
                    except KeyError:
                        continue
                    p = R.portfolio(u, score, days, top_n, *train, invest=inv)
                    regime_train[name] = {k: p.get(k) for k in ("cagr_pct", "sharpe", "max_drawdown_pct")}
                best = max(regime_train, key=lambda k: (regime_train[k]["sharpe"] or -9)) if regime_train else None
            else:
                best = None
            hres["regime_train"] = regime_train
            hres["regime_chosen"] = best
            # ---- test period, nothing below was used to choose anything
            tests = {}
            if score is not None:
                p = R.portfolio(u, score, days, top_n, *test)
                tests["new model (top %d)" % top_n] = p
                if best and best != "always invested":
                    p2 = R.portfolio(u, score, days, top_n, *test, invest=R.REGIME_RULES[best](u.market))
                    tests[f"new model + filter: {best}"] = p2
                ic_c = R.rank_ic(score, R.forward(u, days).where(elig)).loc[test[0]:test[1]].dropna().iloc[::days]
                hres["composite_ic_test"] = {"ic": round(float(ic_c.mean()), 4),
                                             "t": round(float(ic_c.mean() / ic_c.std() * np.sqrt(len(ic_c))), 2) if len(ic_c) > 2 else None,
                                             "periods": int(len(ic_c))}
            old = u.feats[f"tech_{h}"].where(elig)
            tests["first model (technical score)"] = R.portfolio(u, old, days, top_n, *test)
            ew = R.equal_weight_index(u, elig)
            bench = {"equal weight, all eligible stocks": R.benchmark(ew, *test)}
            try:
                bench["Nifty 50 index"] = R.benchmark(loader("NIFTY50")["close"], *test)
            except Exception:  # noqa: BLE001
                pass
            if g == "Nifty Bank":
                try:
                    bench["Bank Nifty index"] = R.benchmark(loader("BANKNIFTY")["close"], *test)
                except Exception:  # noqa: BLE001
                    pass
            if g == "Nifty Midcap 150":
                try:
                    bench["Nifty Midcap index"] = R.benchmark(loader("NIFTYMIDCAP")["close"], *test)
                except Exception:  # noqa: BLE001
                    pass
            hres["test"] = {k: {kk: vv for kk, vv in v.items() if kk != "log"} for k, v in tests.items()}
            hres["benchmarks"] = bench
            hres["top_n"] = top_n
            hres["_logs"] = {k: v.get("log") for k, v in tests.items()}
            gres["horizons"][h] = hres
        results["groups"][g] = gres
    results["regime_today"] = {k: (None if v.dropna().empty else round(float(v.dropna().iloc[-1]), 3))
                               for k, v in u.market.items()}
    return results


def save(results: dict, out_dir: Path | None = None) -> str:
    out_dir = out_dir or PROJECT_ROOT / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    clean = json.loads(json.dumps(results, default=lambda o: None))
    for g in clean["groups"].values():
        for h in g["horizons"].values():
            h.pop("_logs", None)
    for g, gr in results["groups"].items():
        for h, hr in gr["horizons"].items():
            for name, lg in hr.get("_logs", {}).items():
                if lg is not None and not lg.empty:
                    slug = f"{g}_{h}_{name}".lower()
                    slug = "".join(ch if ch.isalnum() else "_" for ch in slug)[:80]
                    lg.to_csv(out_dir / f"picks_{slug}.csv", index=False)
    (out_dir / "study.json").write_text(json.dumps(clean, indent=2))
    weights = {g: {h: hr["weights"] for h, hr in gr["horizons"].items()} for g, gr in clean["groups"].items()}
    regime = {g: {h: hr["regime_chosen"] for h, hr in gr["horizons"].items()} for g, gr in clean["groups"].items()}
    (out_dir / "model.json").write_text(json.dumps({"weights": weights, "regime": regime}, indent=2))
    md = render(clean)
    (out_dir / "study_report.md").write_text(md, encoding="utf-8")
    return md


def _fmt(d: dict) -> str:
    if not d:
        return "n/a"
    return (f"{d.get('total_return_pct', float('nan')):+.1f}% total, {d.get('cagr_pct', float('nan')):+.1f}%/yr, "
            f"max drawdown {d.get('max_drawdown_pct', float('nan')):.1f}%")


def render(res: dict) -> str:
    L = ["# Universe study: which indicators work, and the last 2 years out of sample", "",
         f"Training (all choices made here): {res['train'][0]} to {res['train'][1]}. "
         f"Test (untouched): {res['test'][0]} onwards. Costs: delivery charges + slippage on every trade.", ""]
    for g, gr in res["groups"].items():
        L += [f"## {g}", "", f"{gr['stocks_in_list']} stocks in the list; about {gr['median_eligible_test']} pass the liquidity filter.", ""]
        for h, hr in gr["horizons"].items():
            L += [f"### {h.title()} rebalance, top {hr['top_n']} picks", "", "**Last 2 years (test):**", "",
                  "| Strategy | Return | Sharpe | Win periods | Turnover |", "| --- | --- | --- | --- | --- |"]
            for k, v in hr["test"].items():
                if v.get("periods"):
                    L.append(f"| {k} | {_fmt(v)} | {v.get('sharpe')} | {v.get('win_periods_pct')}% | {v.get('avg_turnover')} |")
            for k, v in hr["benchmarks"].items():
                L.append(f"| {k} (buy and hold) | {_fmt(v)} | | | |")
            if "composite_ic_test" in hr:
                c = hr["composite_ic_test"]
                L += ["", f"New model's ranking skill in the test years: IC {c['ic']:+.3f} (t = {c['t']}, {c['periods']} periods)."]
            L += ["", f"Model weights fitted on training years: " +
                  (", ".join(f"{k} {v:+.3f}" for k, v in hr["weights"].items()) or "none significant"),
                  f"Sentiment filter chosen on training years: {hr['regime_chosen']}", ""]
            if hr.get("regime_train"):
                L += ["Sentiment filters tried on training years (new model):", "",
                      "| Filter | CAGR | Sharpe | Max drawdown |", "| --- | --- | --- | --- |"]
                L += [f"| {k} | {v['cagr_pct']}% | {v['sharpe']} | {v['max_drawdown_pct']}% |" for k, v in hr["regime_train"].items()]
                L.append("")
            L += [
                  "Each indicator on its own (rank IC with the next-period return; |t| >= 2 means unlikely to be luck):", "",
                  "| Indicator | Train IC (t) | Test IC (t) |", "| --- | --- | --- |"]
            te = {r["feature"]: r for r in hr["ic_test"]}
            for r in hr["ic_train"]:
                t = te.get(r["feature"], {})
                L.append(f"| {r['label']} | {r['ic']:+.3f} ({r['t']}) | "
                         + (f"{t.get('ic'):+.3f} ({t.get('t')})" if t.get("ic") == t.get("ic") and t.get("ic") is not None else "n/a") + " |")
            L.append("")
    rt = res.get("regime_today", {})
    L += ["## Market sentiment today", "", ", ".join(f"{k}: {v}" for k, v in rt.items()), "",
          "Caveats: today's index members are used for past years (survivorship bias, strongest in "
          "midcaps); fundamentals use Yahoo annual statements with a 75-day reporting lag and only "
          "~18 months of training; Yahoo data is unofficial.", ""]
    return "\n".join(L)
