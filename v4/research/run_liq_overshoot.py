"""Descriptive (not a rule test): when price first reaches a liquidity pool (Addendum H pools), how far past it does
it run, and how often does a candle close back inside soon after? Used to word the Scalper's stop-hunt warnings.

Usage (from the repository root):  python3 -m v4.research.run_liq_overshoot
Outputs: v4/research/reports/liq_overshoot.json and liq_overshoot.md"""
from __future__ import annotations

import json
import os

import numpy as np

from .run_backtest import DATA, OUT, drop_filler_days, fmt
from .xauval.data import load_bars
from .xauval.families2 import prep
from .xauval.families_liq import POOLS, orders
from .xauval.families_scalp3 import _ok_time
from .xauval.features import build

Q = (0.25, 0.50, 0.75, 0.90)


def touches(f, pool):
    """One row per pool: first candle that trades through the level, overshoot past it within 12 / 48 candles
    (in M5 ATR and $), and whether a candle closed back inside within 3 candles."""
    h, l, c, yr = f["h"], f["l"], f["c"], f["year"]
    n = len(h)
    out = []
    for a, e, d, lvl, atr in orders(f, pool):
        if np.isnan(atr) or atr <= 0 or (d == 1 and not c[a - 1] > lvl) or (d == -1 and not c[a - 1] < lvl):
            continue
        for j in range(a, e + 1):
            if not _ok_time(f, j):
                continue
            if (d == 1 and l[j] < lvl) or (d == -1 and h[j] > lvl):
                w12, w48 = slice(j, min(n, j + 12)), slice(j, min(n, j + 48))
                o12 = (lvl - l[w12].min()) if d == 1 else (h[w12].max() - lvl)
                o48 = (lvl - l[w48].min()) if d == 1 else (h[w48].max() - lvl)
                cw = c[j:min(n, j + 3)]
                back = bool((cw > lvl).any()) if d == 1 else bool((cw < lvl).any())
                out.append({"j": j, "dev": bool(yr[j] < 2026), "atr": float(atr), "o12": float(o12),
                            "o48": float(o48), "back": back})
                break
    return out


def stats(rows):
    if not rows:
        return {"n": 0}
    a = np.array([r["atr"] for r in rows])
    o12, o48 = np.array([r["o12"] for r in rows]), np.array([r["o48"] for r in rows])
    return {"n": len(rows), "atr_med": float(np.median(a)),
            "o12_atr": [float(np.quantile(o12 / a, q)) for q in Q], "o12_usd": [float(np.quantile(o12, q)) for q in Q],
            "o48_atr": [float(np.quantile(o48 / a, q)) for q in Q], "o48_usd": [float(np.quantile(o48, q)) for q in Q],
            "gt1atr_12": float(np.mean(o12 > a)), "back3": float(np.mean([r["back"] for r in rows]))}


def main():
    df = load_bars(DATA)
    df, _ = drop_filler_days(df)
    f = prep(df, build(df))
    res = {}
    for p in POOLS:
        t = touches(f, p)
        res[p] = {"all": stats(t), "dev": stats([r for r in t if r["dev"]]), "2026": stats([r for r in t if not r["dev"]])}
        print(p, res[p]["all"]["n"], res[p]["dev"].get("o12_atr"), flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "liq_overshoot.json"), "w") as fh:
        json.dump(res, fh, indent=1)
    names = {"PD": "previous-day low / high", "AS": "Asian range low / high", "EQ": "equal M15 lows / highs",
             "SW": "latest M15 swing low / high"}
    L = ["# How far price runs past a liquidity pool (descriptive, not a rule test)", "",
         "First time price trades through each Addendum H pool while it is live. Overshoot = furthest point past the "
         "pool within 12 candles (1 hour) and 48 candles (4 hours), as quantiles 25 / 50 / 75 / 90 %. \"Closed back\" = "
         "a candle closed back on the near side within 3 candles (15 minutes). dev = 2023-12 → 2025, 2026 = holdout.", "",
         "| Pool | sample | n | median M5 ATR $ | 1 h overshoot × ATR | 1 h overshoot $ | 4 h overshoot $ | "
         "ran > 1 ATR in 1 h | closed back in 15 min |", "|---|---|---|---|---|---|---|---|---|"]
    for p in POOLS:
        for k in ("all", "dev", "2026"):
            s = res[p][k]
            if not s["n"]:
                continue
            L.append(f"| {names[p]} | {k} | {s['n']} | {fmt(s['atr_med'], 2)} | "
                     + " / ".join(fmt(x, 2) for x in s["o12_atr"]) + " | "
                     + " / ".join(fmt(x, 2) for x in s["o12_usd"]) + " | "
                     + " / ".join(fmt(x, 2) for x in s["o48_usd"]) + f" | {fmt(s['gt1atr_12'], 2)} | "
                     f"{fmt(s['back3'], 2)} |")
    with open(os.path.join(OUT, "liq_overshoot.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
