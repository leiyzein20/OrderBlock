"""Scalping families (prereg_v4.md Addendum B) on the same data and controls as run_backtest.py.

Usage (from the repository root):  python3 -m v4.research.run_backtest_scalp
Outputs: v4/research/reports/backtest_scalp.json and backtest_scalp.md"""
from __future__ import annotations

import json
import os

import numpy as np

from .run_backtest import DATA, OUT, drop_filler_days, evaluate, fmt
from .xauval.data import load_bars
from .xauval.families2 import prep
from .xauval.families_scalp import families_scalp
from .xauval.features import build


def main():
    df = load_bars(DATA)
    df, _ = drop_filler_days(df)
    f = prep(df, build(df))
    results = []
    for name, gen in families_scalp(f).items():
        r = evaluate(f, name, gen)
        tr = gen(f, 0.30)
        r["hold_min_median"] = float(np.median([f["tmin"][t["exit_i"]] - f["tmin"][t["i"]] for t in tr])) if tr else float("nan")
        r["per_day"] = len(tr) / max(1, len(f["dkeys"]))
        results.append(r)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "backtest_scalp.json"), "w") as fh:
        json.dump({"meta": {"bars": int(len(df)), "first": str(df.index[0]), "last": str(df.index[-1])},
                   "results": results}, fh, indent=1, default=float)
    lines = ["# Backtest — scalping families, XAU/USD M5 " + str(df.index[0])[:10] + " → " + str(df.index[-1])[:10], "",
             "Rules: prereg_v4.md Addendum B. R = result ÷ risk incl. spread. Target 1.5R, time exit 60 minutes.", "",
             "| Family | n | per day | win | mean R gross | mean R net | mean R stress | dev | 2026 | placebo | t vs placebo | "
             "mirror | median risk $ | fits $159 | median minutes | verdict |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        g, nt, st = r["gross"], r["net"], r["stress"]
        lines.append("| " + " | ".join([r["family"], str(nt.get("n", 0)), fmt(r["per_day"], 2), fmt(nt.get("win"), 2),
                                          fmt(g.get("meanR")), fmt(nt.get("meanR")), fmt(st.get("meanR")),
                                          fmt(r["dev"].get("meanR")), fmt(r["holdout"].get("meanR")),
                                          fmt(r["placebo"].get("meanR")), fmt(r["vs_placebo"]["t"], 2),
                                          fmt(r["mirror"].get("meanR")), fmt(r["risk_usd_median"], 2),
                                          fmt(r["fits_159_share"], 2), fmt(r["hold_min_median"], 0), r["verdict"]]) + " |")
    lines += ["", "## By volatility regime (net mean R, n)", "", "| Family | FAST | NORMAL | SLOW |", "|---|---|---|---|"]
    for r in results:
        lines.append("| " + r["family"] + " | " + " | ".join(
            f"{fmt(r['regime'][k].get('meanR'))} ({r['regime'][k].get('n', 0)})" for k in ("FAST", "NORMAL", "SLOW")) + " |")
    lines += ["", "## By year (net mean R, n)", ""]
    for r in results:
        lines.append(f"* {r['family']}: " + ", ".join(f"{y} {fmt(v.get('meanR'))} ({v.get('n', 0)})"
                                                     for y, v in r["by_year"].items()))
    lines += ["", "## Checks failed", ""]
    for r in results:
        bad = [k for k, v in r["checks"].items() if not v]
        lines.append(f"* {r['family']}: " + (", ".join(bad) if bad else "none") + f" · exits {r['exits']} · "
                     f"stops ≤ $4.78 only: {fmt(r['fits_159'].get('meanR'))} ({r['fits_159'].get('n', 0)})")
    with open(os.path.join(OUT, "backtest_scalp.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
