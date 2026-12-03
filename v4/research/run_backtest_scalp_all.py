"""All-session scalps without the H4 / H1 gate (prereg_v4.md Addendum C), same data and controls as run_backtest.py.

Usage (from the repository root):  python3 -m v4.research.run_backtest_scalp_all
Outputs: v4/research/reports/backtest_scalp_all.json and backtest_scalp_all.md"""
from __future__ import annotations

import json
import os

import numpy as np

from .run_backtest import DATA, MAX_R, OUT, drop_filler_days, evaluate, fmt
from .xauval.data import load_bars
from .xauval.families2 import prep
from .xauval.families_scalp3 import SESSIONS, families_scalp3, session_of
from .xauval.features import build
from .xauval.stats import summary


def main():
    df = load_bars(DATA)
    df, _ = drop_filler_days(df)
    f = prep(df, build(df))
    results = []
    for name, gen in families_scalp3(f).items():
        r = evaluate(f, name, gen)
        tr = gen(f, 0.30)
        rs = np.array([t["r"] for t in tr])
        ses = np.array([session_of(int(f["nym"][t["i"]])) for t in tr])
        risk = np.array([t["risk"] for t in tr])
        r["by_session"] = {k: summary(rs[ses == k]) for k in SESSIONS}
        r["asia_fits"] = summary(rs[(ses == "ASIA") & (risk <= MAX_R)])
        r["usd_per_trade_001"] = float(np.mean([t["usd"] for t in tr])) if tr else float("nan")
        r["hold_min_median"] = float(np.median([f["tmin"][t["exit_i"]] - f["tmin"][t["i"]] for t in tr])) if tr else float("nan")
        r["per_day"] = len(tr) / max(1, len(f["dkeys"]))
        results.append(r)
        print(name, r["net"].get("n"), fmt(r["net"].get("meanR")), r["verdict"], flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "backtest_scalp_all.json"), "w") as fh:
        json.dump({"meta": {"bars": int(len(df)), "first": str(df.index[0]), "last": str(df.index[-1])},
                   "results": results}, fh, indent=1, default=float)
    L = ["# Backtest — all-session scalps without the H4/H1 gate, XAU/USD M5 " + str(df.index[0])[:10] + " → "
         + str(df.index[-1])[:10], "",
         "Rules: prereg_v4.md Addendum C (frozen before these numbers were computed). R = result ÷ risk incl. spread. "
         "$/trade = average result at 0.01 lot ($1 per $1 move) after a $0.30 spread.", "",
         "| Family | n | per day | win | mean R gross | mean R net | $/trade 0.01 | mean R stress | dev | 2026 | "
         "placebo | t vs placebo | mirror | median stop $ | stops ≤ $4.78 | median min | verdict |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        g, nt, st = r["gross"], r["net"], r["stress"]
        L.append("| " + " | ".join([r["family"], str(nt.get("n", 0)), fmt(r["per_day"], 2), fmt(nt.get("win"), 2),
                                     fmt(g.get("meanR")), fmt(nt.get("meanR")), fmt(r["usd_per_trade_001"], 2),
                                     fmt(st.get("meanR")), fmt(r["dev"].get("meanR")), fmt(r["holdout"].get("meanR")),
                                     fmt(r["placebo"].get("meanR")), fmt(r["vs_placebo"]["t"], 2),
                                     fmt(r["mirror"].get("meanR")), fmt(r["risk_usd_median"], 2),
                                     fmt(r["fits_159_share"], 2), fmt(r["hold_min_median"], 0), r["verdict"]]) + " |")
    L += ["", "## By session (net mean R, win rate, n) — New York clock; ASIA = 08:00–15:00 Philippine time", "",
          "| Family | ASIA | LONDON | NEW YORK | LATE | ASIA, stops ≤ $4.78 |", "|---|---|---|---|---|---|"]
    for r in results:
        cells = [f"{fmt(v.get('meanR'))} · {fmt(v.get('win'), 2)} ({v.get('n', 0)})"
                 for v in (r["by_session"][k] for k in SESSIONS)]
        a = r["asia_fits"]
        cells.append(f"{fmt(a.get('meanR'))} · {fmt(a.get('win'), 2)} ({a.get('n', 0)})")
        L.append("| " + r["family"] + " | " + " | ".join(cells) + " |")
    L += ["", "## By volatility regime (net mean R, n)", "", "| Family | FAST | NORMAL | SLOW |", "|---|---|---|---|"]
    for r in results:
        L.append("| " + r["family"] + " | " + " | ".join(
            f"{fmt(r['regime'][k].get('meanR'))} ({r['regime'][k].get('n', 0)})" for k in ("FAST", "NORMAL", "SLOW")) + " |")
    L += ["", "## By year (net mean R, n)", ""]
    for r in results:
        L.append(f"* {r['family']}: " + ", ".join(f"{y} {fmt(v.get('meanR'))} ({v.get('n', 0)})"
                                                for y, v in r["by_year"].items()))
    L += ["", "## Checks failed", ""]
    for r in results:
        bad = [k for k, v in r["checks"].items() if not v]
        L.append(f"* {r['family']}: " + (", ".join(bad) if bad else "none") + f" · exits {r['exits']} · "
                 f"stops ≤ $4.78 only: {fmt(r['fits_159'].get('meanR'))} ({r['fits_159'].get('n', 0)})")
    with open(os.path.join(OUT, "backtest_scalp_all.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
