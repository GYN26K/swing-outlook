from swingoutlook.fundamentals import score


def test_quality_company_scores_high():
    v = score({"trailingPE": 18, "returnOnEquity": 0.25, "debtToEquity": 10, "revenueGrowth": 0.18,
               "earningsGrowth": 0.22, "sector": "Technology"})
    assert v.score > 60 and v.coverage == 4 and not v.flags


def test_loss_maker_with_debt_is_flagged():
    v = score({"trailingPE": -5, "returnOnEquity": -0.1, "debtToEquity": 300, "revenueGrowth": -0.1,
               "sector": "Industrials"})
    assert v.score < -60
    assert "loss-making" in v.flags and any("high debt" in f for f in v.flags)


def test_bank_skips_debt_and_missing_data_is_reported():
    v = score({"trailingPE": 12, "debtToEquity": 900, "sector": "Financial Services"})
    assert v.coverage == 1 and not v.flags
    assert any("not scored" in r for r in v.reasons)
    assert any("not available" in r for r in v.reasons)


def test_nothing_available():
    v = score({})
    assert v.score is None and v.coverage == 0
