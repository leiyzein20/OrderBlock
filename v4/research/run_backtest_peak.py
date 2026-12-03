"""Peak reversals with two-target management (prereg_v4.md Addendum D), same data and verdict rule as run_backtest.py.

Usage (from the repository root):  python3 -m v4.research.run_backtest_peak
Outputs: v4/research/reports/backtest_peak.json and backtest_peak.md"""
from __future__ import annotations

import json
import os

import numpy as np

from .run_backtest import DATA, MAX_R, OUT, drop_filler_days, fmt
from .xauval.data import load_bars
from .xauval.families2 import prep
from .xauval.families_peak import controls, families_peak, peak
from .xauval.families_scalp3 import SESSIONS, session_of
from .xauval.features import build
from .xauval.stats import boot_ci, summary, welch


def run_one(f, name, kind, mode, tp_r):
    res = {"family": name}
    per = {}
    for label, s in (("gross", 0.0), ("net", 0.30), ("stress", 0.75)):
        tr = peak(f, s, kind, mode, tp_r, name)
        per[label] = tr
        res[label] = summary(np.array([t["r"] for t in tr]))
    tr = per["net"]
    rs = np.array([t["r"] for t in tr])
    yr = np.array([f["year"][t["i"]] for t in tr])
    risk = np.array([t["risk"] for t in tr])
    usd = np.array([t["usd"] for t in tr])
    ses = np.array([session_of(int(f["nym"][t["i"]])) for t in tr])
    pl, mi = controls(f, tr, 0.30)
    res.update({
        "dev": summary(rs[yr < 2026]), "holdout": summary(rs[yr >= 2026]), "ci_net": boot_ci(rs),
        "placebo": summary(pl), "vs_placebo": welch(rs, pl), "mirror": summary(mi),
        "by_year": {int(y): summary(rs[yr == y]) for y in sorted(set(yr.tolist()))},
        "by_session": {k: summary(rs[ses == k]) for k in SESSIONS},
        "risk_usd_median": float(np.median(risk)), "fits_159_share": float((risk <= MAX_R).mean()),
        "fits_159": summary(rs[risk <= MAX_R]),
        "usd_001": float(usd.mean()), "usd_002": float(2 * usd.mean()), "usd_003": float(3 * usd.mean()),
        "mfe5_share": float(np.mean([t["mfe"] >= 5.0 for t in tr])),
        "mfe_median": float(np.median([t["mfe"] for t in tr])),
        "per_day": len(tr) / max(1, len(f["dkeys"])),
        "exits": {k: int(sum(1 for t in tr if t["reason"] == k))
                  for k in ("TP", "TP2", "TP1_BE", "BE", "SL", "PROTECT", "TIME", "END")},
    })
    n = res["net"].get("n", 0)
    g = lambda d, k, dflt: d.get(k, dflt) if d.get("n", 0) else dflt
    tpl = res["vs_placebo"]["t"]
    checks = {"n>=100": n >= 100, "dev>0": g(res["dev"], "meanR", -1) > 0, "holdout>0": g(res["holdout"], "meanR", -1) > 0,
              "stress>0": g(res["stress"], "meanR", -1) > 0, "beats_placebo_t>=2": bool(np.isfinite(tpl) and tpl >= 2.0),
              "mirror<0": g(res["mirror"], "meanR", 1) < 0}
    res["checks"] = checks
    res["verdict"] = "CANDIDATE" if all(checks.values()) else "RESEARCH"
    return res


def main():
    df = load_bars(DATA)
    df, _ = drop_filler_days(df)
    f = prep(df, build(df))
    results = []
    for name, (kind, mode, tp_r) in families_peak().items():
        r = run_one(f, name, kind, mode, tp_r)
        results.append(r)
        print(name, r["net"].get("n"), fmt(r["net"].get("meanR")), fmt(r["usd_001"], 2), fmt(r["mfe5_share"], 2),
              r["verdict"], flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "backtest_peak.json"), "w") as fh:
        json.dump({"meta": {"bars": int(len(df)), "first": str(df.index[0]), "last": str(df.index[-1])},
                   "results": results}, fh, indent=1, default=float)
    L = ["# Backtest — peak reversals with two-target management, XAU/USD M5 " + str(df.index[0])[:10] + " → "
         + str(df.index[-1])[:10], "",
         "Rules: prereg_v4.md Addendum D (frozen before these numbers were computed). M0 = one target; M1 = half at 1R, "
         "stop to entry, rest at 2R; M2 = M1 + take-profit-now after giving back half of a ≥ 0.5R open profit. "
         "$ per trade after a $0.30 spread; 0.01 lot = $1 per $1 move.", "",
         "| Row | n | per day | win | R gross | R net | $ 0.01 | $ 0.02 | $ 0.03 | moved ≥ $5 for you | R stress | dev | "
         "2026 | placebo | t | mirror | median stop $ | stops ≤ $4.78 | verdict |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        nt = r["net"]
        L.append("| " + " | ".join([r["family"], str(nt.get("n", 0)), fmt(r["per_day"], 2), fmt(nt.get("win"), 2),
                                     fmt(r["gross"].get("meanR")), fmt(nt.get("meanR")), fmt(r["usd_001"], 2),
                                     fmt(r["usd_002"], 2), fmt(r["usd_003"], 2), fmt(r["mfe5_share"], 2),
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
    L += ["", "## Exits and failed checks", ""]
    for r in results:
        bad = [k for k, v in r["checks"].items() if not v]
        L.append(f"* {r['family']}: exits {r['exits']} · failed: {', '.join(bad) if bad else 'none'} · "
                 f"by year " + ", ".join(f"{y} {fmt(v.get('meanR'))} ({v.get('n', 0)})" for y, v in r["by_year"].items()))
    with open(os.path.join(OUT, "backtest_peak.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
