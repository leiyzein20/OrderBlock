"""Addendum L (prereg_v4.md): volume rules. XAU/USD has no volume, so volume is GLD's (SPDR Gold Shares, US exchange)
5-minute and 1-minute regular-hours volume, matched to the XAU/USD candle with the same UTC open time."""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

from .families2 import SPREAD, _trade
from .families_mtf import _htf_trends, combo
from .families_rev import rev_raw
from .families_scalp3 import _ok_time
from .families_vp import _stops

HERE = os.path.dirname(os.path.abspath(__file__))
D5 = os.path.normpath(os.path.join(HERE, "..", "data", "gld_m5_utc.csv"))
D1 = os.path.normpath(os.path.join(HERE, "..", "data", "gld_m1_utc.csv"))
EPOCH = pd.Timestamp(0, tz="UTC")
BIN = 0.50


def _mins(idx):
    return ((idx - EPOCH) // pd.Timedelta(minutes=1)).to_numpy().astype(np.int64)


def vol_features(f):
    """f['gv'] GLD volume, f['rvt'] same-clock-slot relative volume, f['dr'] 1-minute delta ratio, f['gsess'] GLD
    session date (NaN / -1 where GLD is not trading)."""
    if "rvt" in f:
        return f
    n = len(f["c"])
    pos = pd.Series(np.arange(n), index=f["tmin"])
    g = pd.read_csv(D5)
    g.index = pd.to_datetime(g["time_utc"], utc=True)
    ny = g.index.tz_convert("America/New_York")
    g["slot"] = ny.hour * 60 + ny.minute
    g["v"] = g["volume"].astype(float)
    base = g.groupby("slot")["v"].transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean())
    g["rvt"] = np.where(base > 0, g["v"] / base, np.nan)
    sess = pd.Series(ny.date, index=g.index).map(lambda d: d.toordinal()).to_numpy()
    m = _mins(g.index)
    j = pos.reindex(m).to_numpy()
    ok = ~np.isnan(j)
    jj = j[ok].astype(int)
    gv = np.full(n, np.nan)
    rvt = np.full(n, np.nan)
    gs = np.full(n, -1, dtype=np.int64)
    gv[jj] = g["v"].to_numpy()[ok]
    rvt[jj] = g["rvt"].to_numpy()[ok]
    gs[jj] = sess[ok]
    dr = np.full(n, np.nan)
    if os.path.exists(D1):
        q = pd.read_csv(D1)
        o, c, v = q["open"].to_numpy(float), q["close"].to_numpy(float), q["volume"].to_numpy(float)
        prev = np.r_[np.nan, c[:-1]]
        w = np.where(c > o, 1.0, np.where(c < o, 0.0, np.where(c > prev, 1.0, np.where(c < prev, 0.0, 0.5))))
        t1 = _mins(pd.to_datetime(q["time_utc"], utc=True))
        b = pd.DataFrame({"k": t1 - t1 % 5, "up": v * w, "dn": v * (1 - w), "one": 1})
        a = b.groupby("k").sum()
        a = a[(a["one"] == 5) & (a["up"] + a["dn"] > 0)]
        jd = pos.reindex(a.index.to_numpy()).to_numpy()
        okd = ~np.isnan(jd)
        dr[jd[okd].astype(int)] = ((a["up"] - a["dn"]) / (a["up"] + a["dn"])).to_numpy()[okd]
    f.update(gv=gv, rvt=rvt, dr=dr, gsess=gs)
    return f


def _run(f, sigs, s, fam, why):
    out, busy = [], -1
    for j, d, ref in sorted(sigs, key=lambda x: x[0]):
        if j <= busy:
            continue
        entry, sl = _stops(f, j, d, ref, s)
        t = _trade(f, j, d, entry, sl, 2.0, int(f["tmin"][j] + 240), s, False, fam, why)
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


def _LH(f, j):
    return f["l"][j - 48:j - 2].min(), f["h"][j - 48:j - 2].max()


