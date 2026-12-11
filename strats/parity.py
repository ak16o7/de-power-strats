"""B against the backtest code, position by position.

For every signal of B from the last week: rebuild the engine's signal with the engine's
backtest functions on the data the signal recorded (dps.parity.recompute: month model refit
on its dataset revision, features on the signal's revision), set the shorts to zero and
compare with what was published. Any difference fails the run.
"""
from __future__ import annotations

import json
import logging
from datetime import date, timedelta
from pathlib import Path

import pandas as pd

from . import config, rule
from dps import config as dconf
from dps import parity as engine_parity
from dps.util import BERLIN, now

LOG = logging.getLogger(__name__)


def run(days: int = engine_parity.DAYS) -> dict:
    """Check B's signals of the last `days` delivery days; writes reports/parity.json."""
    today = now().tz_convert(BERLIN).date()
    lo = max(dconf.PARITY_START, today - timedelta(days=days - 1))
    models: dict = {}
    rows = []
    for js in sorted(Path(config.SIGNALS_DIR).glob("*.json")):
        meta = json.loads(js.read_text())
        day = date.fromisoformat(meta["delivery_day"])
        if day < lo:
            continue
        sig = pd.read_csv(js.with_suffix(".csv"))
        side_a, _, threshold = engine_parity.recompute({**meta["engine"], "delivery_day": meta["delivery_day"]}, models)
        side_b = rule.long_only(side_a)
        rows.append({"delivery_day": str(day), "engine_source": meta.get("engine_source"),
                     "engine_positions_differing": int((side_a != sig["side_engine"].to_numpy()).sum()),
                     "b_positions_differing": int((side_b != sig["side"].to_numpy()).sum()),
                     "threshold_live": meta["engine"]["threshold_eur_mwh"], "threshold_backtest": threshold})
        LOG.info("parity %s: B %d, engine %d positions differ", day, rows[-1]["b_positions_differing"],
                 rows[-1]["engine_positions_differing"])
    ok = all(r["b_positions_differing"] == 0 and r["engine_positions_differing"] == 0
             and r["threshold_live"] == r["threshold_backtest"] for r in rows)
    out = {"generated_at": now().isoformat(), "checked_from": str(lo), "signals": len(rows), "identical": ok,
           "rows": rows}
    rep = Path(config.REPORTS_DIR)
    rep.mkdir(parents=True, exist_ok=True)
    (rep / "parity.json").write_text(json.dumps(out, indent=1))
    return out
