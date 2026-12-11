"""Published text follows the numbers, in English number format."""
import pandas as pd

from strats import live, report


def test_english_number_format():
    assert report._fmt(152066.0, 0, True) == "+152,066"
    assert report._fmt(5.95, 2, True) == "+5.95"
    assert report._fmt(None) == "–"


def test_live_block_shows_b_without_its_best_day():
    ledger = pd.DataFrame({"day": ["2026-12-05", "2026-12-06", "2026-12-07"], "late": [False] * 3,
                           "generated_at": ["2026-12-04T10:24:00Z"] * 3, "qh_long": [1, 2, 95],
                           "mwh_b": [2.5, 5.0, 237.5], "net_b": [-100.0, 300.0, 207152.0],
                           "net_a": [-500.0, 300.0, 207152.0], "net_a_short": [-400.0, 0.0, 0.0],
                           "net_always_long": [10.0, 20.0, 207770.0], "net_b_cap200": [-100.0, 300.0, 5000.0],
                           "net_a_cap200": [-500.0, 300.0, 5000.0], "missing_exit_qh": [0, 0, 0],
                           "engine_source": ["published"] * 3})
    md = live.live_markdown(ledger, [])
    assert "3 days settled (2026-12-05 to 2026-12-07)." in md
    assert "B without its best day (2026-12-07, +207,152 €): +200 €." in md


def test_robustness_labels_come_from_the_code():
    assert report._rob_label("threshold_2", {"label": "feste Schwelle 2 €/MWh"}) == "fixed threshold 2 €/MWh"
    assert report._rob_label("seeds_B", {"label": "B, Seeds 5–9"}) == "B, seeds 5–9"
