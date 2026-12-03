from swingoutlook.costs import round_trip, round_trip_pct


def test_delivery_round_trip_matches_zerodha_rates():
    c = round_trip(100, 1000, 1000)  # Rs 1,00,000 each way
    assert c.brokerage == 0
    assert c.stt == 200.0            # 0.1% on buy and on sell
    assert c.stamp == 15.0           # 0.015% on buy
    assert c.exchange_txn == 6.14    # 0.00307% of Rs 2,00,000
    assert c.dp == 15.34
    assert 237 < c.total < 239


def test_pct_includes_slippage():
    base = round_trip_pct(100_000)
    assert abs(round_trip_pct(100_000, 0.05) - base - 0.10) < 1e-9
    assert 0.23 < base < 0.25
