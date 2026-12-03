"""All-session scalps with no H4 / H1 gate (rules frozen in prereg_v4.md, Addendum C).

Every hour of the gold day (entry candle 18:00-16:29 New York). Market entry at the signal candle's close unless
stated; stop at least $1.50 away; target 1.5R unless stated; time exit 60 minutes (and 16:55); one open trade per
family. Trend, where used, = M5 EMA20 vs EMA50 only."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import ema, resample
from .families2 import SPREAD, _trade
from .families_vp import _stops
from .features import pivots

TP_R = 1.5
HOLD_MIN = 60
MIN_STOP = 1.50
BUF = 0.40
SESSIONS = ("ASIA", "LONDON", "NEW YORK", "LATE")


def session_of(nym: int) -> str:
    if nym >= 19 * 60 or nym < 2 * 60:
        return "ASIA"
    if nym < 7 * 60:
        return "LONDON"
    if nym < 12 * 60:
        return "NEW YORK"
    return "LATE"


def _ind(f):
    if "e20" not in f:
        f["e20"] = ema(f["c"], 20)
        f["e50"] = ema(f["c"], 50)
    return f["e20"], f["e50"]


def _ema_trend(f, j):
    e20, e50 = _ind(f)
    return 1 if e20[j] > e50[j] else -1 if e20[j] < e50[j] else 0


def _ok_time(f, j):
    m = f["nym"][j]
    return not (16 * 60 + 30 <= m < 18 * 60)


def _exit(f, j):
    return int(f["tmin"][j] + HOLD_MIN)


def _go(f, j, d, ext, s, fam, why, tp_r=TP_R):
    entry, sl = _stops(f, j, d, ext, s)
    return _trade(f, j, d, entry, sl, tp_r, _exit(f, j), s, False, fam, why)


# ---------------------------------------------------------------- C1 liquidity sweep + market-structure shift
def _m15_swings(f):
    """Latest confirmed M15 swing high / low as events on the M5 bars: (event_high, event_low), NaN when no new one.
    An M15 swing is known once its 2 right-hand M15 candles have CLOSED."""
    if "m15ev" in f:
        return f["m15ev"]
    df = f["df"]
    x = resample(df, "15min")
    sh, sl = pivots(x["high"].to_numpy(), x["low"].to_numpy(), 2)
    close_t = x.index + pd.Timedelta(minutes=15)
    m5_close = df.index + pd.Timedelta(minutes=5)
    pos = np.searchsorted(close_t.values, m5_close.values, side="right") - 1
    eh = np.full(len(df), np.nan)
    el = np.full(len(df), np.nan)
    prev = -1
    for i, p in enumerate(pos):
        if p >= 0 and p != prev:
            eh[i], el[i] = sh[p], sl[p]
            prev = p
    f["m15ev"] = (eh, el)
    return eh, el


def sweep_mss(f, s=SPREAD, with_trend=False, fam="C1_SWEEP_MSS"):
    h, l, c = f["h"], f["l"], f["c"]
    sh5, sl5 = f["sh5"], f["sl5"]
    eh, el = _m15_swings(f)
    liq_h = liq_l = np.nan
    last_sh = last_sl = np.nan
    pend = {1: None, -1: None}          # direction -> [mss level, extreme since sweep, last candle allowed]
    out, busy = [], -1
    for j in range(len(c)):
        if not np.isnan(eh[j]):
            liq_h = eh[j]
        if not np.isnan(el[j]):
            liq_l = el[j]
        # pending setups (candles after the sweep)
        for d in (1, -1):
            p = pend[d]
            if p is None:
                continue
            p[1] = min(p[1], l[j]) if d == 1 else max(p[1], h[j])
            if j > p[2]:
                pend[d] = None
            elif d * (c[j] - p[0]) > 0:
                pend[d] = None
                if j > busy and _ok_time(f, j) and (not with_trend or _ema_trend(f, j) == d):
                    t = _go(f, j, d, p[1], s, fam, "sweep then structure shift")
                    if t:
                        out.append(t)
                        busy = t["exit_i"]
        # new sweeps on this candle
        if not np.isnan(liq_h) and h[j] > liq_h:
            if not np.isnan(last_sl) and last_sl < liq_h:
                pend[-1] = [last_sl, h[j], j + 12]
            liq_h = np.nan
        if not np.isnan(liq_l) and l[j] < liq_l:
            if not np.isnan(last_sh) and last_sh > liq_l:
                pend[1] = [last_sh, l[j], j + 12]
            liq_l = np.nan
        # M5 swings confirmed on this candle become usable from the next one
        if not np.isnan(sh5[j]):
            last_sh = sh5[j]
        if not np.isnan(sl5[j]):
            last_sl = sl5[j]
    return out


# ---------------------------------------------------------------- C2-C4 Addendum B scalps, EMA trend only, every hour
def pull_all(f, s=SPREAD):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    e20, _ = _ind(f)
    out, busy = [], -1
    for j in range(2, len(c)):
        if j <= busy or not _ok_time(f, j):
            continue
        d = _ema_trend(f, j)
        if d == 1 and l[j] <= e20[j] < c[j] and c[j] > o[j]:
            t = _go(f, j, 1, l[j - 2:j + 1].min(), s, "C2_PULL_ALL", "trend pullback to EMA20")
        elif d == -1 and h[j] >= e20[j] > c[j] and c[j] < o[j]:
            t = _go(f, j, -1, h[j - 2:j + 1].max(), s, "C2_PULL_ALL", "trend pullback to EMA20")
        else:
            continue
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


def _breaks(f):
    o, h, l, c, sh, sl = f["o"], f["h"], f["l"], f["c"], f["sh5"], f["sl5"]
    last_h = last_l = np.nan
    for j in range(1, len(c)):
        body = abs(c[j] - o[j]) >= 0.5 * (h[j] - l[j]) if h[j] > l[j] else False
        if not np.isnan(last_h) and c[j] > last_h >= c[j - 1]:
            yield j, 1, last_h, body and _ema_trend(f, j) == 1
            last_h = np.nan
        elif not np.isnan(last_l) and c[j] < last_l <= c[j - 1]:
            yield j, -1, last_l, body and _ema_trend(f, j) == -1
            last_l = np.nan
        if not np.isnan(sh[j]):
            last_h = sh[j]
        if not np.isnan(sl[j]):
            last_l = sl[j]


def rally_all(f, s=SPREAD):
    l, h = f["l"], f["h"]
    out, busy = [], -1
    for j, d, lvl, ok in _breaks(f):
        if not ok or j <= busy or not _ok_time(f, j):
            continue
        t = _go(f, j, d, l[j] if d == 1 else h[j], s, "C3_RALLY_ALL", "momentum break of the last swing")
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


def retest_all(f, s=SPREAD):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    brk = {j: (d, lvl) for j, d, lvl, ok in _breaks(f) if ok}
    out, busy = [], -1
    pend = None
    for j in range(1, len(c)):
        if pend is not None:
            d, lvl, last = pend
            if j > last or d * (c[j] - lvl) < 0:
                pend = None
            elif (l[j] <= lvl if d == 1 else h[j] >= lvl) and d * (c[j] - lvl) > 0 and d * (c[j] - o[j]) > 0:
                pend = None
                if j > busy and _ok_time(f, j):
                    t = _go(f, j, d, l[j] if d == 1 else h[j], s, "C4_RETEST_ALL", "break and retest")
                    if t:
                        out.append(t)
                        busy = t["exit_i"]
        if j in brk:
            d, lvl = brk[j]
            pend = (d, lvl, j + 12)
    return out


# ---------------------------------------------------------------- C5 displacement fair-value-gap retrace
def fvg_disp(f, s=SPREAD):
    o, h, l, c, a = f["o"], f["h"], f["l"], f["c"], f["atr"]
    out, busy = [], -1
    pend = {1: None, -1: None}          # d -> (limit, gap far edge, stop ref, last candle allowed)
    for j in range(2, len(c)):
        for d in (1, -1):
            p = pend[d]
            if p is None:
                continue
            lim, edge, ref, last = p
            if j > last:
                pend[d] = None
                continue
            filled = (l[j] + s <= lim) if d == 1 else (h[j] >= lim)
            if filled:
                pend[d] = None
                if j > busy and _ok_time(f, j):
                    if d == 1:
                        entry = min(lim, o[j] + s)
                        sl = min(ref - BUF, entry - MIN_STOP)
                    else:
                        entry = max(lim, o[j])
                        sl = max(ref + BUF + s, entry + s + MIN_STOP)
                    t = _trade(f, j, d, entry, sl, TP_R, _exit(f, j), s, True, "C5_FVG_DISP", "displacement gap retrace")
                    if t:
                        out.append(t)
                        busy = t["exit_i"]
            elif d * (c[j] - edge) < 0:
                pend[d] = None
        if np.isnan(a[j - 2]):
            continue
        body = c[j - 1] - o[j - 1]
        if body >= a[j - 2] and l[j] > h[j - 2]:
            pend[1] = (l[j], h[j - 2], l[j - 2], j + 12)
        elif -body >= a[j - 2] and h[j] < l[j - 2]:
            pend[-1] = (h[j], l[j - 2], h[j - 2], j + 12)
    return out


# ---------------------------------------------------------------- C6 Bollinger + RSI fade
def _rsi(c, n=7):
    d = np.diff(c, prepend=c[0])
    up, dn = np.clip(d, 0, None), np.clip(-d, 0, None)
    au = np.empty_like(c)
    ad = np.empty_like(c)
    au[0], ad[0] = up[0], dn[0]
    for i in range(1, len(c)):
        au[i] = (au[i - 1] * (n - 1) + up[i]) / n
        ad[i] = (ad[i - 1] * (n - 1) + dn[i]) / n
    with np.errstate(divide="ignore", invalid="ignore"):
        rs = au / ad
        r = 100 - 100 / (1 + rs)
    r[ad == 0] = 100.0
    return r


def bb_fade(f, s=SPREAD, with_trend=False, fam="C6_BB_FADE"):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    cs = pd.Series(c)
    mid = cs.rolling(20).mean().to_numpy()
    sd = cs.rolling(20).std(ddof=0).to_numpy()
    up, dn = mid + 2 * sd, mid - 2 * sd
    r = _rsi(c, 7)
    out, busy = [], -1
    arm = {1: -1, -1: -1}                # d -> last candle allowed
    for j in range(22, len(c)):
        for d in (1, -1):
            if arm[d] < j:
                continue
            back_in = (c[j] > dn[j] and c[j] > o[j]) if d == 1 else (c[j] < up[j] and c[j] < o[j])
            if not back_in:
                continue
            arm[d] = -1
            if j <= busy or not _ok_time(f, j) or (with_trend and _ema_trend(f, j) != d):
                continue
            ext = l[j - 2:j + 1].min() if d == 1 else h[j - 2:j + 1].max()
            entry, sl = _stops(f, j, d, ext, s)
            risk = abs(entry - sl)
            tp_r = d * (mid[j] - entry) / risk if risk > 0 else 0
            if tp_r < 0.5:
                continue
            t = _trade(f, j, d, entry, sl, tp_r, _exit(f, j), s, False, fam, "band fade back to the middle")
            if t:
                out.append(t)
                busy = t["exit_i"]
        if c[j] > up[j] and r[j] >= 80:
            arm[-1] = j + 3
        elif c[j] < dn[j] and r[j] <= 20:
            arm[1] = j + 3
    return out


def families_scalp3(f):
    return {
        "C1_SWEEP_MSS": sweep_mss,
        "C1_SWEEP_MSS_TREND": lambda f, s=SPREAD: sweep_mss(f, s, True, "C1_SWEEP_MSS_TREND"),
        "C2_PULL_ALL": pull_all,
        "C3_RALLY_ALL": rally_all,
        "C4_RETEST_ALL": retest_all,
        "C5_FVG_DISP": fvg_disp,
        "C6_BB_FADE": bb_fade,
        "C6_BB_FADE_TREND": lambda f, s=SPREAD: bb_fade(f, s, True, "C6_BB_FADE_TREND"),
    }
