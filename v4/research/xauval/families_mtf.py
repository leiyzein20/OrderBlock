"""Multi-timeframe trend + confirmation candle (rules frozen in prereg_v4.md, Addendum E).

Raw base signals (PULL, DIP, SWEEP, BRK) are filtered by the M15 + H1 trend (scalp, 60-minute exit) or the H1 + H4
trend (intraday, 240-minute exit, 2R), optionally after a confirmation candle. Trend = EMA20 vs EMA50 of the last
CLOSED candle of that timeframe."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import ema, htf_on_m5, resample
from .families2 import SPREAD, _trade
from .families_scalp3 import _breaks, _ema_trend, _ind, _m15_swings, _ok_time
from .families_vp import _stops


def _htf_trends(f):
    if "mtf" in f:
        return f["mtf"]
    df = f["df"]
    out = {}
    for name, rule, mins in (("M15", "15min", 15), ("H1", "1h", 60), ("H4", "4h", 240)):
        x = resample(df, rule)
        c = x["close"].to_numpy()
        t = np.sign(ema(c, 20) - ema(c, 50))
        out[name] = htf_on_m5(df, x, t, mins)
    f["mtf"] = out
    return out


# ---------------------------------------------------------------- raw base signals: (j, d, stop reference)
def pull_raw(f):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    e20, _ = _ind(f)
    for j in range(2, len(c)):
        d = _ema_trend(f, j)
        if d == 1 and l[j] <= e20[j] < c[j] and c[j] > o[j]:
            yield j, 1, l[j - 2:j + 1].min()
        elif d == -1 and h[j] >= e20[j] > c[j] and c[j] < o[j]:
            yield j, -1, h[j - 2:j + 1].max()


def dip_raw(f, n=12):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    hh = pd.Series(h).rolling(n).max().to_numpy()
    ll = pd.Series(l).rolling(n).min().to_numpy()
    for j in range(n + 1, len(c)):
        if h[j - 1] >= hh[j - 1] and c[j] < l[j - 1] and c[j] < o[j]:
            yield j, -1, max(h[j - 1], h[j])
        elif l[j - 1] <= ll[j - 1] and c[j] > h[j - 1] and c[j] > o[j]:
            yield j, 1, min(l[j - 1], l[j])


def sweep_raw(f):
    h, l, c = f["h"], f["l"], f["c"]
    sh5, sl5 = f["sh5"], f["sl5"]
    eh, el = _m15_swings(f)
    liq_h = liq_l = last_sh = last_sl = np.nan
    pend = {1: None, -1: None}
    for j in range(len(c)):
        if not np.isnan(eh[j]):
            liq_h = eh[j]
        if not np.isnan(el[j]):
            liq_l = el[j]
        for d in (1, -1):
            p = pend[d]
            if p is None:
                continue
            p[1] = min(p[1], l[j]) if d == 1 else max(p[1], h[j])
            if j > p[2]:
                pend[d] = None
            elif d * (c[j] - p[0]) > 0:
                pend[d] = None
                yield j, d, p[1]
        if not np.isnan(liq_h) and h[j] > liq_h:
            if not np.isnan(last_sl) and last_sl < liq_h:
                pend[-1] = [last_sl, h[j], j + 12]
            liq_h = np.nan
        if not np.isnan(liq_l) and l[j] < liq_l:
            if not np.isnan(last_sh) and last_sh > liq_l:
                pend[1] = [last_sh, l[j], j + 12]
            liq_l = np.nan
        if not np.isnan(sh5[j]):
            last_sh = sh5[j]
        if not np.isnan(sl5[j]):
            last_sl = sl5[j]


def brk_raw(f):
    h, l = f["h"], f["l"]
    for j, d, lvl, ok in _breaks(f):
        if ok:
            yield j, d, (l[j] if d == 1 else h[j])


BASES = {"PULL": (pull_raw, 1.5), "DIP": (dip_raw, 2.0), "SWEEP": (sweep_raw, 1.5), "BRK": (brk_raw, 1.5)}


def mtf(f, s=SPREAD, base="PULL", mode="S", confirm=False, fam=""):
    gen, tp_scalp = BASES[base]
    T = _htf_trends(f)
    a, b = ("M15", "H1") if mode == "S" else ("H1", "H4")
    hold = 60 if mode == "S" else 240
    tp_r = tp_scalp if mode == "S" else 2.0
    h, l, c = f["h"], f["l"], f["c"]
    n = len(c)
    sigs = sorted(gen(f), key=lambda x: x[0])
    out, busy = [], -1
    for j, d, ref in sigs:
        je = j + 1 if confirm else j
        if je >= n - 1 or je <= busy or not _ok_time(f, je):
            continue
        if T[a][je] != d or T[b][je] != d:
            continue
        if confirm:
            if not (c[je] > h[j] if d == 1 else c[je] < l[j]):
                continue
            ref = min(ref, l[je]) if d == 1 else max(ref, h[je])
        entry, sl = _stops(f, je, d, ref, s)
        t = _trade(f, je, d, entry, sl, tp_r, int(f["tmin"][je] + hold), s, False, fam, f"{base} {mode}")
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


def families_mtf():
    rows = {}
    for base in BASES:
        for mode in ("S", "I"):
            for conf in (False, True):
                name = f"E_{base}_{mode}{'_C' if conf else ''}"
                rows[name] = (lambda f, s=SPREAD, b=base, m=mode, cf=conf, nm=name: mtf(f, s, b, m, cf, nm))
    return rows
