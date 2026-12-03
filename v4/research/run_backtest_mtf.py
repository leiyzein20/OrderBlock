"""Multi-timeframe trend + confirmation candle (prereg_v4.md Addendum E), same data and verdict rule as run_backtest.py.

Usage (from the repository root):  python3 -m v4.research.run_backtest_mtf
Outputs: v4/research/reports/backtest_mtf.json and backtest_mtf.md"""
from __future__ import annotations

import json
import os

import numpy as np

from .run_backtest import DATA, OUT, drop_filler_days, evaluate, fmt
from .xauval.data import load_bars
from .xauval.families2 import prep
from .xauval.families_mtf import families_mtf
from .xauval.families_scalp3 import SESSIONS, session_of
from .xauval.features import build
from .xauval.stats import summary


def main():
    df = load_bars(DATA)
    df, _ = drop_filler_days(df)
    f = prep(df, build(df))
    results = []
    for name, gen in families_mtf().items():
        r = evaluate(f, name, gen)
        tr = gen(f, 0.30)
        rs = np.array([t["r"] for t in tr])
        ses = np.array([session_of(int(f["nym"][t["i"]])) for t in tr])
        usd = np.array([t["usd"] for t in tr])
        r["by_session"] = {k: summary(rs[ses == k]) for k in SESSIONS}
        r["usd_001"] = float(usd.mean()) if len(usd) else float("nan")
        r["per_day"] = len(tr) / max(1, len(f["dkeys"]))
        results.append(r)
        print(name, r["net"].get("n"), fmt(r["net"].get("meanR")), fmt(r["usd_001"], 2), r["verdict"], flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "backtest_mtf.json"), "w") as fh:
        json.dump({"meta": {"bars": int(len(df)), "first": str(df.index[0]), "last": str(df.index[-1])},
                   "results": results}, fh, indent=1, default=float)
    L = ["# Backtest — multi-timeframe trend + confirmation candle, XAU/USD M5 " + str(df.index[0])[:10] + " → "
         + str(df.index[-1])[:10], "",
         "Rules: prereg_v4.md Addendum E (frozen before these numbers were computed). S = M15 + H1 trend agree, 60-min "
         "exit; I = H1 + H4 trend agree, 240-min exit, 2R; _C = confirmation candle. $ per trade at 0.01 lot after a "
         "$0.30 spread ($1 per $1 move; ×2 at 0.02, ×3 at 0.03).", "",
         "| Row | n | per day | win | R gross | R net | $ 0.01 | R stress | dev | 2026 | placebo | t | mirror | "
         "median stop $ | stops ≤ $4.78 | verdict |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        nt = r["net"]
        L.append("| " + " | ".join([r["family"], str(nt.get("n", 0)), fmt(r["per_day"], 2), fmt(nt.get("win"), 2),
                                     fmt(r["gross"].get("meanR")), fmt(nt.get("meanR")), fmt(r["usd_001"], 2),
                                     fmt(r["stress"].get("meanR")), fmt(r["dev"].get("meanR")),
                                     fmt(r["holdout"].get("meanR")), fmt(r["placebo"].get("meanR")),
                                     fmt(r["vs_placebo"]["t"], 2), fmt(r["mirror"].get("meanR")),
                                     fmt(r["risk_usd_median"], 2), fmt(r["fits_159_share"], 2), r["verdict"]]) + " |")
    L += ["", "## By session (net mean R · win · n) — ASIA = 08:00–15:00 Philippine time", "",
          "| Row | ASIA | LONDON | NEW YORK | LATE |", "|---|---|---|---|---|"]
    for r in results:
        L.append("| " + r["family"] + " | " + " | ".join(
            f"{fmt(v.get('meanR'))} · {fmt(v.get('win'), 2)} ({v.get('n', 0)})"
            for v in (r["by_session"][k] for k in SESSIONS)) + " |")
    L += ["", "## Exits, failed checks, by year", ""]
    for r in results:
        bad = [k for k, v in r["checks"].items() if not v]
        L.append(f"* {r['family']}: exits {r['exits']} · failed: {', '.join(bad) if bad else 'none'} · "
                 + ", ".join(f"{y} {fmt(v.get('meanR'))} ({v.get('n', 0)})" for y, v in r["by_year"].items()))
    with open(os.path.join(OUT, "backtest_mtf.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
