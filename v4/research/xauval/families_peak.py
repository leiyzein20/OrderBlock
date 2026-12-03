"""Peak reversals at swing extremes with two-target management (rules frozen in prereg_v4.md, Addendum D).

The earliest non-repainting signal at a swing high / low: a rejection candle that CLOSES right at a fresh 2-hour
extreme. Market entry at the signal close; stop beyond the extreme + $0.40 and at least $1.50 away; time exit 60
minutes (and 16:55); one open trade per family.

Management: M0 one target at tp_r; M1 half at 1R then stop to break-even, rest at 2R; M2 = M1 + "take profit now"
(after the best open profit reached 0.5R, a close that gives back half of it closes everything)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .families2 import SPREAD
from .families_scalp3 import HOLD_MIN, _ok_time
from .families_vp import _stops

N_EXT = 24          # candles in the "fresh extreme" look-back (2 hours of M5)


def _roll(f):
    if "pk_roll" in f:
        return f["pk_roll"]
    h, l = pd.Series(f["h"]), pd.Series(f["l"])
    hh = h.rolling(N_EXT).max().to_numpy()
    ll = l.rolling(N_EXT).min().to_numpy()
    n = len(f["c"])
    dh, dl, pos = np.full(n, np.nan), np.full(n, np.nan), np.zeros(n, dtype=int)
    for k in f["dkeys"]:
        idx = np.asarray(f["days"][k])
        dh[idx] = np.maximum.accumulate(f["h"][idx])
        dl[idx] = np.minimum.accumulate(f["l"][idx])
        pos[idx] = np.arange(len(idx))
    f["pk_roll"] = (hh, ll, dh, dl, pos)
    return f["pk_roll"]


def _pin(f, j, d, hh, ll):
    o, h, l, c, a = f["o"], f["h"], f["l"], f["c"], f["atr"]
    rg = h[j] - l[j]
    if not np.isfinite(a[j]) or rg <= 0 or rg < 0.5 * a[j]:
        return None
    if d == -1:
        if h[j] >= hh[j] and h[j] - max(o[j], c[j]) >= 0.5 * rg and c[j] <= l[j] + rg / 3:
            return h[j], j
    else:
        if l[j] <= ll[j] and min(o[j], c[j]) - l[j] >= 0.5 * rg and c[j] >= h[j] - rg / 3:
            return l[j], j
    return None


def _engulf(f, j, d, hh, ll):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    if d == -1:
        if h[j - 1] >= hh[j - 1] and c[j] < l[j - 1] and c[j] < o[j]:
            return max(h[j - 1], h[j]), j - 1
    else:
        if l[j - 1] <= ll[j - 1] and c[j] > h[j - 1] and c[j] > o[j]:
            return min(l[j - 1], l[j]), j - 1
    return None


def signal(f, j, d, kind):
    """(extreme, candle that made the fresh extreme) for a peak signal on candle j, else None."""
    hh, ll, dh, dl, pos = _roll(f)
    if kind == "pin":
        return _pin(f, j, d, hh, ll)
    if kind == "engulf":
        return _engulf(f, j, d, hh, ll)
    g = _pin(f, j, d, hh, ll) or _engulf(f, j, d, hh, ll)
    if g is None:
        return None
    k = g[1]
    if pos[k] < N_EXT:
        return None
    ext_k = f["h"][k] if d == -1 else f["l"][k]
    return g if (ext_k >= dh[k] if d == -1 else ext_k <= dl[k]) else None


def simulate(f, j0, d, entry, sl, s, mode, tp_r=2.0):
    """Run a trade from the close of candle j0. Returns (exit candle, R, reason, mfe $). Longs exit at the bid,
    shorts at the ask (bid + s). The stop is checked before any target on every candle."""
    o, h, l, c, tm, de = f["o"], f["h"], f["l"], f["c"], f["tmin"], f["day_end"]
    risk = abs(entry - sl)
    exit_at = tm[j0] + HOLD_MIN
    tp1, tp2 = entry + d * risk, entry + d * (tp_r if mode == "M0" else 2.0) * risk
    stop, rem, got, mfe = sl, 1.0, 0.0, 0.0
    n = len(c)
    for j in range(j0 + 1, n):
        lo, hi = (l[j], h[j]) if d == 1 else (l[j] + s, h[j] + s)        # the prices that close this position
        adverse = lo <= stop if d == 1 else hi >= stop
        if adverse:
            px = (o[j] if o[j] < stop else stop) if d == 1 else (o[j] + s if o[j] + s > stop else stop)
            got += rem * d * (px - entry)
            return j, got / risk, "SL" if stop == sl else "BE", mfe
        fav = hi - entry if d == 1 else entry - lo
        mfe = max(mfe, fav)
        if mode == "M0":
            if (hi >= tp2) if d == 1 else (lo <= tp2):
                return j, (got + rem * d * (tp2 - entry)) / risk, "TP", mfe
        else:
            if rem == 1.0 and ((hi >= tp1) if d == 1 else (lo <= tp1)):
                got += 0.5 * d * (tp1 - entry)
                rem = 0.5
                stop = entry
                if (lo <= entry) if d == 1 else (hi >= entry):              # same candle back through the entry
                    return j, (got + 0.5 * 0.0) / risk, "TP1_BE", mfe
            if rem == 0.5 and ((hi >= tp2) if d == 1 else (lo <= tp2)):
                return j, (got + 0.5 * d * (tp2 - entry)) / risk, "TP2", mfe
            if mode == "M2" and mfe >= 0.5 * risk:
                cpx = c[j] if d == 1 else c[j] + s
                if d * (cpx - entry) <= 0.5 * mfe:
                    return j, (got + rem * d * (cpx - entry)) / risk, "PROTECT", mfe
        if tm[j] >= exit_at or de[j]:
            cpx = c[j] if d == 1 else c[j] + s
            return j, (got + rem * d * (cpx - entry)) / risk, "TIME", mfe
    cpx = c[n - 1] if d == 1 else c[n - 1] + s
    return n - 1, (got + rem * d * (cpx - entry)) / risk, "END", mfe


def peak(f, s=SPREAD, kind="pin", mode="M0", tp_r=2.0, fam="D1_PEAK_PIN"):
    out, busy = [], -1
    for j in range(N_EXT + 1, len(f["c"]) - 1):
        if j <= busy or not _ok_time(f, j):
            continue
        for d in (-1, 1):
            g = signal(f, j, d, kind)
            if g is None:
                continue
            entry, sl = _stops(f, j, d, g[0], s)
            risk = abs(entry - sl)
            ej, r, why, mfe = simulate(f, j, d, entry, sl, s, mode, tp_r)
            out.append({"fam": fam, "i": j, "d": d, "entry": entry, "sl": sl, "risk": risk, "exit_i": ej,
                        "reason": why, "r": r, "usd": r * risk, "mfe": mfe, "mode": mode, "tp_r": tp_r})
            busy = ej
            break
    return out


def controls(f, trades, s, k=20, seed=5):
    """Placebo (same clock minute on k other gold days) and mirror (same candle, other side), both with the SAME stop
    distance and the SAME management as each trade."""
    rng = np.random.default_rng(seed)
    c, nym = f["c"], f["nym"]
    by_min = {}
    for i in range(len(c) - 300):
        by_min.setdefault(int(nym[i]), []).append(i)
    pl, mi = [], []
    for t in trades:
        d, risk = t["d"], t["risk"]
        for j in rng.choice(by_min.get(int(nym[t["i"]]), [t["i"]]), size=k):
            if f["gday"][j] == f["gday"][t["i"]]:
                continue
            entry = c[j] + s if d == 1 else c[j]
            pl.append(simulate(f, j, d, entry, entry - d * risk, s, t["mode"], t["tp_r"])[1])
        j, e = t["i"], -d
        entry = c[j] + s if e == 1 else c[j]
        mi.append(simulate(f, j, e, entry, entry - e * risk, s, t["mode"], t["tp_r"])[1])
    return np.array(pl), np.array(mi)


def families_peak():
    rows = {}
    for kind, name in (("pin", "D1_PEAK_PIN"), ("engulf", "D2_PEAK_ENGULF"), ("day", "D3_DAY_EXT")):
        for mode in ("M0", "M1", "M2"):
            rows[f"{name}_{mode}"] = (kind, mode, 2.0)
    rows["D3_DAY_EXT_M0_1R"] = ("day", "M0", 1.0)
    return rows