def _mx(r, j):
    a = r[j - 1:j + 1]
    a = a[~np.isnan(a)]
    return a.max() if len(a) else np.nan


# ---------------------------------------------------------------- rows 1-4: Addendum K bait reversal + volume
def k_rows(f, s, kind, fam):
    vol_features(f)
    if "_rev" not in f:
        f["_rev"] = rev_raw(f)
    T = _htf_trends(f)["H1"]
    rvt, dr = f["rvt"], f["dr"]
    sig = []
    for j, d, m in f["_rev"]:
        if T[j] != d or np.isnan(rvt[j]):
            continue
        mx = _mx(rvt, j)
        if kind == "VHI" and not mx >= 1.5:
            continue
        if kind == "VLO" and not mx < 1.0:
            continue
        if kind == "DLT" and not (d * dr[j] >= 0.2):
            continue
        sig.append((j, d, m))
    return _run(f, sig, s, fam, "bait reversal + volume")


# ---------------------------------------------------------------- rows 5-10
def bar_rows(f, s, kind, fam, h1=False):
    vol_features(f)
    o, h, l, c, A14 = f["o"], f["h"], f["l"], f["c"], f["atr"]
    rvt, dr = f["rvt"], f["dr"]
    T = _htf_trends(f)["H1"]
    sig = []
    for j in np.flatnonzero(~np.isnan(rvt)):
        if j < 50 or not _ok_time(f, j):
            continue
        A = A14[j - 1]
        rg = h[j] - l[j]
        if np.isnan(A) or A <= 0 or rg <= 0:
            continue
        L, H = _LH(f, j)
        r = rvt[j]
        b = s_ = False
        if kind == "CLX" and r >= 3:
            b = l[j] <= L + 0.5 * A and c[j] >= l[j] + 0.6 * rg
            s_ = h[j] >= H - 0.5 * A and c[j] <= h[j] - 0.6 * rg
        elif kind == "ABS" and r >= 2 and rg <= 0.6 * A:
            mid = (h[j] + l[j]) / 2
            b = l[j] <= L + 0.5 * A and c[j] >= mid
            s_ = h[j] >= H - 0.5 * A and c[j] <= mid
        elif kind == "DLT" and not np.isnan(dr[j]):
            b = l[j] < L < c[j] and dr[j] >= 0.3
            s_ = h[j] > H > c[j] and dr[j] <= -0.3
        elif kind in ("BRK", "VBRK") and (kind == "BRK" or r >= 2) and abs(c[j] - o[j]) >= 0.5 * rg:
            b = c[j] > h[j - 12:j].max() and T[j] == 1
            s_ = c[j] < l[j - 12:j].min() and T[j] == -1
        if b == s_:
            continue
        d = 1 if b else -1
        if h1 and T[j] != d:
            continue
        sig.append((j, d, l[j] if d == 1 else h[j]))
    return _run(f, sig, s, fam, kind)


# ---------------------------------------------------------------- rows 11-12: previous GLD session value area
def profiles(f):
    """{session: (VAL, VAH, POC, first candle after the session, last candle of the next session)}"""
    if "_vp" in f:
        return f["_vp"]
    vol_features(f)
    h, l, gv, gs = f["h"], f["l"], f["gv"], f["gsess"]
    idx = np.flatnonzero((gs >= 0) & ~np.isnan(gv))
    sessions = {}
    for j in idx:
        sessions.setdefault(int(gs[j]), []).append(j)
    keys = sorted(sessions)
    out = {}
    for a, k in enumerate(keys):
        js = sessions[k]
        acc = {}
        for j in js:
            b0, b1 = int(np.floor(l[j] / BIN)), int(np.floor(h[j] / BIN))
            share = gv[j] / (b1 - b0 + 1)
            for b in range(b0, b1 + 1):
                acc[b] = acc.get(b, 0.0) + share
        if not acc:
            continue
        lo, hi = min(acc), max(acc)
        vol = np.array([acc.get(b, 0.0) for b in range(lo, hi + 1)])
        tot = vol.sum()
        if tot <= 0:
            continue
        p = int(np.argmax(vol))
        u = dn = p
        got = vol[p]
        while got < 0.7 * tot and (u < len(vol) - 1 or dn > 0):
            up_v = vol[u + 1] if u < len(vol) - 1 else -1
            dn_v = vol[dn - 1] if dn > 0 else -1
            if up_v >= dn_v:
                u += 1
                got += vol[u]
            else:
                dn -= 1
                got += vol[dn]
        start = js[-1] + 1
        end = sessions[keys[a + 1]][-1] if a + 1 < len(keys) else len(h) - 1
        out[k] = ((lo + dn) * BIN, (lo + u + 1) * BIN, (lo + p + 0.5) * BIN, start, end)
    f["_vp"] = out
    return out


