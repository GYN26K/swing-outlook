"""Command line: `swingoutlook analyze TCS`, `swingoutlook backtest`. Run with --help for options."""
from __future__ import annotations

import argparse
import json
import logging
import sys

from swingoutlook.config import load


def cmd_analyze(args) -> None:
    from swingoutlook import fundamentals, outlook, technicals
    from swingoutlook.data import canonical, load_daily

    failed = []
    for raw_sym in args.symbols:
        sym = canonical(raw_sym)
        if sym != raw_sym.upper().removesuffix(".NS"):
            print(f"({raw_sym.upper()} now trades as {sym})")
        try:
            df = load_daily(sym, start="2018-01-01", refresh=args.refresh)
        except Exception as e:  # noqa: BLE001
            print(f"{sym}: skipped, {e}\n")
            failed.append(sym)
            continue
        try:
            idx = load_daily("NIFTY50", start="2018-01-01", refresh=args.refresh)["close"]
        except Exception as e:  # noqa: BLE001
            logging.warning("Nifty 50 unavailable (%s); skipping relative strength", e)
            idx = None
        f = technicals.compute(df, idx)
        if args.no_fundamentals:
            fv = fundamentals.FundamentalView(None, 0, ["Fundamentals skipped (--no-fundamentals)."])
        else:
            try:
                fv = fundamentals.score(fundamentals.fetch_snapshot(sym))
            except Exception as e:  # noqa: BLE001
                fv = fundamentals.FundamentalView(None, 0, [f"Fundamentals unavailable: {e}"])
        o = outlook.build(sym, f, fv)
        from swingoutlook import debate

        d = debate.run(sym, df)
        if args.json:
            import json as _json
            print(_json.dumps({"outlook": _json.loads(o.to_json()), "debate": debate.to_dict(d)}, indent=2, default=str))
        else:
            print(outlook.render(o))
            print("\n" + debate.render(d))
        if len(args.symbols) > 1 and not args.json:
            print("\n" + "-" * 78 + "\n")
    if failed:
        print(f"Could not analyse: {', '.join(failed)}")
        sys.exit(1)


def cmd_backtest(args) -> None:
    from swingoutlook import backtest
    from swingoutlook.data import load_daily

    cfg = load()
    syms = [s.upper() for s in args.symbols] if args.symbols else list(cfg["universe"])
    if args.limit:
        syms = syms[: args.limit]
    start = "2010-06-01"
    summary, trades = backtest.run(syms, lambda s: load_daily(s, start=start, refresh=args.refresh), cfg=cfg)
    print(backtest.write_report(summary, trades))
    print("Saved reports/backtest_report.md, reports/backtest_summary.json, reports/trades_*.csv")


def cmd_fetch(args) -> None:
    from swingoutlook import fetch

    fetch.run(start=args.start, with_fundamentals=not args.no_fundamentals, only_missing=args.only_missing)


def _universe(args):
    import pandas as pd

    from swingoutlook import research
    from swingoutlook.data import CACHE, load_cached

    meta = pd.read_csv(CACHE.parent / "constituents.csv")
    syms = sorted(set(meta["symbol"]))
    fund_dir = CACHE.parent / "fundamentals"
    u = research.build_universe(syms, load_cached, meta, fund_dir if fund_dir.exists() else None)
    return u, load_cached


def cmd_study(args) -> None:
    from swingoutlook import study

    u, loader = _universe(args)
    res = study.run(u, loader, with_fundamentals=not args.no_fundamentals)
    print(study.save(res))
    print("Saved reports/study_report.md, reports/study.json, reports/model.json, reports/picks_*.csv")


def cmd_scan(args) -> None:
    from swingoutlook import scan

    u, loader = _universe(args)
    print(scan.render(scan.run(u, loader, top=args.top)))


def cmd_debate(args) -> None:
    from swingoutlook import debate
    from swingoutlook.data import canonical, load_daily

    for raw in args.symbols:
        sym = canonical(raw)
        print(debate.render(debate.run(sym, load_daily(sym, start="2018-01-01", refresh=args.refresh))))
        print()


def cmd_reliability(args) -> None:
    import pandas as pd

    from swingoutlook import reliability
    from swingoutlook.data import CACHE, load_cached

    meta = pd.read_csv(CACHE.parent / "constituents.csv")
    rel = reliability.build(sorted(set(meta["symbol"])), load_cached)
    md = reliability.render(rel)
    (reliability.PATH.parent / "indicator_reliability.md").write_text(md, encoding="utf-8")
    print(md)


def cmd_costs(args) -> None:
    from swingoutlook.costs import round_trip

    c = round_trip(args.qty, args.buy, args.sell)
    gross = (args.sell - args.buy) * args.qty
    print(json.dumps({**c.__dict__, "total": round(c.total, 2), "gross_pnl": round(gross, 2),
                      "net_pnl": round(gross - c.total, 2)}, indent=2))


def main(argv: list[str] | None = None) -> None:
    logging.basicConfig(level=logging.WARNING, format="%(levelname)s %(name)s: %(message)s")
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(prog="swingoutlook",
                                description="1-week / 1-month outlook for NSE stocks (research only, not advice)")
    sub = p.add_subparsers(dest="cmd", required=True)

    a = sub.add_parser("analyze", help="outlook for one or more NSE symbols, e.g. analyze TCS INFY")
    a.add_argument("symbols", nargs="+")
    a.add_argument("--json", action="store_true")
    a.add_argument("--refresh", action="store_true", help="ignore today's cached prices")
    a.add_argument("--no-fundamentals", action="store_true")
    a.set_defaults(fn=cmd_analyze)

    b = sub.add_parser("backtest", help="test the technical signal at week and month horizons")
    b.add_argument("--symbols", nargs="*", help="default: the universe in config/settings.yaml")
    b.add_argument("--limit", type=int)
    b.add_argument("--refresh", action="store_true")
    b.set_defaults(fn=cmd_backtest)

    fe = sub.add_parser("fetch", help="download index lists, prices, VIX, sectors and fundamentals; zip them")
    fe.add_argument("--start", default="2010-01-01")
    fe.add_argument("--no-fundamentals", action="store_true")
    fe.add_argument("--only-missing", action="store_true", help="fetch only symbols not yet in the cache, then rebuild the bundle")
    fe.set_defaults(fn=cmd_fetch)

    st = sub.add_parser("study", help="test every indicator, fit the model on training years, report the last 2 years")
    st.add_argument("--no-fundamentals", action="store_true")
    st.set_defaults(fn=cmd_study)

    sc = sub.add_parser("scan", help="rank every stock now: this week's and this month's top picks per group")
    sc.add_argument("--top", type=int, default=10)
    sc.set_defaults(fn=cmd_scan)

    db = sub.add_parser("debate", help="every indicator votes Buy/Sell/Hold; bull vs bear; judge weighs by track record")
    db.add_argument("symbols", nargs="+")
    db.add_argument("--refresh", action="store_true")
    db.set_defaults(fn=cmd_debate)

    rl = sub.add_parser("reliability", help="re-measure every indicator's track record on the cached universe")
    rl.set_defaults(fn=cmd_reliability)

    c = sub.add_parser("costs", help="delivery charges for one round trip")
    c.add_argument("--qty", type=int, required=True)
    c.add_argument("--buy", type=float, required=True)
    c.add_argument("--sell", type=float, required=True)
    c.set_defaults(fn=cmd_costs)

    args = p.parse_args(argv)
    args.fn(args)


if __name__ == "__main__":
    main()
