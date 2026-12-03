import os
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

os.environ.setdefault("SWINGOUTLOOK_CONFIG_DIR", str(Path(__file__).resolve().parents[1] / "config"))


def synth(seed: int = 0, n: int = 800, drift: float = 0.0004, vol: float = 0.018) -> pd.DataFrame:
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(rng.normal(drift, vol, n)))
    o = c * np.exp(rng.normal(0, 0.004, n))
    h = np.maximum(o, c) * (1 + abs(rng.normal(0, 0.008, n)))
    lo = np.minimum(o, c) * (1 - abs(rng.normal(0, 0.008, n)))
    idx = pd.bdate_range("2018-01-01", periods=n)
    return pd.DataFrame({"open": o, "high": h, "low": lo, "close": c,
                         "volume": rng.integers(100_000, 1_000_000, n)}, index=idx)


@pytest.fixture
def daily():
    return synth(1)


@pytest.fixture
def index_daily():
    return synth(99, vol=0.01)