def vp_row(f, s, fam, h1=False):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    n = len(c)
    T = _htf_trends(f)["H1"]
    sig = []
    for val, vah, _poc, a, b in profiles(f).values():
        for lvl, d in ((val, 1), (vah, -1)):
            for k in range(max(a, 1), min(b, n - 1) + 1):
                hit = (l[k] <= lvl < c[k - 1]) if d == 1 else (h[k] >= lvl > c[k - 1])
                if not hit:
                    continue
                for q in range(k, min(k + 5, n - 1) + 1):
                    ok = (c[q] > o[q] and c[q] > lvl) if d == 1 else (c[q] < o[q] and c[q] < lvl)
                    if ok and _ok_time(f, q) and (not h1 or T[q] == d):
                        ref = l[k:q + 1].min() if d == 1 else h[k:q + 1].max()
                        sig.append((q, d, ref))
                        break
                break
    return _run(f, sig, s, fam, "value-area rejection")


# ---------------------------------------------------------------- rows 13-15: the Scalper default system
def sys_row(f, s, kind, fam):
    vol_features(f)
    rvt = f["rvt"]
    out = []
    for t in combo(f, s, 2, fam, ("H1", "H1")):
        r = rvt[t["i"] - 1]
        if np.isnan(r) or (kind == "VHI" and not r >= 1.5) or (kind == "VLO" and not r < 1.0):
            continue
        out.append(t)
    return out


def families_vol():
    S = SPREAD
    return {
        "L_K_RTH": lambda f, s=S: k_rows(f, s, "RTH", "L_K_RTH"),
        "L_K_VHI": lambda f, s=S: k_rows(f, s, "VHI", "L_K_VHI"),
        "L_K_VLO": lambda f, s=S: k_rows(f, s, "VLO", "L_K_VLO"),
        "L_K_DLT": lambda f, s=S: k_rows(f, s, "DLT", "L_K_DLT"),
        "L_CLX": lambda f, s=S: bar_rows(f, s, "CLX", "L_CLX"),
        "L_CLX_H1": lambda f, s=S: bar_rows(f, s, "CLX", "L_CLX_H1", True),
        "L_ABS": lambda f, s=S: bar_rows(f, s, "ABS", "L_ABS"),
        "L_DLT_SW": lambda f, s=S: bar_rows(f, s, "DLT", "L_DLT_SW"),
        "L_BRK": lambda f, s=S: bar_rows(f, s, "BRK", "L_BRK"),
        "L_VBRK": lambda f, s=S: bar_rows(f, s, "VBRK", "L_VBRK"),
        "L_VP": lambda f, s=S: vp_row(f, s, "L_VP"),
        "L_VP_H1": lambda f, s=S: vp_row(f, s, "L_VP_H1", True),
        "L_SYS_RTH": lambda f, s=S: sys_row(f, s, "RTH", "L_SYS_RTH"),
        "L_SYS_VHI": lambda f, s=S: sys_row(f, s, "VHI", "L_SYS_VHI"),
        "L_SYS_VLO": lambda f, s=S: sys_row(f, s, "VLO", "L_SYS_VLO"),
    }
