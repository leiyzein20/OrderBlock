"""Scalping families SC_PULL, SC_RALLY, SC_RETEST (rules frozen in prereg_v4.md, Addendum B).

Trend = M5 EMA20 vs EMA50 and the H1 structure trend (features.structure_trend, closed H1 candles only). Entry window:
candles opening 02:00-11:59 New York. Market entry at the signal candle's close; stop = reference extreme -/+ $0.40,
at least $1.50 away; target 1.5R; time exit 60 minutes after entry (and 16:55). One open trade per family at a time."""
from __future__ import annotations

import numpy as np

from .data import ema
from .families2 import SPREAD, _trade
from .families_vp import _stops

TP_R = 1.5
HOLD_MIN = 60
WIN = (2 * 60, 12 * 60)


def _ind(f):
    if "e20" not in f:
        f["e20"] = ema(f["c"], 20)
        f["e50"] = ema(f["c"], 50)
    return f["e20"], f["e50"]


def _trend(f, j):
    e20, e50 = _ind(f)
    t = f["tr_h1"][j]
    if e20[j] > e50[j] and t == 1:
        return 1
    if e20[j] < e50[j] and t == -1:
        return -1
    return 0


def _in_win(f, j):
    return WIN[0] <= f["nym"][j] < WIN[1]


def _go(f, j, d, ext, s, fam, why):
    entry, sl = _stops(f, j, d, ext, s)
    return _trade(f, j, d, entry, sl, TP_R, int(f["tmin"][j] + HOLD_MIN), s, False, fam, why)


def sc_pull(f, s=SPREAD):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    e20, _ = _ind(f)
    out, busy = [], -1
    for j in range(2, len(c)):
        if j <= busy or not _in_win(f, j):
            continue
        d = _trend(f, j)
        if d == 1 and l[j] <= e20[j] < c[j] and c[j] > o[j]:
            t = _go(f, j, 1, l[j - 2:j + 1].min(), s, "SC_PULL", "trend pullback to EMA20")
        elif d == -1 and h[j] >= e20[j] > c[j] and c[j] < o[j]:
            t = _go(f, j, -1, h[j - 2:j + 1].max(), s, "SC_PULL", "trend pullback to EMA20")
        else:
            continue
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


def _breaks(f):
    """Yield (j, d, level, ok) for every first close across the latest confirmed M5 swing (each swing used once).
    ok = trend agrees and the candle's body is at least half its range."""
    o, h, l, c, sh, sl = f["o"], f["h"], f["l"], f["c"], f["sh5"], f["sl5"]
    last_h = last_l = np.nan
    for j in range(1, len(c)):
        if not np.isnan(sh[j]):
            last_h = sh[j]
        if not np.isnan(sl[j]):
            last_l = sl[j]
        body = abs(c[j] - o[j]) >= 0.5 * (h[j] - l[j]) if h[j] > l[j] else False
        if not np.isnan(last_h) and c[j] > last_h >= c[j - 1]:
            yield j, 1, last_h, body and _trend(f, j) == 1
            last_h = np.nan
        elif not np.isnan(last_l) and c[j] < last_l <= c[j - 1]:
            yield j, -1, last_l, body and _trend(f, j) == -1
            last_l = np.nan


def sc_rally(f, s=SPREAD):
    l, h = f["l"], f["h"]
    out, busy = [], -1
    for j, d, lvl, ok in _breaks(f):
        if not ok or j <= busy or not _in_win(f, j):
            continue
        t = _go(f, j, d, l[j] if d == 1 else h[j], s, "SC_RALLY", "momentum break of the last swing")
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


def sc_retest(f, s=SPREAD):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    brk = {j: (d, lvl) for j, d, lvl, ok in _breaks(f) if ok}
    out, busy = [], -1
    pend = None                                   # (direction, level, last candle allowed)
    for j in range(1, len(c)):
        if pend is not None:
            d, lvl, last = pend
            if j > last:
                pend = None
            elif d * (c[j] - lvl) < 0:            # closed back through the level: cancelled
                pend = None
            elif (l[j] <= lvl if d == 1 else h[j] >= lvl) and d * (c[j] - lvl) > 0 and d * (c[j] - o[j]) > 0:
                pend = None
                if j > busy and _in_win(f, j):
                    t = _go(f, j, d, l[j] if d == 1 else h[j], s, "SC_RETEST", "break and retest")
                    if t:
                        out.append(t)
                        busy = t["exit_i"]
        if j in brk:                              # a newer break replaces a pending one
            d, lvl = brk[j]
            pend = (d, lvl, j + 12)
    return out


def families_scalp(f):
    return {"SC_PULL": sc_pull, "SC_RALLY": sc_rally, "SC_RETEST": sc_retest}
