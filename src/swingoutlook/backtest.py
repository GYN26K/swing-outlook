"""Backtest of the TECHNICAL signal at 1-week and 1-month horizons on daily history.

Rules (fixed in config/settings.yaml before running; not tuned on these results):
- Score every stock at each day's close using only data up to that close.
- Buy signal: technical score >= buy_score and no volatility risk flag.
- Sell signal: technical score <= sell_score (exit/avoid; no shorting, so it is judged by whether
  the stock then does worse than the universe).
- Entry at the NEXT day's open. Two exits are measured:
  fixed hold: exit at the close `days` trading days after the signal;
  bracket: the outlook's own target1 / stop, else the close after `days` (stop wins if both
  are touched on the same day, a conservative assumption).
- Costs: delivery round trip (STT both sides, stamp, exchange, SEBI, GST, DP) plus slippage.
- Excess vs universe: on each signal date, mean forward return of Buy stocks minus mean of all
  scored stocks; dates are sampled every `days` days so returns do not overlap, and the t-stat
  is computed on that series (stocks that move together on the same date count once).
"""
from __future__ import annotations

import json
import logging
import math
from dataclasses import dataclass

import numpy as np
import pandas as pd

from swingoutlook import technicals
from swingoutlook.config import PROJECT_ROOT, load
from swingoutlook.costs import round_trip_pct
from swingoutlook.outlook import long_levels

log = logging.getLogger(__name__)
SCORE_BINS = [-100, -50, -25, 0, 25, 50, 100]


@dataclass
class SymbolResult:
    panel: pd.DataFrame      # one row per scored day: date, symbol, score, signal, fwd_pct
    trades: pd.DataFrame     # bracket trades


def forward_returns(df: pd.DataFrame, days: int) -> pd.Series:
    """% return from the next day's open to the close `days` days after the signal day."""
    entry = df["open"].shift(-1)
    exit_ = df["close"].shift(-days)
    return (exit_ / entry - 1) * 100


def simulate_brackets(df: pd.DataFrame, f: pd.DataFrame, buy: pd.Series, days: int,
                      cost_pct: float) -> pd.DataFrame:
    """Non-overlapping long trades with the outlook's own target1 and stop."""
    o, h, low, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    idx = np.flatnonzero(buy.to_numpy())
    rows, busy_until = [], -1
    n = len(df)
    for i in idx:
        if i <= busy_until or i + days >= n:
            continue
        t1, _, stop = long_levels(f.iloc[i], days)
        entry = o[i + 1]
        if not (stop < entry < t1):          # gapped through a level: plan is void, no trade
            continue
        exit_px, exit_j, why = c[i + days], i + days, "time"
        for j in range(i + 1, i + days + 1):
            first = j == i + 1
            if low[j] <= stop:
                exit_px, exit_j, why = (stop if first else min(o[j], stop)), j, "stop"
                break
            if h[j] >= t1:
                exit_px, exit_j, why = (t1 if first else max(o[j], t1)), j, "target"
                break
        gross = (exit_px / entry - 1) * 100
        rows.append({"signal_date": df.index[i], "entry_date": df.index[i + 1], "exit_date": df.index[exit_j],
                     "entry": entry, "target": t1, "stop": stop, "exit": exit_px, "exit_reason": why,
                     "days_held": exit_j - i, "gross_pct": gross, "net_pct": gross - cost_pct})
        busy_until = exit_j
    return pd.DataFrame(rows)


def run_symbol(symbol: str, df: pd.DataFrame, index_close: pd.Series | None, horizon: str,
               cfg: dict, cost_pct: float) -> SymbolResult:
    days = cfg["horizons"][horizon]["days"]
    v = cfg["verdict"]
    f = technicals.compute(df, index_close)
    score = technicals.technical_score(f, horizon, cfg["technical_weights"][horizon])
    risky = technicals.risky_series(f, cfg)
    valid = score.notna() & (np.arange(len(df)) >= cfg["backtest"]["min_history_days"])
    buy = valid & (score >= v["buy_score"]) & ~risky
    sell = valid & (score <= v["sell_score"])
    panel = pd.DataFrame({"date": df.index, "symbol": symbol, "score": score.to_numpy(),
                          "signal": np.select([buy, sell], ["buy", "sell"], "none"),
                          "fwd_pct": forward_returns(df, days).to_numpy()})
    panel = panel[valid.to_numpy() & panel["fwd_pct"].notna().to_numpy()]
    trades = simulate_brackets(df, f, buy, days, cost_pct)
    if not trades.empty:
        trades.insert(0, "symbol", symbol)
    return SymbolResult(panel, trades)


def _t(x: pd.Series) -> float:
    x = x.dropna()
    if len(x) < 3 or x.std() == 0:
        return float("nan")
    return float(x.mean() / x.std() * math.sqrt(len(x)))


