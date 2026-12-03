"""Addendum G (prereg_v4.md): setups from the user's documents and transcripts that had never been tested with the
controls — order-block / zone chains (SET-OB, SD-C, Smart Risk A / B / C) with an MSS or IFVG trigger, the first
4-hour range false breakout, the three-line strike and the 9 SMA pullback — and the H1-only trend filter."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import resample
from .families2 import SPREAD, _trade
from .families_mtf import _htf_trends, combo, mtf
from .families_scalp3 import _ok_time, _rsi
from .families_vp import _stops
from .features import pivots

NAN = float("nan")


# ---------------------------------------------------------------- Part 1: zone chains
def _htf(f, rule, mins):
    key = ("htf", rule)
    if key not in f:
        x = resample(f["df"], rule)
        close_t = x.index + pd.Timedelta(minutes=mins)
        m5_close = f["df"].index + pd.Timedelta(minutes=5)
        pos = np.searchsorted(close_t.values, m5_close.values, side="right") - 1
        f[key] = (x, pos)
    return f[key]


def htf_zones(f, rule, mins, kind):
    """Zones made by HTF breaks of structure. kind: A (leg swept the previous swing; OB), OB (any BOS; OB),
    B (2nd BOS in a row; OB), C (CHoCH = a BOS after 3 opposite BOS; FVG of the leg).
    Returns [(p, d, prox, dist)]: HTF candle of the BOS, direction, proximal edge (tapped), distal edge (stop side)."""
    x, _ = _htf(f, rule, mins)
    O, H, L, C = (x[k].to_numpy() for k in ("open", "high", "low", "close"))
    n = len(C)
    sh, sl = pivots(H, L, 2)
    last_sh = last_sl = NAN
    sh_used = sl_used = True
    sh_asof = np.full(n, np.nan)
    sl_asof = np.full(n, np.nan)
    hist, zones = [], []
    for p in range(n):
        for d in (1, -1):
            lvl, used = (last_sh, sh_used) if d == 1 else (last_sl, sl_used)
            if np.isnan(lvl) or used or d * (C[p] - lvl) <= 0:
                continue
            if d == 1:
                sh_used = True
            else:
                sl_used = True
            z = _make(O, H, L, C, p, d, kind, hist, sh_asof, sl_asof)
            hist.append(d)
            if z:
                zones.append(z)
        if not np.isnan(sh[p]):
            last_sh, sh_used = sh[p], False
        if not np.isnan(sl[p]):
            last_sl, sl_used = sl[p], False
        sh_asof[p], sl_asof[p] = last_sh, last_sl
    return zones


def _make(O, H, L, C, p, d, kind, hist, sh_asof, sl_asof):
    lo = max(0, p - 10)
    k = lo + int(np.argmin(L[lo:p + 1]) if d == 1 else np.argmax(H[lo:p + 1]))
    if kind == "A":
        ref = sl_asof[k - 1] if d == 1 else sh_asof[k - 1]
        if k < 1 or np.isnan(ref) or d * (ref - (L[k] if d == 1 else H[k])) <= 0:
            return None
    if kind == "B" and not (hist and hist[-1] == d):
        return None
    if kind == "C" and not (len(hist) >= 3 and all(v == -d for v in hist[-3:])):
        return None
    if kind == "C":
        for q in range(k + 2, p + 1):
            if d == 1 and L[q] > H[q - 2]:
                return (p, d, L[q], H[q - 2])
            if d == -1 and H[q] < L[q - 2]:
                return (p, d, H[q], L[q - 2])
        return None
    for q in range(k, max(-1, k - 4), -1):
        if d == 1 and C[q] < O[q]:
            return (p, d, H[q], L[k])
        if d == -1 and C[q] > O[q]:
            return (p, d, L[q], H[k])
    return None


def zone_chain(f, s=SPREAD, rule="15min", mins=15, kind="OB", trig="MSS", depth=0.0, fam=""):
    zones = htf_zones(f, rule, mins, kind)
    _, pos = _htf(f, rule, mins)
    life = 96 if mins == 15 else 288
    h, l, c = f["h"], f["l"], f["c"]
    sh5, sl5 = f["sh5"], f["sl5"]
    n = len(c)
    act = {}
    for z in zones:
        i0 = int(np.searchsorted(pos, z[0], side="left")) + 1
        if i0 < n:
            act.setdefault(i0, []).append(z)
    cur = {1: None, -1: None}
    fvg = {1: NAN, -1: NAN}       # bull setup: top of the latest bearish FVG; bear setup: bottom of the latest bullish FVG
    last_sh = last_sl = NAN
    out, busy = [], -1
    for i in range(n):
        for _, d, prox, dist in act.get(i, []):
            cur[d] = {"prox": prox, "dist": dist, "end": i + life, "tap": None, "ext": NAN, "wend": -1}
            fvg[d] = NAN
        for d in (1, -1):
            z = cur[d]
            if z is None:
                continue
            if z["tap"] is None:
                if i > z["end"] or d * (c[i] - z["dist"]) < 0:
                    cur[d] = None
                    continue
                lvl = z["prox"] - d * depth * abs(z["prox"] - z["dist"])
                if not (l[i] <= lvl if d == 1 else h[i] >= lvl):
                    continue
                z["tap"], z["ext"], z["wend"] = i, (l[i] if d == 1 else h[i]), i + 11
            else:
                z["ext"] = min(z["ext"], l[i]) if d == 1 else max(z["ext"], h[i])
            if d * (c[i] - z["dist"]) < 0:
                cur[d] = None
                continue
            if trig == "MSS":
                ref = last_sh if d == 1 else last_sl
                fire = not np.isnan(ref) and d * (c[i] - ref) > 0 and d * (c[i - 1] - ref) <= 0
            else:
                ref = fvg[d]
                fire = not np.isnan(ref) and d * (c[i] - ref) > 0
            if fire:
                cur[d] = None
                if i > busy and _ok_time(f, i):
                    entry, sl = _stops(f, i, d, z["ext"], s)
                    t = _trade(f, i, d, entry, sl, 2.0, int(f["tmin"][i] + 240), s, False, fam, kind + " " + trig)
                    if t:
                        out.append(t)
                        busy = t["exit_i"]
            elif i >= z["wend"]:
                cur[d] = None
        if not np.isnan(fvg[1]) and c[i] > fvg[1]:
            fvg[1] = NAN
        if not np.isnan(fvg[-1]) and c[i] < fvg[-1]:
            fvg[-1] = NAN
        if i >= 2:
            if cur[1] is not None and h[i] < l[i - 2]:
                fvg[1] = l[i - 2]
            if cur[-1] is not None and l[i] > h[i - 2]:
                fvg[-1] = h[i - 2]
        if not np.isnan(sh5[i]):
            last_sh = sh5[i]
        if not np.isnan(sl5[i]):
            last_sl = sl5[i]
    return out


# ---------------------------------------------------------------- Part 2: transcript setups
def four_hr(f, s=SPREAD, h1=False, fam="G_4HR"):
    h, l, c, nym = f["h"], f["l"], f["c"], f["nym"]
    T = _htf_trends(f) if h1 else None
    out, busy = [], -1
    for k in f["dkeys"]:
        idx = f["days"][k]
        m = nym[idx]
        r = idx[(m >= 0) & (m < 240)]
        if len(r) < 44:
            continue
        rh, rl = h[r].max(), l[r].min()
        arm, ext = 0, NAN
        for j in idx[(m >= 240) & (m < 16 * 60 + 55)]:
            if arm != 0:
                ext = max(ext, h[j]) if arm == 1 else min(ext, l[j])
            if c[j] > rh:
                if arm != 1:
                    arm, ext = 1, h[j]
            elif c[j] < rl:
                if arm != -1:
                    arm, ext = -1, l[j]
            elif arm != 0 and rl < c[j] < rh:
                d = -arm
                if j > busy and _ok_time(f, j) and (T is None or T["H1"][j] == d):
                    entry, sl = _stops(f, j, d, ext, s)
                    t = _trade(f, j, d, entry, sl, 2.0, None, s, False, fam, "4-hour range fake breakout")
                    if t:
                        out.append(t)
                        busy = t["exit_i"]
                arm, ext = 0, NAN
    return out


def _rma(x, n):
    return pd.Series(x).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()


def three_ls(f, s=SPREAD, fam="G_3LS"):
    o, h, l, c, a = f["o"], f["h"], f["l"], f["c"], f["atr"]
    s21, s50, s200 = _rma(c, 21), _rma(c, 50), _rma(c, 200)
    rsi = _rsi(c, 14)
    out, busy = [], -1
    for i in range(215, len(c)):
        if np.isnan(a[i]):
            continue
        up = (s21[i] > s50[i] > s200[i] and c[i] > s200[i] and s50[i] > s50[i - 12] and s21[i] - s50[i] > 0.25 * a[i]
              and s50[i] - s200[i] > 0.25 * a[i] and rsi[i] > 50)
        dn = (s21[i] < s50[i] < s200[i] and c[i] < s200[i] and s50[i] < s50[i - 12] and s50[i] - s21[i] > 0.25 * a[i]
              and s200[i] - s50[i] > 0.25 * a[i] and rsi[i] < 50)
        d = 0
        if (up and all(c[q] < o[q] for q in (i - 3, i - 2, i - 1)) and c[i - 3] > c[i - 2] > c[i - 1] and c[i] > o[i]
                and o[i] <= c[i - 1] and c[i] >= c[i - 1] + 0.5 * (o[i - 3] - c[i - 1])):
            d = 1
        elif (dn and all(c[q] > o[q] for q in (i - 3, i - 2, i - 1)) and c[i - 3] < c[i - 2] < c[i - 1] and c[i] < o[i]
              and o[i] >= c[i - 1] and c[i] <= c[i - 1] - 0.5 * (c[i - 1] - o[i - 3])):
            d = -1
        if d == 0 or i <= busy or not _ok_time(f, i):
            continue
        rng = h[i] - l[i]
        if d == 1:
            entry, sl = c[i] + s, min(c[i] - 2 * rng, c[i] - 1.50)
        else:
            entry, sl = c[i], max(c[i] + s + 2 * rng, c[i] + s + 1.50)
        t = _trade(f, i, d, entry, sl, 1.0, int(f["tmin"][i] + 30), s, False, fam, "three-line strike")
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


def nine_ma(f, s=SPREAD, fam="G_9MA"):
    o, h, l, c, nym = f["o"], f["h"], f["l"], f["c"], f["nym"]
    m9 = pd.Series(c).rolling(9).mean().to_numpy()
    m50 = pd.Series(c).rolling(50).mean().to_numpy()
    out, busy = [], -1
    for i in range(55, len(c)):
        if not (180 <= nym[i] < 720) or i <= busy:
            continue
        body = abs(c[i] - o[i])
        lw, uw = min(o[i], c[i]) - l[i], h[i] - max(o[i], c[i])
        d = 0
        if (m9[i] > m9[i - 3] and m9[i] > m50[i] and c[i] > m50[i] and l[i] <= m9[i] < c[i]
                and ((c[i - 1] < o[i - 1] and o[i] <= c[i - 1] and c[i] >= o[i - 1]) or (lw >= 2 * body and uw <= body))):
            d = 1
        elif (m9[i] < m9[i - 3] and m9[i] < m50[i] and c[i] < m50[i] and h[i] >= m9[i] > c[i]
              and ((c[i - 1] > o[i - 1] and o[i] >= c[i - 1] and c[i] <= o[i - 1]) or (uw >= 2 * body and lw <= body))):
            d = -1
        if d == 0:
            continue
        entry, sl = _stops(f, i, d, l[i] if d == 1 else h[i], s)
        t = _trade(f, i, d, entry, sl, 1.0, int(f["tmin"][i] + 120), s, False, fam, "9 SMA pullback")
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


# ---------------------------------------------------------------- the Addendum G rows
def families_g():
    Z = lambda rule, mins, kind, trig, depth, nm: (
        lambda f, s=SPREAD: zone_chain(f, s, rule, mins, kind, trig, depth, nm))
    return {
        "G_A_OB15_IFVG": Z("15min", 15, "A", "IFVG", 0.0, "G_A_OB15_IFVG"),
        "G_A_OB15_MSS": Z("15min", 15, "A", "MSS", 0.0, "G_A_OB15_MSS"),
        "G_OB15_MSS": Z("15min", 15, "OB", "MSS", 0.0, "G_OB15_MSS"),
        "G_B_OBH1_MSS": Z("1h", 60, "B", "MSS", 0.3, "G_B_OBH1_MSS"),
        "G_C_FVGH1_IFVG": Z("1h", 60, "C", "IFVG", 0.0, "G_C_FVGH1_IFVG"),
        "G_4HR": lambda f, s=SPREAD: four_hr(f, s, False, "G_4HR"),
        "G_4HR_H1": lambda f, s=SPREAD: four_hr(f, s, True, "G_4HR_H1"),
        "G_3LS": lambda f, s=SPREAD: three_ls(f, s, "G_3LS"),
        "G_9MA": lambda f, s=SPREAD: nine_ma(f, s, "G_9MA"),
        "G_BRK_H1C": lambda f, s=SPREAD: mtf(f, s, "BRK", "H", True, "G_BRK_H1C"),
        "G_PULL_H1C": lambda f, s=SPREAD: mtf(f, s, "PULL", "H", True, "G_PULL_H1C"),
        "G_SWEEP_H1C": lambda f, s=SPREAD: mtf(f, s, "SWEEP", "H", True, "G_SWEEP_H1C"),
        "G_R10": lambda f, s=SPREAD: combo(f, s, 2, "G_R10", ("H1", "H1")),
    }
