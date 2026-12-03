"""Addendum H (prereg_v4.md): liquidity limit ("sniper") entries — a resting limit order just beyond a liquidity pool
(previous-day low / high, Asian range, equal M15 lows / highs, the latest M15 swing), filled only if price runs the
stops there. Target 2R, 240-minute exit. Rows with and without the H1 trend, with an ATR stop or a fixed $3.00 risk."""
from __future__ import annotations

import numpy as np

from .families2 import SPREAD, _trade
from .families_mtf import _htf_trends
from .families_scalp3 import _m15_swings, _ok_time
from .families_vp import _stops

POOLS = ("PD", "AS", "EQ", "SW")


def _last_ok(idx, nym):
    k = idx[nym[idx] < 16 * 60 + 30]
    return int(k[-1]) if len(k) else None


def orders(f, pool):
    """[(a, e, d, pool_price, atr)]: live from candle a to candle e, direction d (+1 = buy limit below a low)."""
    h, l, nym, a14 = f["h"], f["l"], f["nym"], f["atr"]
    out = []
    if pool in ("PD", "AS"):
        keys = f["dkeys"]
        for n, k in enumerate(keys):
            idx = f["days"][k]
            e = _last_ok(idx, nym)
            if e is None:
                continue
            if pool == "PD":
                if n == 0:
                    continue
                prev = f["days"][keys[n - 1]]
                lo, hi, a = l[prev].min(), h[prev].max(), int(idx[0])
            else:
                r = idx[nym[idx] >= 20 * 60]
                m = idx[nym[idx] < 16 * 60 + 30]
                if not len(r) or not len(m):
                    continue
                lo, hi, a = l[r].min(), h[r].max(), int(m[0])
            if a < 1 or a > e:
                continue
            out += [(a, e, 1, lo, a14[a - 1]), (a, e, -1, hi, a14[a - 1])]
        return out
    eh, el = _m15_swings(f)
    ah1 = f["atr_h1"]
    n = len(h)
    for d, ev in ((1, el), (-1, eh)):
        js = np.where(~np.isnan(ev))[0]
        prev = np.nan
        for q, i in enumerate(js):
            v = ev[i]
            if pool == "SW":
                e = int(js[q + 1]) if q + 1 < len(js) else n - 1
                if i + 1 <= e:
                    out.append((int(i) + 1, e, d, v, a14[i]))
            elif not np.isnan(prev) and not np.isnan(ah1[i]) and abs(v - prev) <= 0.10 * ah1[i]:
                lvl = min(v, prev) if d == 1 else max(v, prev)
                out.append((int(i) + 1, min(n - 1, int(i) + 96), d, lvl, a14[i]))
            prev = v
    return out


def liq(f, s=SPREAD, pool="PD", h1=False, fixed=None, fam=""):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    T = _htf_trends(f)["H1"] if h1 else None
    fills = []
    for a, e, d, lvl, atr in orders(f, pool):
        if np.isnan(atr) or atr <= 0:
            continue
        P = lvl - d * 0.25 * atr                         # buy limit (ask) below a low; sell limit (bid) above a high
        if (d == 1 and not c[a - 1] > P) or (d == -1 and not c[a - 1] < P):
            continue
        dist = (fixed - s) if fixed else atr              # bid-side distance from the fill to the stop
        for j in range(a, e + 1):
            if not _ok_time(f, j):
                continue
            if (d == 1 and l[j] <= P - s) or (d == -1 and h[j] >= P):
                fills.append((j, d, P, dist, lvl, atr))
                break
    fills.sort(key=lambda x: x[0])
    out, busy = [], -1
    for j, d, P, dist, lvl, atr in fills:
        if j <= busy or (T is not None and T[j - 1] != d):
            continue
        if d == 1:
            entry = min(P, o[j] + s)
            sl = P - s - dist
        else:
            entry = max(P, o[j])
            sl = P + s + dist
        t = _trade(f, j, d, entry, sl, 2.0, int(f["tmin"][j] + 240), s, True, fam, f"{pool} limit")
        if t:
            t["pool"], t["lim"], t["atrv"] = lvl, P, atr
            out.append(t)
            busy = t["exit_i"]
    return out


def families_liq():
    rows = {}
    for p in POOLS:
        rows[f"H_{p}"] = (lambda f, s=SPREAD, p=p: liq(f, s, p, False, None, f"H_{p}"))
        rows[f"H_{p}_H1"] = (lambda f, s=SPREAD, p=p: liq(f, s, p, True, None, f"H_{p}_H1"))
        rows[f"H_{p}_H1_3"] = (lambda f, s=SPREAD, p=p: liq(f, s, p, True, 3.00, f"H_{p}_H1_3"))
    return rows


# ---------------------------------------------------------------- Addendum I: reclaim entries at the pool
def reclaim(f, s=SPREAD, pool="PD", h1=False, fam=""):
    h, l, c = f["h"], f["l"], f["c"]
    T = _htf_trends(f)["H1"] if h1 else None
    n = len(c)
    sig = []
    for a, e, d, lvl, atr in orders(f, pool):
        if (d == 1 and not c[a - 1] > lvl) or (d == -1 and not c[a - 1] < lvl):
            continue
        for j in range(a, e + 1):
            if not _ok_time(f, j):
                continue
            if (d == 1 and l[j] < lvl) or (d == -1 and h[j] > lvl):
                for k in range(j, min(n, j + 3)):
                    if _ok_time(f, k) and d * (c[k] - lvl) > 0:
                        ext = l[j:k + 1].min() if d == 1 else h[j:k + 1].max()
                        sig.append((k, d, ext, lvl))
                        break
                break
    sig.sort(key=lambda x: x[0])
    out, busy = [], -1
    for k, d, ext, lvl in sig:
        if k <= busy or (T is not None and T[k] != d):
            continue
        entry, sl = _stops(f, k, d, ext, s)
        t = _trade(f, k, d, entry, sl, 2.0, int(f["tmin"][k] + 240), s, False, fam, f"{pool} reclaim")
        if t:
            t["pool"] = lvl
            out.append(t)
            busy = t["exit_i"]
    return out


def families_reclaim():
    rows = {}
    for p in ("PD", "AS", "EQ"):
        rows[f"I_{p}"] = (lambda f, s=SPREAD, p=p: reclaim(f, s, p, False, f"I_{p}"))
        rows[f"I_{p}_H1"] = (lambda f, s=SPREAD, p=p: reclaim(f, s, p, True, f"I_{p}_H1"))
    return rows
