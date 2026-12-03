"""Addendum N (prereg_v4.md): the Scalper defaults and tick-volume rules on Kaggle XAUUSD 2010-2023, the years no
earlier rule was built or tested on.

Usage (from the repository root):  python3 -m v4.research.run_backtest_kaggle
Needs data/kaggle_m5_utc.csv, kaggle_m1_utc.csv and kaggle_m5_recent_utc.csv (tools/kaggle_merge.py).
Outputs: v4/research/reports/backtest_kaggle.json / .md"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd

from .run_backtest import DATA, OUT, drop_filler_days, evaluate, fmt
from .xauval.data import load_bars
from .xauval.families2 import prep
from .xauval.families_kaggle import FIRST_YEAR, K5, K5_RECENT, families_kaggle, tick_features
from .xauval.families_mtf import combo
from .xauval.families_scalp3 import SESSIONS, session_of
from .xauval.features import build
from .xauval.stats import summary

SPLIT, NEAR = 2017, 60
PART_A = ("N_SYS", "N_SYS_H4", "N_SWEEP", "N_BRK", "N_PULL")


def memo(gen):
    cache = {}

    def g(f, s=0.30):
        k = round(float(s), 4)
        if k not in cache:
            cache[k] = gen(f, s)
        return cache[k]
    return g


def freq(f, tr):
    keys = [k for k in f["dkeys"] if pd.Timestamp(k).year >= FIRST_YEAR]
    have = {f["gday"][t["i"]] for t in tr}
    flags = [k in have for k in keys]
    run = longest = 0
    for x in flags:
        run = 0 if x else run + 1
        longest = max(longest, run)
    return {"per_day": len(tr) / max(1, len(flags)), "days_share": float(np.mean(flags)), "longest_dry": int(longest)}


def data_check():
    """Not a test: N_SYS on the two feeds over the same dates (2023-12-12 -> 2025-09-12)."""
    lo, hi = np.datetime64("2023-12-12"), np.datetime64("2025-09-12")
    out = {}
    for nm, path in (("twelve_data", DATA), ("kaggle", K5_RECENT)):
        df, _ = drop_filler_days(load_bars(path))
        f = prep(df, build(df))
        tr = [t for t in combo(f, 0.30, 2, "N_SYS", ("H1", "H1")) if lo <= f["gday"][t["i"]] <= hi]
        rs = np.array([t["r"] for t in tr])
        usd = np.array([t["usd"] for t in tr])
        out[nm] = dict(summary(rs), usd_001=float(usd.mean()) if len(usd) else float("nan"),
                       usd_total=float(usd.sum()),
                       keys={(int(f["tmin"][t["i"]]), int(t["d"])) for t in tr})
    both = out["twelve_data"]["keys"] & out["kaggle"]["keys"]
    for v in out.values():
        v["n_keys"] = len(v.pop("keys"))
    out["same_entry_candle_and_side"] = len(both)
    return out


def main():
    df, dropped = drop_filler_days(load_bars(K5))
    f = prep(df, build(df))
    tick_features(f)
    results = []
    for name, gen in families_kaggle().items():
        g = memo(gen)
        r = evaluate(f, name, g, split=SPLIT, near_days=NEAR)
        tr = g(f, 0.30)
        rs = np.array([t["r"] for t in tr])
        usd = np.array([t["usd"] for t in tr])
        ses = np.array([session_of(int(f["nym"][t["i"]])) for t in tr])
        r["by_session"] = {k: summary(rs[ses == k]) for k in SESSIONS}
        r["usd_001"] = float(usd.mean()) if len(usd) else float("nan")
        r["usd_total"] = float(usd.sum())
        r["freq"] = freq(f, tr)
        results.append(r)
        print(name, r["net"].get("n"), fmt(r["net"].get("meanR")), fmt(r["dev"].get("meanR")),
              fmt(r["holdout"].get("meanR")), fmt(r["vs_placebo"]["t"], 2), r["verdict"], flush=True)
    dc = data_check()
    print("data check", {k: (v if not isinstance(v, dict) else {a: v.get(a) for a in ("n", "meanR", "win", "usd_001")})
                         for k, v in dc.items()}, flush=True)
    os.makedirs(OUT, exist_ok=True)
    meta = {"bars": int(len(df)), "first": str(df.index[0]), "last": str(df.index[-1]), "dropped_days": dropped,
            "split": SPLIT, "placebo_near_days": NEAR, "first_trade_year": FIRST_YEAR}
    with open(os.path.join(OUT, "backtest_kaggle.json"), "w") as fh:
        json.dump({"meta": meta, "results": results, "data_check": dc}, fh, indent=1, default=float)
    L = ["# Backtest — the default signals and tick-volume rules on 14 untouched years (Addendum N), XAUUSD M5 "
         "2010-01-04 → 2023-12-11 (Kaggle)", "",
         "Rules: prereg_v4.md Addendum N (frozen before these numbers were computed). Data: Kaggle dataset "
         "novandraanugrah/xauusd-gold-price-historical-data-2004-2024 (v11), broker 5-minute and 1-minute candles with "
         "tick volume; the broker is not named. No rule here was built or tested on these years before. Dev = "
         "2010–2016, holdout = 2017–2023. Placebo = the same clock minute on 20 random gold days within 60 gold days "
         "of the trade. $ at 0.01 lot after a $0.30 spread (×2 at 0.02, ×3 at 0.03). " + f"{len(df):,} bars, "
         f"{len(dropped)} short / holiday gold days dropped.", "",
         "| Row | n | per day | days with a signal | longest dry spell (days) | win | R gross | R net | $ a trade | "
         "$ total | R stress | 2010–16 | 2017–23 | placebo | t | mirror | median stop $ | verdict |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        nt, q = r["net"], r["freq"]
        L.append("| " + " | ".join([r["family"], str(nt.get("n", 0)), fmt(q["per_day"], 2), fmt(q["days_share"], 2),
                                     str(q["longest_dry"]), fmt(nt.get("win"), 2), fmt(r["gross"].get("meanR")),
                                     fmt(nt.get("meanR")), fmt(r["usd_001"], 2), fmt(r["usd_total"], 0),
                                     fmt(r["stress"].get("meanR")), fmt(r["dev"].get("meanR")),
                                     fmt(r["holdout"].get("meanR")), fmt(r["placebo"].get("meanR")),
                                     fmt(r["vs_placebo"]["t"], 2), fmt(r["mirror"].get("meanR")),
                                     fmt(r["risk_usd_median"], 2), r["verdict"]]) + " |")
    L += ["", "## Part A by year (net mean R, trades)", "",
          "| Row | " + " | ".join(str(y) for y in range(FIRST_YEAR, 2024)) + " |",
          "|---|" + "---|" * (2024 - FIRST_YEAR)]
    for r in results:
        if r["family"] in PART_A:
            L.append("| " + r["family"] + " | " + " | ".join(
                f"{fmt(r['by_year'].get(y, {}).get('meanR'), 2)} ({r['by_year'].get(y, {}).get('n', 0)})"
                for y in range(FIRST_YEAR, 2024)) + " |")
    L += ["", "## By session (net mean R · win · n) — ASIA = 08:00–15:00 Philippine time", "",
          "| Row | ASIA | LONDON | NEW YORK | LATE |", "|---|---|---|---|---|"]
    for r in results:
        L.append("| " + r["family"] + " | " + " | ".join(
            f"{fmt(v.get('meanR'))} · {fmt(v.get('win'), 2)} ({v.get('n', 0)})"
            for v in (r["by_session"][k] for k in SESSIONS)) + " |")
    L += ["", "## Data check (not a test): N_SYS on both feeds, 2023-12-12 → 2025-09-12", "",
          "| Feed | trades | win | R net | $ a trade | $ total |", "|---|---|---|---|---|---|"]
    for nm in ("twelve_data", "kaggle"):
        v = dc[nm]
        L.append(f"| {nm} | {v.get('n', 0)} | {fmt(v.get('win'), 2)} | {fmt(v.get('meanR'))} | "
                 f"{fmt(v.get('usd_001'), 2)} | {fmt(v.get('usd_total'), 0)} |")
    L += ["", f"Trades on the same entry candle and side in both feeds: {dc['same_entry_candle_and_side']}.", "",
          "## Exits and failed checks", ""]
    for r in results:
        bad = [k for k, v in r["checks"].items() if not v]
        L.append(f"* {r['family']}: exits {r['exits']} · failed: {', '.join(bad) if bad else 'none'}")
    with open(os.path.join(OUT, "backtest_kaggle.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
