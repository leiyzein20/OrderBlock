"""Addendum K (prereg_v4.md): "bait" reversal at a recent low / high. The dip runs to (or a little past) the lowest
low of the previous 4 hours, then a bullish engulfing or hammer closes back above it while price is below the M5
20 EMA: buy at that close, stop under the bait low. Mirror for sells."""
from __future__ import annotations

import numpy as np

from .families2 import SPREAD, _trade
from .families_mtf import _htf_trends
from .families_scalp3 import _ind, _ok_time
from .families_vp import _stops


def rev_raw(f):
    """(j, d, m): candle j is a bait reversal in direction d; m = the bait extreme (stop reference)."""
    o, h, l, c, a14 = f["o"], f["h"], f["l"], f["c"], f["atr"]
    e20, _ = _ind(f)
    out = []
    for j in range(50, len(c)):
        A = a14[j - 1]
        if np.isnan(A) or A <= 0 or not _ok_time(f, j):
            continue
        rg = h[j] - l[j]
        body = abs(c[j] - o[j])
        if rg <= 0:
            continue
        L = l[j - 48:j - 2].min()
        H = h[j - 48:j - 2].max()
        m = min(l[j], l[j - 1])
        engulf = c[j - 1] < o[j - 1] and c[j] > o[j] and c[j] >= o[j - 1] and o[j] <= c[j - 1] + 0.1 * A
        lw = min(o[j], c[j]) - l[j]
        hammer = lw >= 2 * body and lw >= 0.5 * rg and c[j] >= l[j] + 0.6 * rg
        if L - 2 * A <= m <= L + A and (engulf or hammer) and c[j] > L and c[j - 1] < e20[j - 1]:
            out.append((j, 1, m))
            continue
        M = max(h[j], h[j - 1])
        engulf_s = c[j - 1] > o[j - 1] and c[j] < o[j] and c[j] <= o[j - 1] and o[j] >= c[j - 1] - 0.1 * A
        uw = h[j] - max(o[j], c[j])
        star = uw >= 2 * body and uw >= 0.5 * rg and c[j] <= h[j] - 0.6 * rg
        if H - A <= M <= H + 2 * A and (engulf_s or star) and c[j] < H and c[j - 1] > e20[j - 1]:
            out.append((j, -1, M))
    return out


def rev(f, s=SPREAD, h1=False, cap=None, tp_usd=None, fam="K_RV"):
    T = _htf_trends(f)["H1"] if h1 else None
    out, busy = [], -1
    for j, d, m in rev_raw(f):
        if j <= busy or (T is not None and T[j] != d):
            continue
        entry, sl = _stops(f, j, d, m, s)
        risk = abs(entry - sl)
        if cap is not None and risk > cap + 1e-9:
            continue
        t = _trade(f, j, d, entry, sl, 2.0 if tp_usd is None else tp_usd / risk, int(f["tmin"][j] + 240), s, False,
                   fam, "bait reversal")
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


def families_rev():
    return {"K_RV": lambda f, s=SPREAD: rev(f, s, False, None, None, "K_RV"),
            "K_RV_H1": lambda f, s=SPREAD: rev(f, s, True, None, None, "K_RV_H1"),
            "K_RV_H1_CAP": lambda f, s=SPREAD: rev(f, s, True, 4.78, None, "K_RV_H1_CAP"),
            "K_RV_H1_CAP_T5": lambda f, s=SPREAD: rev(f, s, True, 4.78, 5.0, "K_RV_H1_CAP_T5")}
