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
    a, b = ("M15", "H1") if mode == "S" else ("H1", "H1") if mode == "H" else ("H1", "H4")   # H = H1 only (Addendum G)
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


# ---------------------------------------------------------------- Addendum F: the Scalper r8 defaults as one system
COMBO = ("SWEEP", "BRK", "PULL")      # the script stores the first of these that fires on a candle


def combo(f, s=SPREAD, stop_after=2, fam="F_R8", tf=("H1", "H4"), bases=None, cap=None, tp_usd=None, fixed=None):
    """SWEEP + BRK + PULL, Intraday filter (H1 + H4) on the signal and the entry candle, confirmation candle, 2R,
    240-minute exit, one trade at a time, no new entry after `stop_after` losing trades in a gold day (None = off).
    Addendum J: bases = subset of COMBO; cap = skip entries whose $ risk is over cap; tp_usd = fixed $ target instead of
    2R; fixed = replace the setup's stop by this $ risk."""
    T = _htf_trends(f)
    h, l, c, gd = f["h"], f["l"], f["c"], f["gday"]
    n = len(c)
    cands = sorted(((j, k, d, ref) for k, b in enumerate(COMBO) if bases is None or b in bases
                    for j, d, ref in BASES[b][0](f)),
                   key=lambda x: (x[0], x[1]))
    out, busy, stored_j, losses = [], -1, -1, {}
    for j, k, d, ref in cands:
        je = j + 1
        if j == stored_j or j < busy or je >= n - 1:
            continue
        if not _ok_time(f, j) or T[tf[0]][j] != d or T[tf[1]][j] != d:
            continue
        if stop_after is not None and losses.get(gd[j], 0) >= stop_after:
            continue
        stored_j = j                              # this candle's pending setup; later bases on it are ignored
        if not _ok_time(f, je) or T[tf[0]][je] != d or T[tf[1]][je] != d:
            continue
        if stop_after is not None and losses.get(gd[je], 0) >= stop_after:
            continue
        if not (c[je] > h[j] if d == 1 else c[je] < l[j]):
            continue
        ref = min(ref, l[je]) if d == 1 else max(ref, h[je])
        entry, sl = _stops(f, je, d, ref, s)
        if fixed is not None:
            sl = entry - d * fixed
        risk = abs(entry - sl)
        if cap is not None and risk > cap + 1e-9:
            continue
        tp_r = 2.0 if tp_usd is None else tp_usd / risk
        t = _trade(f, je, d, entry, sl, tp_r, int(f["tmin"][je] + 240), s, False, fam, COMBO[k])
        if t:
            out.append(t)
            busy = t["exit_i"]
            if t["usd"] < 0:
                losses[gd[t["exit_i"]]] = losses.get(gd[t["exit_i"]], 0) + 1
    return out


def families_small():
    """Addendum J: the r10 default system with affordable stops and a $5 target."""
    H = ("H1", "H1")
    rows = {"J_R10_CAP": lambda f, s=SPREAD: combo(f, s, 2, "J_R10_CAP", H, cap=4.78),
            "J_R10_CAP_T5": lambda f, s=SPREAD: combo(f, s, 2, "J_R10_CAP_T5", H, cap=4.78, tp_usd=5.0),
            "J_R10_CAP3_T5": lambda f, s=SPREAD: combo(f, s, 2, "J_R10_CAP3_T5", H, cap=3.19, tp_usd=5.0),
            "J_R10_FIX_T5": lambda f, s=SPREAD: combo(f, s, 2, "J_R10_FIX_T5", H, tp_usd=5.0, fixed=4.78),
            "J_R10_FIX3_T5": lambda f, s=SPREAD: combo(f, s, 2, "J_R10_FIX3_T5", H, tp_usd=5.0, fixed=3.19)}
    for b, nm in (("BRK", "J_BRK_CAP_T5"), ("PULL", "J_PULL_CAP_T5"), ("SWEEP", "J_SWEEP_CAP_T5")):
        rows[nm] = (lambda f, s=SPREAD, b=b, nm=nm: combo(f, s, 2, nm, H, bases=(b,), cap=4.78, tp_usd=5.0))
    return rows


def families_combo():
    return {"F_R8": lambda f, s=SPREAD: combo(f, s, 2, "F_R8"),
            "F_R8_NOSTOP": lambda f, s=SPREAD: combo(f, s, None, "F_R8_NOSTOP")}
