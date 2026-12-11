"""The backtest of B is the engine's backtest with the shorts removed, nothing else."""
import json

import numpy as np
import pandas as pd

from strats import analysis, report


def test_b_is_the_engine_without_shorts(planted):
    root, start, end = planted
    bt = analysis.run(start, end)
    eng = pd.read_parquet(root / "engine" / "reports_dir" / "backtest.parquet")
    m = eng[eng["strategy"] == "model"]
    assert bt["legs"]["B"]["net_eur"] == round(float(m.loc[m["side"] > 0, "net"].sum()), 0)
    assert bt["legs"]["A"]["net_eur"] == round(float(m["net"].sum()), 0)
    d = pd.read_csv(root / "reports" / "daily.csv")
    assert np.allclose(d["A"], d["B"] + d["A_short"], atol=0.02)
    assert bt["legs"]["B"]["mwh"] <= bt["legs"]["A"]["mwh"]
    al = eng[eng["strategy"] == "always_long"]
    assert bt["legs"]["always_long"]["net_eur"] == round(float(al["net"].sum()), 0)


def test_capped_and_paired_are_consistent(planted):
    root, start, end = planted
    bt = analysis.run(start, end)
    an = bt["anatomy"]
    assert an["quarter_hours"] > 0 and len(an["by_hour"]) == 24
    assert an["spikes_up"] >= 0 and an["spikes_down"] >= 0
    for k in ("B", "A", "always_long"):
        assert set(bt["capped"][k]) == {"200", "100"}
    p = bt["paired"]["B_vs_A"]
    assert 0 <= p["p_sharpe_higher"] <= 1 and p["sharpe_diff_ci90"][0] <= p["sharpe_diff_ci90"][1]
    same = analysis.paired(pd.Series(np.arange(30.0) % 7 - 3), pd.Series(np.arange(30.0) % 7 - 3))
    assert same["mean_diff_eur_per_day"] == 0.0


def test_report_renders(planted):
    root, start, end = planted
    analysis.run(start, end)
    body = report.run()
    text = (root / "README.md").read_text()
    assert "B: long-only" in body and "nan" not in body.lower()
    assert "Median" in text and "B: long-only" in text
    assert (root / "reports" / "pnl.png").stat().st_size > 10_000
    assert "Months" in (root / "reports" / "REPORT.md").read_text()
    json.loads((root / "reports" / "backtest.json").read_text())


def test_backtest_ends_the_day_before_b_goes_live(planted, monkeypatch):
    """No day traded live is simulated again; the chart continues each line with the live record."""
    from datetime import timedelta
    from strats import config
    root, start, end = planted
    live_start = end - timedelta(days=20)
    monkeypatch.setattr(config, "LIVE_START", live_start)
    bt = analysis.run(start, end)
    assert bt["test_period"]["to"] == str(live_start - timedelta(days=1)) and bt["live_start"] == str(live_start)
    d = pd.read_csv(root / "reports" / "daily.csv")
    assert d["day"].max() == str(live_start - timedelta(days=1))
    assert bt["anatomy"]["to"] == str(end)                 # the market description keeps every day
    led = pd.DataFrame({"day": [str(live_start + timedelta(days=i)) for i in range(8)], "late": False,
                        "net_b": 100.0, "net_a": 50.0, "net_always_long": -20.0})
    (root / "live").mkdir(exist_ok=True)
    led.to_csv(root / "live" / "ledger.csv", index=False)
    body = report.run()
    assert "up to the day before B's first live signal" in body and f"first live signal ({live_start})" in body
    assert (root / "reports" / "pnl.png").stat().st_size > 10_000
