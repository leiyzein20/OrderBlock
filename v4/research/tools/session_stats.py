#!/usr/bin/env python3
"""Descriptive session statistics for XAUUSD (not a trading test): how gold moved in the Asia, London, London/NY
overlap and late-NY blocks of the Philippine clock, whether a block's direction repeats the next day, what Mondays
did after a strong Friday, and whether tick volume rose BEFORE big 5-minute moves.

Blocks (fixed Philippine time, as the Sessions table): open 07-08, Asia 08-16, London 16-21, overlap 21-01,
NY late 01-05. Data: Kaggle 2010-01-01 -> 2023-12-11 (with tick volume) and Twelve Data 2023-12-12 -> latest.

Usage: python3 tools/session_stats.py data/kaggle_m5_utc.csv data/xauusd_m5_utc_latest.csv > reports/session_stats.md
"""
from __future__ import annotations

import sys

import numpy as np
import pandas as pd

BLOCKS = [("Asia 08-16", 0, 8), ("London 16-21", 8, 13), ("Overlap 21-01", 13, 17), ("NY late 01-05", 17, 21)]


def load(path, lo=None, hi=None):
    d = pd.read_csv(path)
    d.index = pd.to_datetime(d["time_utc"], utc=True)
    d = d.drop(columns="time_utc").sort_index()
    if lo:
        d = d[d.index >= lo]
    if hi:
        d = d[d.index < hi]
    return d


def blocks(d):
    """One row per Philippine trading day (07:00 PHT -> 06:00 PHT): % change and $ range of each block."""
    day = (d.index + pd.Timedelta(hours=1)).normalize()           # 23:00 UTC = 07:00 PHT starts the PHT day
    h = d.index.hour
    rows = {}
    for name, a, b in BLOCKS:
        m = (h >= a) & (h < b)
        g = d[m].groupby(day[m])
        x = pd.DataFrame({"o": g["open"].first(), "c": g["close"].last(), "hi": g["high"].max(), "lo": g["low"].min(),
                          "n": g.size()})
        x = x[x["n"] >= 0.75 * (b - a) * 12]
        rows[name] = 100 * (x["c"] / x["o"] - 1)
    out = pd.DataFrame(rows)
    full = d.groupby(day).agg(o=("open", "first"), c=("close", "last"), hi=("high", "max"), lo=("low", "min"))
    out["day %"] = 100 * (full["c"] / full["o"] - 1)
    out["close"] = full["c"]
    out["dow"] = out.index.dayofweek
    return out.dropna(subset=[b[0] for b in BLOCKS])


def table(rows, title):
    print(f"\n### {title}\n")
    print("| Period | days | " + " | ".join(f"{b[0]}: avg % · up days" for b in BLOCKS) + " |")
    print("|---|---|" + "---|" * len(BLOCKS))
    for label, x in rows:
        cells = [f"{x[b[0]].mean():+.3f} · {100 * (x[b[0]] > 0).mean():.0f}%" for b in BLOCKS]
        print(f"| {label} | {len(x)} | " + " | ".join(cells) + " |")


def persistence(x, label):
    nxt = x.shift(-1)
    gap = (x.index.to_series().shift(-1) - x.index.to_series()).dt.days
    ok = gap.le(4)                                                 # next trading day (Friday -> Monday = 3)
    cells = []
    for b, *_ in BLOCKS:
        a, c = x.loc[ok, b], nxt.loc[ok, b]
        same = ((a > 0) == (c > 0)).mean()
        cells.append(f"{np.corrcoef(a, c)[0, 1]:+.2f} · {100 * same:.0f}%")
    a, c = x.loc[ok, "Overlap 21-01"], nxt.loc[ok, "Asia 08-16"]
    cross = f"{np.corrcoef(a, c)[0, 1]:+.2f}"
    pat = ok & (x["Asia 08-16"] < 0) & (x["Overlap 21-01"] > 0)
    rep = ((nxt.loc[pat, "Asia 08-16"] < 0) & (nxt.loc[pat, "Overlap 21-01"] > 0)).mean()
    print(f"| {label} | {int(ok.sum())} | " + " | ".join(cells) + f" | {cross} | {int(pat.sum())} · {100 * rep:.0f}% |")


def monday_after(x, d, label, thr=1.0):
    nxt = x.shift(-1)
    gap = (x.index.to_series().shift(-1) - x.index.to_series()).dt.days
    fri = (x["dow"] == 4) & gap.eq(3)
    for name, cond in ((f"Fridays with the overlap up ≥ {thr}%", fri & (x["Overlap 21-01"] >= thr)),
                       ("all Fridays", fri)):
        m = nxt.loc[cond]
        cells = [f"{m[b[0]].mean():+.3f} · {100 * (m[b[0]] > 0).mean():.0f}%" for b in BLOCKS]
        print(f"| {label}: {name} | {int(cond.sum())} | " + " | ".join(cells) +
              f" | {m['day %'].mean():+.3f} · {100 * (m['day %'] > 0).mean():.0f}% |")


def reach(x, d, label, pct):
    """Share of Mondays whose high (low) got pct % above (below) the Friday close, by the end of each block."""
    day = (d.index + pd.Timedelta(hours=1)).normalize()
    gap = (x.index.to_series().shift(-1) - x.index.to_series()).dt.days
    fridays = x.index[(x["dow"] == 4) & gap.eq(3)]
    up, dn, n = {b[0]: 0 for b in BLOCKS}, {b[0]: 0 for b in BLOCKS}, 0
    for f in fridays:
        mon = f + pd.Timedelta(days=3)
        seg = d[day == mon]
        if len(seg) < 200:
            continue
        n += 1
        ref = x.loc[f, "close"]
        for b, a, e in BLOCKS:
            s = seg[(seg.index.hour < e) | (seg.index.hour == 23)]
            up[b] += s["high"].max() >= ref * (1 + pct / 100)
            dn[b] += s["low"].min() <= ref * (1 - pct / 100)
    print(f"| {label} | {n} | " + " | ".join(f"{100 * up[b[0]] / n:.0f}% · {100 * dn[b[0]] / n:.0f}%" for b in BLOCKS) + " |")


