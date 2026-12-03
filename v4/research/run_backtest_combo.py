"""The Scalper r8 defaults as one system (prereg_v4.md Addendum F), same data and verdict rule as run_backtest.py.

Usage (from the repository root):  python3 -m v4.research.run_backtest_combo
Outputs: v4/research/reports/backtest_combo.json and backtest_combo.md"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd

from .run_backtest import DATA, OUT, drop_filler_days, evaluate, fmt
from .xauval.data import load_bars
from .xauval.families2 import prep
from .xauval.families_mtf import COMBO, families_combo
from .xauval.families_scalp3 import SESSIONS, session_of
from .xauval.features import build
from .xauval.stats import summary


def money(f, tr):
    """$ at 0.01 lot (net of a $0.30 spread): per day / month, worst day / month, longest losing run, largest drop."""
    days = pd.Series(0.0, index=pd.Index(f["dkeys"]))
    for t in tr:
        days[f["gday"][t["exit_i"]]] += t["usd"]
    months = days.groupby(pd.Index([pd.Timestamp(k).strftime("%Y-%m") for k in days.index])).sum()
    eq = np.cumsum([t["usd"] for t in tr])
    dd = float((np.maximum.accumulate(np.r_[0.0, eq]) - np.r_[0.0, eq]).max()) if len(eq) else 0.0
    run = worst_run = 0
    for t in tr:
        run = run + 1 if t["usd"] < 0 else 0
        worst_run = max(worst_run, run)
    yrs = {}
    for t in tr:
        y = int(f["year"][t["i"]])
        yrs[y] = yrs.get(y, 0.0) + t["usd"]
    stop_days = 0
    per_day = {}
    for t in tr:
        k = f["gday"][t["exit_i"]]
        per_day[k] = per_day.get(k, 0) + (t["usd"] < 0)
    stop_days = sum(1 for v in per_day.values() if v >= 2)
    return {"total": float(eq[-1]) if len(eq) else 0.0, "per_day": float(days.mean()), "per_month": float(months.mean()),
            "worst_day": float(days.min()), "best_day": float(days.max()), "worst_month": float(months.min()),
            "best_month": float(months.max()), "months_up": int((months > 0).sum()), "months": int(len(months)),
            "days_traded": int(len(per_day)), "days": int(len(days)), "stop_days": int(stop_days),
            "worst_losing_run": int(worst_run), "max_drop": dd, "by_year": yrs,
            "by_month": {k: float(v) for k, v in months.items()}}


def main():
    df = load_bars(DATA)
    df, _ = drop_filler_days(df)
    f = prep(df, build(df))
    results = []
    for name, gen in families_combo().items():
        r = evaluate(f, name, gen)
        tr = gen(f, 0.30)
        rs = np.array([t["r"] for t in tr])
        ses = np.array([session_of(int(f["nym"][t["i"]])) for t in tr])
        why = np.array([t["why"] for t in tr])
        r["by_session"] = {k: summary(rs[ses == k]) for k in SESSIONS}
        r["by_base"] = {b: dict(summary(rs[why == b]), usd=float(sum(t["usd"] for t in tr if t["why"] == b)))
                        for b in COMBO}
        r["usd_001"] = float(np.mean([t["usd"] for t in tr]))
        r["money"] = money(f, tr)
        results.append(r)
        print(name, r["net"].get("n"), fmt(r["net"].get("meanR")), fmt(r["usd_001"], 2), r["verdict"], flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "backtest_combo.json"), "w") as fh:
        json.dump({"meta": {"bars": int(len(df)), "first": str(df.index[0]), "last": str(df.index[-1])},
                   "results": results}, fh, indent=1, default=float)
    L = ["# Backtest — the Scalper r8 defaults as one system, XAU/USD M5 " + str(df.index[0])[:10] + " → "
         + str(df.index[-1])[:10], "",
         "Rules: prereg_v4.md Addendum F (frozen before these numbers were computed). Stop-hunt + Breakout + Trend dip, "
         "Intraday filter (H1 + H4), confirmation candle, 2R target, 4-hour exit, one trade at a time; F_R8 also stops "
         "for the day after 2 losing trades. $ at 0.01 lot after a $0.30 spread (×2 at 0.02, ×3 at 0.03).", "",
         "| Row | n | win | R gross | R net | $ a trade | R stress | dev | 2026 | placebo | t | mirror | "
         "median stop $ | verdict |", "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        nt = r["net"]
        L.append("| " + " | ".join([r["family"], str(nt.get("n", 0)), fmt(nt.get("win"), 2),
                                     fmt(r["gross"].get("meanR")), fmt(nt.get("meanR")), fmt(r["usd_001"], 2),
                                     fmt(r["stress"].get("meanR")), fmt(r["dev"].get("meanR")),
                                     fmt(r["holdout"].get("meanR")), fmt(r["placebo"].get("meanR")),
                                     fmt(r["vs_placebo"]["t"], 2), fmt(r["mirror"].get("meanR")),
                                     fmt(r["risk_usd_median"], 2), r["verdict"]]) + " |")
    L += ["", "## Money at 0.01 lot (net of the spread)", "",
          "| Row | total 3 yrs | per day | per month | worst day | worst month | best month | months up | "
          "days with a trade | days stopped (2 losses) | longest losing run | largest drop from a peak |",
          "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        m = r["money"]
        L.append("| " + " | ".join([r["family"], fmt(m["total"], 2), fmt(m["per_day"], 2), fmt(m["per_month"], 2),
                                     fmt(m["worst_day"], 2), fmt(m["worst_month"], 2), fmt(m["best_month"], 2),
                                     f"{m['months_up']} of {m['months']}", f"{m['days_traded']} of {m['days']}",
                                     str(m["stop_days"]), str(m["worst_losing_run"]), fmt(m["max_drop"], 2)]) + " |")
    L += ["", "## By year ($ at 0.01 lot · net mean R · n)", ""]
    for r in results:
        L.append(f"* {r['family']}: " + ", ".join(
            f"{y} ${fmt(r['money']['by_year'].get(y, 0.0), 2)} · {fmt(v.get('meanR'))} ({v.get('n', 0)})"
            for y, v in r["by_year"].items()))
    L += ["", "## By setup (net mean R · win · n · $ total at 0.01)", ""]
    for r in results:
        L.append(f"* {r['family']}: " + ", ".join(
            f"{b} {fmt(v.get('meanR'))} · {fmt(v.get('win'), 2)} ({v.get('n', 0)}) · ${fmt(v['usd'], 2)}"
            for b, v in r["by_base"].items()))
    L += ["", "## By session (net mean R · win · n) — ASIA = 08:00–15:00 Philippine time", "",
          "| Row | ASIA | LONDON | NEW YORK | LATE |", "|---|---|---|---|---|"]
    for r in results:
        L.append("| " + r["family"] + " | " + " | ".join(
            f"{fmt(v.get('meanR'))} · {fmt(v.get('win'), 2)} ({v.get('n', 0)})"
            for v in (r["by_session"][k] for k in SESSIONS)) + " |")
    L += ["", "## Exits and failed checks", ""]
    for r in results:
        bad = [k for k, v in r["checks"].items() if not v]
        L.append(f"* {r['family']}: exits {r['exits']} · failed: {', '.join(bad) if bad else 'none'}")
    L += ["", "## $ by month at 0.01 lot (F_R8)", "", "| Month | $ |", "|---|---|"]
    L += [f"| {k} | {fmt(v, 2)} |" for k, v in results[0]["money"]["by_month"].items()]
    with open(os.path.join(OUT, "backtest_combo.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
