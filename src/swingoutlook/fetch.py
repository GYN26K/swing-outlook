"""Download everything the research needs into data/cache/, then zip it into data_bundle.zip.

- Index constituents from niftyindices.com (Nifty 50, Next 50, Midcap 150, Nifty Bank), with sector.
- Daily prices since 2010 for every constituent, Nifty 50, Bank Nifty, India VIX and sector indices.
- Fundamentals from Yahoo: current snapshot plus annual and quarterly statements (about 4 years
  annual, 5 quarters), used for an approximate point-in-time fundamental test.

Run on a machine that can reach Yahoo Finance and niftyindices.com.
"""
from __future__ import annotations

import io
import json
import logging
import time
import zipfile
from pathlib import Path

import pandas as pd

from swingoutlook.config import PROJECT_ROOT
from swingoutlook.data import CACHE, load_daily

log = logging.getLogger(__name__)
DATA = PROJECT_ROOT / "data" / "cache"
LISTS = {
    "nifty50": "ind_nifty50list.csv",
    "niftynext50": "ind_niftynext50list.csv",
    "midcap150": "ind_niftymidcap150list.csv",
    "niftybank": "ind_niftybanklist.csv",
}
LIST_URLS = ["https://www.niftyindices.com/IndexConstituent/{f}",
             "https://nsearchives.nseindia.com/content/indices/{f}"]
# Yahoo codes for market-wide and sector series. Missing ones are skipped and reported.
MARKET_SERIES = {
    "NIFTY50": "^NSEI", "BANKNIFTY": "^NSEBANK", "INDIAVIX": "^INDIAVIX", "NIFTYMIDCAP": "^NSEMDCP50",
    "NIFTYIT": "^CNXIT", "NIFTYAUTO": "^CNXAUTO", "NIFTYPHARMA": "^CNXPHARMA", "NIFTYFMCG": "^CNXFMCG",
    "NIFTYMETAL": "^CNXMETAL", "NIFTYREALTY": "^CNXREALTY", "NIFTYENERGY": "^CNXENERGY",
    "NIFTYPSUBANK": "^CNXPSUBANK", "NIFTYINFRA": "^CNXINFRA", "NIFTYMEDIA": "^CNXMEDIA",
}
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)", "Accept": "text/csv,*/*"}


def fetch_lists() -> pd.DataFrame:
    import requests

    frames = []
    for name, f in LISTS.items():
        for tmpl in LIST_URLS:
            try:
                r = requests.get(tmpl.format(f=f), headers=HEADERS, timeout=30)
                r.raise_for_status()
                df = pd.read_csv(io.StringIO(r.text))
                df.columns = [c.strip() for c in df.columns]
                df["index"] = name
                frames.append(df[["Symbol", "Company Name", "Industry", "index"]])
                break
            except Exception as e:  # noqa: BLE001
                log.warning("list %s from %s failed: %s", name, tmpl, e)
        else:
            raise RuntimeError(f"could not download constituents for {name}")
    out = pd.concat(frames, ignore_index=True).rename(
        columns={"Symbol": "symbol", "Company Name": "name", "Industry": "industry"})
    DATA.mkdir(parents=True, exist_ok=True)
    out.to_csv(DATA / "constituents.csv", index=False)
    return out


def fetch_fundamentals(symbol: str) -> None:
    import yfinance as yf

    from swingoutlook.data import to_yahoo

    d = DATA / "fundamentals"
    d.mkdir(parents=True, exist_ok=True)
    t = yf.Ticker(to_yahoo(symbol))
    try:
        info = t.info or {}
        (d / f"{symbol}_info.json").write_text(json.dumps(info, default=str))
    except Exception as e:  # noqa: BLE001
        log.warning("info %s: %s", symbol, e)
    for kind in ("income_stmt", "quarterly_income_stmt", "balance_sheet", "quarterly_balance_sheet"):
        try:
            df = getattr(t, kind)
            if df is not None and not df.empty:
                df.to_csv(d / f"{symbol}_{kind}.csv")
        except Exception as e:  # noqa: BLE001
            log.warning("%s %s: %s", kind, symbol, e)


def _with_retry(fn, *a, tries: int = 3, wait: float = 5.0):
    for k in range(tries):
        try:
            return fn(*a)
        except Exception:  # noqa: BLE001
            if k == tries - 1:
                raise
            time.sleep(wait * (k + 1))


def run(start: str = "2010-01-01", with_fundamentals: bool = True, only_missing: bool = False) -> Path:
    if only_missing and (DATA / "constituents.csv").exists():
        lists = pd.read_csv(DATA / "constituents.csv")
    else:
        lists = fetch_lists()
    symbols = sorted(set(lists["symbol"]))
    if only_missing:
        have = {p.stem for p in CACHE.glob("*.csv")}
        symbols = [s for s in symbols if s not in have]
        print(f"Re-fetching {len(symbols)} missing symbols: {', '.join(symbols)}")
    print(f"{len(symbols)} unique symbols across {', '.join(LISTS)}")
    failed = []
    for code in MARKET_SERIES:
        if only_missing and (CACHE / f"{code}.csv").exists():
            continue
        try:
            _with_retry(lambda c: load_daily(c, start=start, refresh=True), code)
        except Exception as e:  # noqa: BLE001
            failed.append(code)
            log.warning("series %s: %s", code, e)
    for i, s in enumerate(symbols, 1):
        try:
            _with_retry(lambda c: load_daily(c, start=start, refresh=True), s)
        except Exception as e:  # noqa: BLE001
            failed.append(s)
            log.warning("prices %s: %s", s, e)
        if with_fundamentals:
            fetch_fundamentals(s)
        if i % 25 == 0:
            print(f"  {i}/{len(symbols)} done")
            time.sleep(1)
    (DATA / "fetch_failures.json").write_text(json.dumps(failed))
    bundle = PROJECT_ROOT / "data_bundle.zip"
    with zipfile.ZipFile(bundle, "w", zipfile.ZIP_DEFLATED) as z:
        for p in DATA.rglob("*"):
            if p.is_file():
                z.write(p, p.relative_to(DATA.parent))
    print(f"Failed: {failed or 'none'}")
    print(f"Bundle: {bundle} ({bundle.stat().st_size / 1e6:.1f} MB)")
    return bundle