def summarise(panel: pd.DataFrame, trades: pd.DataFrame, days: int, cost_pct: float,
              index_fwd: pd.Series | None = None) -> dict:
    by_date = panel.groupby("date")
    all_mean = by_date["fwd_pct"].mean()
    buy_mean = panel[panel.signal == "buy"].groupby("date")["fwd_pct"].mean()
    sell_mean = panel[panel.signal == "sell"].groupby("date")["fwd_pct"].mean()
    dates = all_mean.index.sort_values()
    sampled = dates[::days]  # non-overlapping holding periods
    ex_buy = (buy_mean - all_mean).reindex(sampled).dropna()
    ex_sell = (sell_mean - all_mean).reindex(sampled).dropna()
    buys = panel[panel.signal == "buy"]["fwd_pct"]
    sells = panel[panel.signal == "sell"]["fwd_pct"]

    half = dates[len(dates) // 2]
    yrs = {}
    for y, g in ex_buy.groupby(ex_buy.index.year):
        bm = buy_mean.reindex(g.index).mean()
        yrs[int(y)] = {"buy_net_mean_pct": round(float(bm - cost_pct), 2),
                       "excess_vs_universe_pct": round(float(g.mean()), 2), "periods": int(len(g))}

    panel = panel.assign(bucket=pd.cut(panel["score"], SCORE_BINS, include_lowest=True))
    buckets = {str(k): {"n": int(len(g)), "fwd_mean_pct": round(float(g["fwd_pct"].mean()), 2),
                        "up_pct": round(float((g["fwd_pct"] > 0).mean() * 100), 1)}
               for k, g in panel.groupby("bucket", observed=True)}

    tr = trades
    bracket = {}
    if not tr.empty:
        wins, losses = tr.loc[tr.net_pct > 0, "net_pct"].sum(), -tr.loc[tr.net_pct <= 0, "net_pct"].sum()
        bracket = {"trades": int(len(tr)), "win_rate_pct": round(float((tr.net_pct > 0).mean() * 100), 1),
                   "net_mean_pct": round(float(tr.net_pct.mean()), 2),
                   "net_median_pct": round(float(tr.net_pct.median()), 2),
                   "profit_factor": round(float(wins / losses), 2) if losses > 0 else None,
                   "avg_days_held": round(float(tr.days_held.mean()), 1),
                   "exit_reasons": tr.exit_reason.value_counts().to_dict(),
                   "t_stat_net": round(_t(tr.net_pct), 2)}

    out = {
        "period": f"{dates.min().date()} to {dates.max().date()}",
        "symbols": int(panel["symbol"].nunique()),
        "scored_days": int(len(panel)),
        "cost_pct_round_trip": round(cost_pct, 3),
        "baseline_net_mean_pct": round(float(panel["fwd_pct"].mean() - cost_pct), 2),
        "baseline_up_pct": round(float((panel["fwd_pct"] > 0).mean() * 100), 1),
        "buy_signals": int(len(buys)),
        "buy_fixed_gross_mean_pct": round(float(buys.mean()), 2),
        "buy_fixed_net_mean_pct": round(float(buys.mean() - cost_pct), 2),
        "buy_fixed_net_win_pct": round(float((buys - cost_pct > 0).mean() * 100), 1),
        "excess_vs_universe_pct": round(float(ex_buy.mean()), 2),
        "excess_t_stat": round(_t(ex_buy), 2),
        "excess_first_half_pct": round(float(ex_buy[ex_buy.index < half].mean()), 2),
        "excess_second_half_pct": round(float(ex_buy[ex_buy.index >= half].mean()), 2),
        "excess_periods": int(len(ex_buy)),
        "sell_signals": int(len(sells)),
        "sell_fwd_mean_pct": round(float(sells.mean()), 2),
        "sell_excess_vs_universe_pct": round(float(ex_sell.mean()), 2),
        "sell_excess_t_stat": round(_t(ex_sell), 2),
        "bracket": bracket,
        "score_buckets": buckets,
        "by_year": yrs,
    }
    if index_fwd is not None:
        nf = index_fwd.reindex(sampled).dropna()
        out["nifty_fwd_mean_pct"] = round(float(nf.mean()), 2)
    return out


def run(symbols: list[str], loader, horizons=("week", "month"), cfg: dict | None = None,
        index_symbol: str = "NIFTY50") -> tuple[dict, dict[str, pd.DataFrame]]:
    """loader(symbol) -> daily OHLCV frame. Returns (summary per horizon, trades per horizon)."""
    cfg = cfg or load()
    bt = cfg["backtest"]
    cost = round_trip_pct(bt["notional_inr"], bt["slippage_pct_per_side"])
    try:
        idx = loader(index_symbol)
        index_close = idx["close"]
    except Exception as e:  # noqa: BLE001
        log.warning("no index data (%s); relative strength is skipped", e)
        idx, index_close = None, None
    frames = {}
    for s in symbols:
        try:
            df = loader(s)
            df = df[df.index >= pd.Timestamp(bt["start"]) - pd.Timedelta(days=400)]
            if len(df) < bt["min_history_days"] + 50:
                log.warning("skip %s: only %d days", s, len(df))
                continue
            frames[s] = df
        except Exception as e:  # noqa: BLE001
            log.warning("skip %s: %s", s, e)
    summary, all_trades = {}, {}
    for h in horizons:
        days = cfg["horizons"][h]["days"]
        panels, trades = [], []
        for s, df in frames.items():
            r = run_symbol(s, df, index_close, h, cfg, cost)
            panels.append(r.panel[r.panel["date"] >= pd.Timestamp(bt["start"])])
            if not r.trades.empty:
                trades.append(r.trades[r.trades["signal_date"] >= pd.Timestamp(bt["start"])])
        panel = pd.concat(panels, ignore_index=True)
        tr = pd.concat(trades, ignore_index=True) if trades else pd.DataFrame()
        index_fwd = forward_returns(idx, days) if idx is not None else None
        summary[h] = summarise(panel, tr, days, cost, index_fwd)
        summary[h]["skipped_symbols"] = sorted(set(symbols) - set(frames))
        all_trades[h] = tr
    return summary, all_trades


def write_report(summary: dict, trades: dict[str, pd.DataFrame], out_dir=None) -> str:
    out_dir = out_dir or PROJECT_ROOT / "reports"
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "backtest_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    for h, t in trades.items():
        t.to_csv(out_dir / f"trades_{h}.csv", index=False)
    md = render_markdown(summary)
    (out_dir / "backtest_report.md").write_text(md)
    return md


def render_markdown(summary: dict) -> str:
    L = ["# Technical signal backtest", ""]
    for h, s in summary.items():
        days = "5" if h == "week" else "21"
        L += [f"## {h.title()} horizon ({days} trading days)", "",
              f"Period {s['period']}, {s['symbols']} stocks, {s['scored_days']:,} stock-days scored. "
              f"Round-trip cost {s['cost_pct_round_trip']:.2f}% (delivery charges + slippage).", "",
              "| Measure | Value |", "| --- | --- |",
              f"| Buy any stock any day (baseline), net | {s['baseline_net_mean_pct']:+.2f}% |",
              f"| Buy signals: count | {s['buy_signals']:,} |",
              f"| Buy signals, fixed hold, net mean | {s['buy_fixed_net_mean_pct']:+.2f}% |",
              f"| Buy signals, fixed hold, % of trades profitable after costs | {s['buy_fixed_net_win_pct']:.1f}% |",
              f"| **Excess over universe (Buy minus all stocks, same dates)** | **{s['excess_vs_universe_pct']:+.2f}% (t = {s['excess_t_stat']:.2f}, {s['excess_periods']} periods)** |",
              f"| Excess, first half / second half | {s['excess_first_half_pct']:+.2f}% / {s['excess_second_half_pct']:+.2f}% |",
              f"| Sell signals: forward return | {s['sell_fwd_mean_pct']:+.2f}% (excess {s['sell_excess_vs_universe_pct']:+.2f}%, t = {s['sell_excess_t_stat']:.2f}) |"]
        if "nifty_fwd_mean_pct" in s:
            L.append(f"| Nifty 50 same horizon, gross | {s['nifty_fwd_mean_pct']:+.2f}% |")
        b = s.get("bracket") or {}
        if b:
            L.append(f"| Bracket trades (target/stop): count, win rate, net mean, median | {b['trades']:,}, "
                     f"{b['win_rate_pct']:.1f}%, {b['net_mean_pct']:+.2f}%, {b['net_median_pct']:+.2f}% |")
            L.append(f"| Bracket: profit factor, avg days held, exits | {b['profit_factor']}, {b['avg_days_held']}, "
                     f"{b['exit_reasons']} |")
        L += ["", "Forward return by technical score (all stock-days, gross):", "",
              "| Score | Stock-days | Mean fwd return | % up |", "| --- | --- | --- | --- |"]
        for k, v in s["score_buckets"].items():
            L.append(f"| {k} | {v['n']:,} | {v['fwd_mean_pct']:+.2f}% | {v['up_pct']:.1f}% |")
        L += ["", "By year:", "", "| Year | Buy net mean | Excess vs universe | Periods |", "| --- | --- | --- | --- |"]
        for y, v in s["by_year"].items():
            L.append(f"| {y} | {v['buy_net_mean_pct']:+.2f}% | {v['excess_vs_universe_pct']:+.2f}% | {v['periods']} |")
        if s.get("skipped_symbols"):
            L += ["", f"Skipped (no data): {', '.join(s['skipped_symbols'])}"]
        L.append("")
    L += ["Caveats: the universe is today's large caps (survivorship bias flatters long results); "
          "Yahoo data is unofficial; fundamentals are not tested (no free point-in-time data); "
          "a t-stat below about 2 means the result could easily be luck.", ""]
    return "\n".join(L)
