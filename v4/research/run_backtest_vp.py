"""Volume-profile families (prereg_v4.md Addendum A) on the same data and controls as run_backtest.py.

Usage (from the repository root):  python3 -m v4.research.run_backtest_vp
Outputs: v4/research/reports/backtest_vp.json and backtest_vp.md"""
from __future__ import annotations

import json
import os

import numpy as np

from .run_backtest import DATA, OUT, drop_filler_days, evaluate, fmt
from .xauval.data import load_bars
from .xauval.families2 import prep
from .xauval.families_vp import families_vp
from .xauval.features import build


def main():
    df = load_bars(DATA)
    df, dropped = drop_filler_days(df)
    f = prep(df, build(df))
    fams = families_vp(f)
    results = []
    for name, gen in fams.items():
        r = evaluate(f, name, gen)
        tr = gen(f, 0.30)
        r["rr2_share"] = float(np.mean([t["tp_r"] >= 2.0 for t in tr])) if tr else float("nan")
        r["tp_r_median"] = float(np.median([t["tp_r"] for t in tr])) if tr else float("nan")
        results.append(r)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "backtest_vp.json"), "w") as fh:
        json.dump({"meta": {"bars": int(len(df)), "first": str(df.index[0]), "last": str(df.index[-1])},
                   "results": results}, fh, indent=1, default=float)
    lines = ["# Backtest — volume-profile families (time-at-price profile), XAU/USD M5 " + str(df.index[0])[:10] + " → "
             + str(df.index[-1])[:10], "", "Rules: prereg_v4.md Addendum A. R = result ÷ risk incl. spread.", "",
             "| Family | n | win | mean R gross | mean R net | mean R stress | dev | 2026 | placebo | t vs placebo | mirror | "
             "median risk $ | fits $159 | verdict |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        g, nt, st = r["gross"], r["net"], r["stress"]
        lines.append("| " + " | ".join([r["family"], str(nt.get("n", 0)), fmt(nt.get("win"), 2), fmt(g.get("meanR")),
                                          fmt(nt.get("meanR")), fmt(st.get("meanR")), fmt(r["dev"].get("meanR")),
                                          fmt(r["holdout"].get("meanR")), fmt(r["placebo"].get("meanR")),
                                          fmt(r["vs_placebo"]["t"], 2), fmt(r["mirror"].get("meanR")),
                                          fmt(r["risk_usd_median"], 2), fmt(r["fits_159_share"], 2), r["verdict"]]) + " |")
    lines += ["", "## By volatility regime (net mean R, n)", "", "| Family | FAST | NORMAL | SLOW |", "|---|---|---|---|"]
    for r in results:
        lines.append("| " + r["family"] + " | " + " | ".join(
            f"{fmt(r['regime'][k].get('meanR'))} ({r['regime'][k].get('n', 0)})" for k in ("FAST", "NORMAL", "SLOW")) + " |")
    lines += ["", "## Checks failed", ""]
    for r in results:
        bad = [k for k, v in r["checks"].items() if not v]
        lines.append(f"* {r['family']}: " + (", ".join(bad) if bad else "none") +
                     (f" · R:R ≥ 2 share {fmt(r['rr2_share'], 2)}, median target {fmt(r['tp_r_median'], 2)}R"
                      if r["family"] == "VP_80" else ""))
    with open(os.path.join(OUT, "backtest_vp.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
