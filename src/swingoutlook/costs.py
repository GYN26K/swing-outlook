"""NSE equity delivery (CNC) round-trip charges, from config/costs_delivery.yaml."""
from __future__ import annotations

from dataclasses import dataclass

from swingoutlook.config import load

CRORE = 1e7


@dataclass(frozen=True)
class DeliveryCosts:
    brokerage: float
    stt: float
    exchange_txn: float
    sebi: float
    stamp: float
    gst: float
    dp: float

    @property
    def total(self) -> float:
        return self.brokerage + self.stt + self.exchange_txn + self.sebi + self.stamp + self.gst + self.dp


def round_trip(qty: int, buy_price: float, sell_price: float, cfg: dict | None = None) -> DeliveryCosts:
    if qty <= 0:
        raise ValueError("qty must be positive")
    c = cfg or load("costs_delivery.yaml")
    buy_val, sell_val = qty * buy_price, qty * sell_price
    turnover = buy_val + sell_val
    brokerage = turnover * c["brokerage_pct"] / 100
    exchange = turnover * c["exchange_txn_pct"] / 100
    sebi = turnover * c["sebi_inr_per_crore"] / CRORE
    return DeliveryCosts(
        brokerage=round(brokerage, 2),
        stt=round(buy_val * c["stt_buy_pct"] / 100 + sell_val * c["stt_sell_pct"] / 100, 2),
        exchange_txn=round(exchange, 2),
        sebi=round(sebi, 2),
        stamp=round(buy_val * c["stamp_buy_pct"] / 100, 2),
        gst=round((brokerage + exchange + sebi) * c["gst_pct"] / 100, 2),
        dp=round(c["dp_charge_inr"], 2),
    )


def round_trip_pct(notional: float, slippage_pct_per_side: float = 0.0, cfg: dict | None = None) -> float:
    """Round-trip cost as % of notional at a flat price, plus slippage on both sides."""
    price = 100.0
    qty = max(1, int(notional // price))
    return round_trip(qty, price, price, cfg).total / (qty * price) * 100 + 2 * slippage_pct_per_side
