"""Liquidity limit ("sniper") entries (prereg_v4.md Addendum H) and, with the argument `reclaim`, reclaim entries at
the same pools (Addendum I). Same data and verdict rule as run_backtest.py.

Usage (from the repository root):  python3 -m v4.research.run_backtest_liq [reclaim | small | rev | vol | news]
Outputs: v4/research/reports/backtest_liq.json / .md (or backtest_reclaim.json / .md)"""
from __future__ import annotations

import json
import os
import sys

import numpy as np

from .run_backtest import DATA, OUT, drop_filler_days, evaluate, fmt
from .xauval.data import load_bars
from .xauval.families2 import prep
from .xauval.families_scalp3 import SESSIONS, session_of
from .xauval.families_liq import families_liq, families_reclaim
from .xauval.families_mtf import families_small
from .xauval.families_rev import families_rev
from .xauval.families_vol import families_vol
from .xauval.families_news import families_news
from .xauval.features import build
from .xauval.stats import summary


def freq(f, tr):
    have = {f["gday"][t["i"]] for t in tr}
    flags = [k in have for k in f["dkeys"]]
    run = longest = 0
    for x in flags:
        run = 0 if x else run + 1
        longest = max(longest, run)
    return {"per_day": len(tr) / max(1, len(flags)), "days_share": float(np.mean(flags)), "longest_dry": int(longest)}


