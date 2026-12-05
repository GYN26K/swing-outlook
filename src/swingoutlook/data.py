"""Daily price history from Yahoo Finance (yfinance), cached as CSV under data/cache/.

Yahoo is unofficial and delayed; fine for daily research, not for live trading. Prices are
split- and dividend-adjusted (auto_adjust=True) so multi-year returns are comparable.
"""
from __future__ import annotations

import logging
import os
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from swingoutlook.config import PROJECT_ROOT

log = logging.getLogger(__name__)
CACHE = Path(os.environ.get("SWINGOUTLOOK_CACHE", PROJECT_ROOT / "data" / "cache")) / "daily"
INDEX = {"NIFTY50": "^NSEI", "BANKNIFTY": "^NSEBANK", "INDIAVIX": "^INDIAVIX", "NIFTYMIDCAP": "^NSEMDCP50",
         "NIFTYIT": "^CNXIT", "NIFTYAUTO": "^CNXAUTO", "NIFTYPHARMA": "^CNXPHARMA", "NIFTYFMCG": "^CNXFMCG",
         "NIFTYMETAL": "^CNXMETAL", "NIFTYREALTY": "^CNXREALTY", "NIFTYENERGY": "^CNXENERGY",
         "NIFTYPSUBANK": "^CNXPSUBANK", "NIFTYINFRA": "^CNXINFRA", "NIFTYMEDIA": "^CNXMEDIA"}
# Old NSE symbols people still type, mapped to the current ones (NSE circulars).
ALIASES = {"TATAMOTORS": "TMPV", "LTIM": "LTM", "MCDOWELL-N": "UNITDSPR"}


def canonical(symbol: str) -> str:
    s = symbol.upper().strip().removesuffix(".NS")
    return ALIASES.get(s, s)


def to_yahoo(symbol: str) -> str:
    s = symbol.upper().strip()
    if s.endswith(".NS"):
        s = canonical(s) + ".NS"
    else:
        s = ALIASES.get(s, s)
    if s in INDEX:
        return INDEX[s]
    if s.endswith(".NS") or s.endswith(".BO") or s.startswith("^"):
        return s
    return f"{s}.NS"


def from_yfinance(raw: pd.DataFrame) -> pd.DataFrame:
    if raw is None or raw.empty:
        return pd.DataFrame(columns=["open", "high", "low", "close", "volume"])
    df = raw.copy()
    if isinstance(df.columns, pd.MultiIndex):
        df.columns = df.columns.get_level_values(0)
    df = df.rename(columns=str.lower)[["open", "high", "low", "close", "volume"]]
    df.index = pd.to_datetime(df.index).tz_localize(None).normalize()
    df.index.name = "date"
    df = df.dropna(subset=["open", "high", "low", "close"])
    df = df[(df["close"] > 0) & (df["high"] >= df["low"])]
    return df[~df.index.duplicated(keep="last")].sort_index()


def load_daily(symbol: str, start: str = "2010-01-01", refresh: bool = False,
               cache_dir: Path | None = None) -> pd.DataFrame:
    """Daily OHLCV indexed by date. Uses the CSV cache when it is from today unless refresh=True."""
    cache_dir = cache_dir or CACHE
    path = cache_dir / f"{symbol.upper().replace('^', '_')}.csv"
    if path.exists() and not refresh:
        modified = date.fromtimestamp(path.stat().st_mtime)
        if modified >= date.today():
            df = pd.read_csv(path, index_col="date", parse_dates=True)
            return df[df.index >= pd.Timestamp(start)]
    import yfinance as yf

    try:
        raw = yf.download(to_yahoo(symbol), start=start, end=(date.today() + timedelta(days=1)).isoformat(),
                          interval="1d", auto_adjust=True, progress=False, threads=False)
        df = from_yfinance(raw)
    except Exception as e:  # noqa: BLE001
        log.warning("download failed for %s: %s", symbol, e)
        df = pd.DataFrame()
    if df.empty and path.exists():
        log.warning("using cached prices for %s from %s", symbol, date.fromtimestamp(path.stat().st_mtime))
        df = pd.read_csv(path, index_col="date", parse_dates=True)
        return df[df.index >= pd.Timestamp(start)]
    if df.empty:
        raise ValueError(f"No daily data for {symbol} ({to_yahoo(symbol)}). Check the NSE symbol.")
    cache_dir.mkdir(parents=True, exist_ok=True)
    df.to_csv(path)
    return df


def load_cached(symbol: str, cache_dir: Path | None = None) -> pd.DataFrame:
    """Daily OHLCV from the cache only (no network), whatever its age."""
    path = (cache_dir or CACHE) / f"{canonical(symbol).replace('^', '_')}.csv"
    if not path.exists():
        raise FileNotFoundError(f"{symbol} not in cache ({path}); run `swingoutlook fetch` first")
    return pd.read_csv(path, index_col="date", parse_dates=True)