def volume_before_spikes(d):
    """Kaggle tick volume: was volume high in the candle BEFORE a big 5-minute candle? And after a volume surge, which
    way did the next hour go?"""
    v = d["volume"].astype(float)
    ny = d.index.tz_convert("America/New_York")
    slot = ny.hour * 60 + ny.minute
    base = v.groupby(slot).transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
    rv = (v / base).to_numpy()
    o, c, h, l = (d[k].to_numpy(float) for k in ("open", "close", "high", "low"))
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(abs(h - pc), abs(l - pc)))
    atr = pd.Series(tr).ewm(alpha=1 / 14, adjust=False).mean().shift(1).to_numpy()
    body = np.abs(c - o)
    big = np.flatnonzero((body >= 3 * atr) & np.isfinite(rv))
    big = big[big >= 2]
    prev = rv[big - 1]
    prev = prev[np.isfinite(prev)]
    allr = rv[np.isfinite(rv)]
    print(f"* Big 5-minute candles (body ≥ 3 × ATR): {len(big):,}. Relative volume of the candle BEFORE: median "
          f"{np.median(prev):.2f} (all candles: {np.median(allr):.2f}); {100 * (prev >= 2).mean():.0f}% had ≥ 2× normal "
          f"volume before (all candles: {100 * (allr >= 2).mean():.0f}%). The big candle itself: median "
          f"{np.nanmedian(rv[big]):.2f}× normal.")
    sur = np.flatnonzero((rv >= 3) & (np.arange(len(rv)) < len(rv) - 12))
    fwd = c[sur + 12] - c[sur]
    same = np.sign(fwd) == np.sign(c[sur] - o[sur])
    quiet = np.flatnonzero((rv < 1) & (np.arange(len(rv)) < len(rv) - 12))
    print(f"* 5-minute candles with ≥ 3× normal volume: {len(sur):,}. The next hour went up {100 * (fwd > 0).mean():.0f}% "
          f"/ down {100 * (fwd < 0).mean():.0f}% of the time; in the surge candle's direction {100 * same.mean():.0f}%. "
          f"Average size of the next hour's move: ${np.mean(np.abs(fwd)):.2f} vs ${np.mean(np.abs(c[quiet + 12] - c[quiet])):.2f} "
          f"after a quiet candle (< 1× normal).")


def main():
    k = load(sys.argv[1], "2010-01-01", "2023-12-12")
    t = load(sys.argv[2], "2023-12-12")
    xk, xt = blocks(k), blocks(t)
    last = xt.index.max()
    print(f"# Gold session statistics (descriptive), 2010-01 → {last.date()}\n")
    print("Not a trading test and not a forecast. Philippine clock (UTC+8). % = close of the block ÷ open − 1. "
          "Data: Kaggle XAUUSD M5 2010–2023, Twelve Data XAU/USD M5 2023-12-12 → latest.")
    table([("2010–2016", xk[xk.index.year <= 2016]), ("2017–2023", xk[xk.index.year >= 2017]),
           ("Dec 2023 – Dec 2026", xt), ("last 6 months", xt[xt.index > last - pd.Timedelta(days=183)]),
           ("last 3 months", xt[xt.index > last - pd.Timedelta(days=92)])], "1. Average move and share of up days per block")
    print("\n### 2. Does a block's direction repeat the next trading day?\n")
    print("Cells: correlation with the same block the next day · share of days with the same direction (50% = coin flip). "
          "Last two columns: overlap today vs Asia tomorrow (correlation), and days with Asia down + overlap up → share "
          "where the next day did the same.\n")
    print("| Period | day pairs | " + " | ".join(b[0] for b in BLOCKS) + " | overlap → next Asia | Asia↓ overlap↑ repeats |")
    print("|---|---|" + "---|" * (len(BLOCKS) + 2))
    persistence(xk, "2010–2023")
    persistence(xt, "Dec 2023 – Dec 2026")
    print("\n### 3. The Monday after a Friday (avg % · up days)\n")
    print("| Case | n | " + " | ".join(b[0] for b in BLOCKS) + " | whole Monday |")
    print("|---|---|" + "---|" * (len(BLOCKS) + 1))
    monday_after(xk, k, "2010–2023")
    monday_after(xt, t, "Dec 2023 – Dec 2026")
    for pct in (0.9, 2.0):
        print(f"\n### 4. Mondays that got {pct}% above · below the Friday close by the end of each block\n")
        print("| Period | Mondays | " + " | ".join(b[0] for b in BLOCKS) + " |")
        print("|---|---|" + "---|" * len(BLOCKS))
        reach(xk, k, "2010–2023", pct)
        reach(xt, t, "Dec 2023 – Dec 2026", pct)
        tt = t[t.index >= last - pd.Timedelta(days=365)]
        reach(blocks(tt), tt, "last 12 months", pct)
    print("\n### 5. Did tick volume rise BEFORE big moves? (Kaggle tick volume, 2010–2023)\n")
    volume_before_spikes(k)


if __name__ == "__main__":
    main()