def main():
    tag = sys.argv[1] if len(sys.argv) > 1 else "liq"
    rc = tag != "liq"
    df = load_bars(DATA)
    df, _ = drop_filler_days(df)
    f = prep(df, build(df))
    results = []
    for name, gen in {"liq": families_liq, "reclaim": families_reclaim, "small": families_small, "rev": families_rev, "vol": families_vol, "news": families_news}[tag]().items():
        r = evaluate(f, name, gen)
        tr = gen(f, 0.30)
        rs = np.array([t["r"] for t in tr])
        ses = np.array([session_of(int(f["nym"][t["i"]])) for t in tr])
        usd = np.array([t["usd"] for t in tr])
        risk = np.array([t["risk"] for t in tr])
        r["by_session"] = {k: summary(rs[ses == k]) for k in SESSIONS}
        r["usd_001"] = float(usd.mean()) if len(usd) else float("nan")
        r["usd_total"] = float(usd.sum())
        r["small_stop"] = dict(summary(rs[risk <= 4.78]), usd=float(usd[risk <= 4.78].mean()) if (risk <= 4.78).any()
                               else float("nan"))
        r["freq"] = freq(f, tr)
        h_, l_ = f["h"], f["l"]
        same = [t for t in tr if t["exit_i"] == t["i"]]
        casc = []
        for t in (() if rc else tr):
            j, d, P, a = t["i"], t["d"], t["lim"], t["atrv"]
            w = slice(j, min(len(h_), j + 13))
            casc.append(bool((l_[w].min() <= P - 0.30 - a) if d == 1 else (h_[w].max() + 0.30 >= P + 0.30 + a)))
        r["stop_on_fill"] = float("nan") if rc else len(same) / max(1, len(tr))
        r["cascade"] = float(np.mean(casc)) if casc else float("nan")
        results.append(r)
        print(name, r["net"].get("n"), fmt(r["net"].get("meanR")), fmt(r["usd_001"], 2), fmt(r["freq"]["per_day"], 2),
              r["freq"]["longest_dry"], r["verdict"], flush=True)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, f"backtest_{tag}.json"), "w") as fh:
        json.dump({"meta": {"bars": int(len(df)), "first": str(df.index[0]), "last": str(df.index[-1])},
                   "results": results}, fh, indent=1, default=float)
    L = ["# Backtest — " + {"liq": "liquidity limit (\"sniper\") entries", "reclaim": "reclaim entries at liquidity pools",
                            "small": "affordable stops and a $5 target (Addendum J)",
                            "rev": "bait reversal at a recent low / high (Addendum K)",
                            "vol": "volume rules with GLD exchange volume (Addendum L)",
                            "news": "US news times and intraday momentum (Addendum M)"}[tag]
         + ", XAU/USD M5 "
         + str(df.index[0])[:10] + " → " + str(df.index[-1])[:10], "",
         ("Rules: prereg_v4.md Addendum M (frozen before these numbers were computed). News = US jobs report, CPI, "
          "PPI, GDP, PCE, retail sales (FRED / ALFRED release calendar) and FOMC statements (Federal Reserve calendar). "
          "Intraday momentum = the day's direction so far, traded in the last half hour before the COMEX close (13:00–"
          "13:30 New York = 01:00–01:30 Philippine time in US summer, 02:00–02:30 in winter)." if tag == "news" else
          "Rules: prereg_v4.md Addendum L (frozen before these numbers were computed). Volume = GLD (SPDR Gold Shares) "
          "regular-hours exchange volume matched to the XAU/USD candle with the same open time, so volume conditions can "
          "only be true 09:30–16:00 New York (22:30–05:00 Philippine time, an hour earlier in US summer). RVt = volume "
          "÷ its average at the same clock time over the previous 20 sessions; delta from GLD 1-minute bars. 15 rows "
          "tested, so one CANDIDATE by luck is possible." if tag == "vol" else
          "Rules: prereg_v4.md Addendum K (frozen before these numbers were computed). Engulfing or hammer closing back "
          "above (below) the 4-hour low (high) after a dip below (above) the M5 20 EMA; entry at that close, stop under "
          "the bait extreme." if tag == "rev" else
          "Rules: prereg_v4.md Addendum J (frozen before these numbers were computed). The Scalper r10 default system "
          "with stops capped or fixed at $4.78 / $3.19 and a $5 target." if tag == "small" else
          "Rules: prereg_v4.md Addendum I (frozen before these numbers were computed). Market entry when a candle "
          "closes back inside a liquidity pool within 3 candles of trading through it; stops and targets as written there."
          if rc else "Rules: prereg_v4.md Addendum H (frozen before these numbers were computed). Limit orders just "
          "beyond a liquidity pool; fills, stops and targets as written there.") + " $ at 0.01 lot after a $0.30 "
         "spread (×2 at 0.02, ×3 at 0.03). \"Days with a signal\" = share of gold days with at least one trade; "
         "\"longest dry spell\" = the longest run of gold days with none.", "",
         "| Row | n | per day | days with a signal | longest dry spell (days) | win | R gross | R net | $ a trade | "
         "R stress | dev | 2026 | placebo | t | mirror | median stop $ | stops ≤ $4.78: R net · $ | stopped on the fill "
         "candle | ran > 1 ATR past the limit | verdict |",
         "|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in results:
        nt, q, sm = r["net"], r["freq"], r["small_stop"]
        L.append("| " + " | ".join([r["family"], str(nt.get("n", 0)), fmt(q["per_day"], 2), fmt(q["days_share"], 2),
                                     str(q["longest_dry"]), fmt(nt.get("win"), 2), fmt(r["gross"].get("meanR")),
                                     fmt(nt.get("meanR")), fmt(r["usd_001"], 2), fmt(r["stress"].get("meanR")),
                                     fmt(r["dev"].get("meanR")), fmt(r["holdout"].get("meanR")),
                                     fmt(r["placebo"].get("meanR")), fmt(r["vs_placebo"]["t"], 2),
                                     fmt(r["mirror"].get("meanR")), fmt(r["risk_usd_median"], 2),
                                     f"{fmt(sm.get('meanR'))} · {fmt(sm.get('usd'), 2)} ({sm.get('n', 0)})",
                                     fmt(r["stop_on_fill"], 2), fmt(r["cascade"], 2), r["verdict"]]) + " |")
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
    with open(os.path.join(OUT, f"backtest_{tag}.md"), "w") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
