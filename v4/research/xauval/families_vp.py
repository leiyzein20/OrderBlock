"""Volume-profile families VP_POC, VP_POC_NOFILTER, VP_REV, VP_BRK, VP_80 (rules frozen in prereg_v4.md, Addendum A).

The profile is TIME AT PRICE: the Twelve Data XAU/USD feed carries no volume, so each M5 candle weighs 1 and is spread
evenly over the rows its range covers (the Pine script's "Time only" mode). Fills, costs and exits follow families2."""
from __future__ import annotations

import numpy as np

from .families2 import SPREAD, _trade

ROWS = 60
VA_SHARE = 0.70
BUF = 0.40
MIN_STOP = 1.50


def profile(h, l, c, idx, rows=ROWS, va=VA_SHARE):
    """POC, VAH, VAL of the candles idx (same algorithm as the Pine f_build: POC ties go to the row nearest the middle,
    the value area grows by the heavier neighbouring row, ties upward)."""
    hi, lo = float(h[idx].max()), float(l[idx].min())
    row = max(0.01, (hi - lo) / rows)
    vol = np.zeros(rows)
    for i in idx:
        hh, ll = h[i], l[i]
        if hh <= ll:
            r = min(rows - 1, max(0, int((c[i] - lo) / row)))
            vol[r] += 1.0
            continue
        r0 = min(rows - 1, max(0, int((ll - lo) / row)))
        r1 = min(rows - 1, max(0, int((hh - lo) / row)))
        for r in range(r0, r1 + 1):
            a = max(ll, lo + r * row)
            b = min(hh, lo + (r + 1) * row)
            if b > a:
                vol[r] += (b - a) / (hh - ll)
    pr, mid = 0, (rows - 1) / 2.0
    for r in range(1, rows):
        if vol[r] > vol[pr] or (vol[r] == vol[pr] and abs(r - mid) < abs(pr - mid)):
            pr = r
    tot, acc, ua, da = vol.sum(), vol[pr], pr, pr
    while acc < tot * va and (ua < rows - 1 or da > 0):
        up = vol[ua + 1] if ua < rows - 1 else -1.0
        dn = vol[da - 1] if da > 0 else -1.0
        if up >= dn:
            ua += 1
            acc += up
        else:
            da -= 1
            acc += dn
    return lo + (pr + 0.5) * row, lo + (ua + 1) * row, lo + da * row


def day_profiles(f):
    """{gold day: (poc, vah, val, closedOutside)} built from the PRIOR gold day's candles."""
    h, l, c = f["h"], f["l"], f["c"]
    out, prev = {}, None
    for k in f["dkeys"]:
        idx = f["days"][k]
        if prev is not None and len(prev) >= 150:
            poc, vah, val = profile(h, l, c, prev)
            cl = c[prev[-1]]
            out[k] = (poc, vah, val, 1 if cl > vah else -1 if cl < val else 0)
        prev = idx
    return out


def _stops(f, j, d, ext, s):
    """Market entry at candle j's close: (entry, stop) with the stop beyond `ext` by $0.40 and at least $1.50 away."""
    c = f["c"][j]
    if d == 1:
        return c + s, min(ext - BUF, c - MIN_STOP)
    return c, max(ext + BUF + s, c + s + MIN_STOP)


def vp_poc(f, s=SPREAD, filt=True, P=None):
    P = P or day_profiles(f)
    o, h, l, c, kz, bias = f["o"], f["h"], f["l"], f["c"], f["kz"], f["bias"]
    out = []
    for k, (poc, vah, val, outside) in P.items():
        if outside == 0:
            continue
        idx = f["days"][k]
        tj = next((j for j in idx[1:] if l[j] <= poc <= h[j]), None)
        if tj is None or c[tj - 1] == poc:
            continue
        d = 1 if c[tj - 1] > poc else -1
        last = min(tj + 6, idx[-1])
        ej = None
        for q in range(tj, last + 1):
            eng = d * (c[q] - o[q]) > 0 and d * (c[q - 1] - o[q - 1]) < 0 and \
                (o[q] <= c[q - 1] and c[q] >= o[q - 1] if d == 1 else o[q] >= c[q - 1] and c[q] <= o[q - 1])
            if eng:
                ej = q
                break
            wick = (l[q] < poc < c[q]) if d == 1 else (h[q] > poc > c[q])
            if wick and q + 2 <= last and d * (c[q + 1] - o[q + 1]) > 0 and d * (c[q + 2] - o[q + 2]) > 0:
                ej = q + 2
                break
        if ej is None or f["day_end"][ej] or (filt and (not kz[ej] or bias[ej] != d)):
            continue
        ext = l[tj:ej + 1].min() if d == 1 else h[tj:ej + 1].max()
        entry, sl = _stops(f, ej, d, ext, s)
        t = _trade(f, ej, d, entry, sl, 2.0, None, s, False, "VP_POC" if filt else "VP_POC_NOFILTER",
                   "prior POC bounce")
        if t:
            out.append(t)
    return out


