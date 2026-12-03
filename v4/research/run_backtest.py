"""Run every pre-registered family (prereg_v4.md) on the Twelve Data XAU/USD M5 history and write the results.

Usage (from the repository root):  python3 -m v4.research.run_backtest
Outputs: v4/research/reports/backtest_results.json and backtest_results.md"""
from __future__ import annotations

import json
import os

import numpy as np

from .xauval import families as F1
from .xauval.data import load_bars
from .xauval.families2 import FAMILIES2, _trade, mirror, placebo, prep
from .xauval.features import build
from .xauval.stats import boot_ci, summary, welch

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "xauusd_m5_utc.csv")
OUT = os.path.join(HERE, "reports")
MAX_R = 159.34 * 0.03


def drop_filler_days(df):
    """Remove holiday / filler sessions: a gold day with fewer than 150 bars, or whose median bar range is below 25% of
    the median of the previous 20 days' medians (the feed prints flat bars on some holidays)."""
    rng = (df["high"] - df["low"]).groupby(df["gday"]).median()
    cnt = df.groupby("gday").size()
    base = rng.rolling(20, min_periods=5).median().shift(1)
    bad = cnt[cnt < 150].index.union(rng[(rng < 0.25 * base).fillna(False)].index)
    return df[~df["gday"].isin(bad)], sorted(str(x)[:10] for x in bad)


def sweep_trades(f, s, need_sweep=True):
    sigs = F1.sweep(f, need_sweep=need_sweep)
    out, busy = [], -1
    c = f["c"]
    for g in sigs:
        i = g["i"]
        if i <= busy:
            continue
        d = g["d"]
        entry = c[i] + s if d == 1 else c[i]
        sl = c[i] - g["sl"] if d == 1 else c[i] + g["sl"] + s
        t = _trade(f, i, d, entry, sl, g["tp_r"], int(f["tmin"][i] + g["max_bars"] * 5), s, False,
                   "SWEEP" if need_sweep else "SWEEP_NOSWEEP_B4", g["why"])
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


FAMS = {"SWEEP": lambda f, s: sweep_trades(f, s), "SWEEP_NOSWEEP_B4": lambda f, s: sweep_trades(f, s, False)}
FAMS.update(FAMILIES2)


def evaluate(f, name, gen, split=2026, near_days=None):
    """split: first holdout year (dev = years before it). near_days: placebo days drawn within that many gold days."""
    res = {"family": name}
    per_cost = {}
    for label, s in (("gross", 0.0), ("net", 0.30), ("stress", 0.75)):
        tr = gen(f, s)
        rs = np.array([t["r"] for t in tr])
        per_cost[label] = (tr, rs)
        res[label] = summary(rs)
    tr, rs = per_cost["net"]
    yr = np.array([f["year"][t["i"]] for t in tr]) if tr else np.array([])
    reg = np.array([f["reg"][t["i"]] for t in tr]) if tr else np.array([])
    risk = np.array([t["risk"] for t in tr]) if tr else np.array([])
    pl = placebo(f, tr, 0.30, near_days=near_days)
    mi = mirror(f, tr, 0.30)
    res.update({
        "dev": summary(rs[yr < split]) if len(rs) else {"n": 0},
        "holdout": summary(rs[yr >= split]) if len(rs) else {"n": 0},
        "ci_net": boot_ci(rs),
        "placebo": summary(pl),
        "vs_placebo": welch(rs, pl),
        "mirror": summary(mi),
        "by_year": {int(y): summary(rs[yr == y]) for y in sorted(set(yr.tolist()))},
        "regime": {"FAST": summary(rs[reg > 1.3]), "NORMAL": summary(rs[(reg >= 0.8) & (reg <= 1.3)]),
                   "SLOW": summary(rs[reg < 0.8])},
        "risk_usd_median": float(np.median(risk)) if len(risk) else float("nan"),
        "fits_159_share": float((risk <= MAX_R).mean()) if len(risk) else float("nan"),
        "fits_159": summary(rs[risk <= MAX_R]) if len(risk) else {"n": 0},
        "exits": {k: int(sum(1 for t in tr if t["reason"] == k)) for k in ("TP", "SL", "TIME", "END")},
    })
    n = res["net"].get("n", 0)
    dev_m = res["dev"].get("meanR", -1) if res["dev"].get("n", 0) else -1
    ho_m = res["holdout"].get("meanR", -1) if res["holdout"].get("n", 0) else -1
    st_m = res["stress"].get("meanR", -1) if res["stress"].get("n", 0) else -1
    tpl = res["vs_placebo"]["t"]
    mi_m = res["mirror"].get("meanR", 1) if res["mirror"].get("n", 0) else 1
    checks = {"n>=100": n >= 100, "dev>0": dev_m > 0, "holdout>0": ho_m > 0, "stress>0": st_m > 0,
              "beats_placebo_t>=2": bool(np.isfinite(tpl) and tpl >= 2.0), "mirror<0": mi_m < 0}
    res["checks"] = checks
    res["verdict"] = "CANDIDATE" if all(checks.values()) else "RESEARCH"
    return res


def fmt(x, p=3):
    return "—" if x is None or (isinstance(x, float) and not np.isfinite(x)) else (f"{x:.{p}f}" if isinstance(x, float) else str(x))


def main():
    df = load_bars(DATA)
    df, dropped = drop_filler_days(df)
    f = prep(df, build(df))
    results = [evaluate(f, name, gen) for name, gen in FAMS.items()]
    os.makedirs(OUT, exist_ok=True)
    meta = {"bars": int(len(df)), "first": str(df.index[0]), "last": str(df.index[-1]), "dropped_days": dropped}
    with open(os.path.join(OUT, "backtest_results.json"), "w") as fh:
        json.dump({"meta": meta, "results": results}, fh, indent=1, default=float)
    lines = ["# Backtest results — XAU/USD M5, " + meta["first"][:10] + " → " + meta["last"][:10],
             "", f"Bars {meta['bars']:,}; filler days dropped: {len(dropped)}. Rules: prereg_v4.md. R = result ÷ risk incl. spread.",
             "", "| Family | n | win | mean R gross | mean R net | mean R stress | dev | 2026 | placebo | t vs placebo | mirror | fits $159 | verdict |",
             "|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        g, nt, st = r["gross"], r["net"], r["stress"]
        lines.append("| " + " | ".join([r["family"], str(nt.get("n", 0)), fmt(nt.get("win"), 2), fmt(g.get("meanR")), fmt(nt.get("meanR")),
                                          fmt(st.get("meanR")), fmt(r["dev"].get("meanR")), fmt(r["holdout"].get("meanR")),
                                          fmt(r["placebo"].get("meanR")), fmt(r["vs_placebo"]["t"], 2), fmt(r["mirror"].get("meanR")),
                                          fmt(r["fits_159_share"], 2), r["verdict"]]) + " |")
    lines += ["", "## By volatility regime (net mean R, n)", "", "| Family | FAST | NORMAL | SLOW |", "|---|---|---|---|"]
    for r in results:
        cells = [f"{fmt(r['regime'][k].get('meanR'))} ({r['regime'][k].get('n', 0)})" for k in ("FAST", "NORMAL", "SLOW")]
        lines.append("| " + r["family"] + " | " + " | ".join(cells) + " |")
    lines += ["", "## By year (net mean R, n)", ""]
    for r in results:
        lines.append("* " + r["family"] + ": " + ", ".join(f"{y} {fmt(v.get('meanR'))} ({v.get('n', 0)})" for y, v in r["by_year"].items()))
    with open(os.path.join(OUT, "backtest_results.md"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