def vp_rev(f, s=SPREAD, P=None):
    P = P or day_profiles(f)
    h, l, c, kz = f["h"], f["l"], f["c"], f["kz"]
    out = []
    for k, (poc, vah, val, _) in P.items():
        for j in f["days"][k]:
            if not kz[j]:
                continue
            d = -1 if (h[j] > vah and c[j] < vah) else 1 if (l[j] < val and c[j] > val) else 0
            if d:
                entry, sl = _stops(f, j, d, l[j] if d == 1 else h[j], s)
                t = _trade(f, j, d, entry, sl, 2.0, None, s, False, "VP_REV", "value-area rejection")
                if t:
                    out.append(t)
                break
    return out


def vp_brk(f, s=SPREAD, P=None):
    P = P or day_profiles(f)
    h, l, c, kz, bias = f["h"], f["l"], f["c"], f["kz"], f["bias"]
    out = []
    for k, (poc, vah, val, _) in P.items():
        for j in f["days"][k][1:]:
            if not kz[j]:
                continue
            d = 1 if (c[j] > vah >= c[j - 1]) else -1 if (c[j] < val <= c[j - 1]) else 0
            if d:
                if bias[j] == d:
                    entry, sl = _stops(f, j, d, l[j] if d == 1 else h[j], s)
                    t = _trade(f, j, d, entry, sl, 2.0, None, s, False, "VP_BRK", "value-area breakout")
                    if t:
                        out.append(t)
                break
    return out


def vp_80(f, s=SPREAD, P=None):
    P = P or day_profiles(f)
    o, c, nym = f["o"], f["c"], f["nym"]
    out = []
    for k, (poc, vah, val, _) in P.items():
        idx = f["days"][k]
        j0 = next((j for j in idx if nym[j] == 120), None)
        if j0 is None:
            continue
        side = 1 if o[j0] > vah else -1 if o[j0] < val else 0
        if side == 0:
            continue
        cnt, ej = 0, None
        for j in idx[idx >= j0]:
            if nym[j] >= 12 * 60:
                break
            if nym[j] % 15 != 10:          # the M5 candle that closes an M15 candle
                continue
            inside = val <= c[j] <= vah
            if inside:
                cnt += 1
                if cnt == 4:
                    ej = j
                    break
            elif cnt > 0:
                break                       # closed back outside before acceptance: cancelled
        if ej is None:
            continue
        d = -side
        tgt = val if d == -1 else vah
        entry, sl = (c[ej], vah + BUF + s) if d == -1 else (c[ej] + s, val - BUF)
        if d == 1:
            sl = min(sl, c[ej] - MIN_STOP)
        else:
            sl = max(sl, c[ej] + s + MIN_STOP)
        risk = abs(entry - sl)
        if d * (tgt - entry) <= 0 or risk <= 0:
            continue
        t = _trade(f, ej, d, entry, sl, abs(tgt - entry) / risk, None, s, False, "VP_80", "80% rule")
        if t:
            out.append(t)
    return out


def families_vp(f):
    P = day_profiles(f)
    return {
        "VP_POC": lambda f, s: vp_poc(f, s, True, P),
        "VP_POC_NOFILTER": lambda f, s: vp_poc(f, s, False, P),
        "VP_REV": lambda f, s: vp_rev(f, s, P),
        "VP_BRK": lambda f, s: vp_brk(f, s, P),
        "VP_80": lambda f, s: vp_80(f, s, P),
    }
