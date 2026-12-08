"""Addendum T (research/prereg_v4.md): GBPUSD confluence search — 27 entry triggers (RSI, MACD, EMA 9/50, candle
patterns, Bollinger, breakouts, break and retest, liquidity sweep, Wyckoff spring, FVG, order block, support,
trendlines, channel, double bottom, volume profile, tick volume) alone and with one or two of 17 confluences, 4 exits,
on 5 m, 15 m, 1 h and 4 h; plus a confluence-count model and a ridge-regression model of all confluences together.
Three stages: design shortlist → check (with random entries) → one holdout run. Rules frozen in the addendum.

Usage: PYTHONPATH=<repo> python3 -m v4.research.run_gbp4              (reports/gbp_confluence.md / .json)
       PYTHONPATH=<repo> python3 -m v4.research.run_gbp4 --validate   (engine checks only; prints no results)
       PYTHONPATH=<repo> python3 -m v4.research.run_gbp4 --md-only

Details fixed before any result (the addendum leaves them open):
* Stateful triggers (BREAK_RETEST, FVG_RET, OB_RET, DOUBLE_BOTTOM, VA_REENTRY) decide at the first qualifying candle;
  if that candle may not be traded (entry hours) there is no trade and the setup is used up.
* OB_RET: displacement = close − the open 3 candles earlier (candles t−3 … t); order block = the last bearish candle
  among t−8 … t−4. A candle "trades into" a zone when its low reaches the zone's top; F13 = the candle overlaps a live
  zone before it is used up.
* BB_SQUEEZE_BO band width = (upper − lower) / |middle|; F8 round numbers are 00 / 50 levels (0.0050 steps).
* Volume profile bins: 1 pip, prices rounded to the nearest pip; ties → the lower bin; value area grows to the fuller
  neighbour (above on ties).
* Everything else as run_gbp3.py (candles, closed higher-timeframe trend, stop fills at the open after gaps, swap).
"""
import gzip
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from numba import njit

from v4.research import run_gbp3 as S
from v4.research.run_gbp import NY, PIP, SEED, ema, log, one_at_a_time, rma, welch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "reports")
DATA = os.path.join(HERE, "data")
COST, COST_HI, SWAP, SWAP_HI = S.COST, S.COST_HI, S.SWAP, S.SWAP_HI
END = S.END
TFS = ["5m", "15m", "1h", "4h"]
HTF = {"5m": "1h", "15m": "1h", "1h": "4h", "4h": "1D"}
CLOCK = {"5m": "5min", "15m": "15min", "1h": "1h"}
INTRA = {"5m", "15m", "1h"}
NMIN = {"5m": 300, "15m": 200, "1h": 100, "4h": 50}
P_VOL = dict(design=("2010-01-01", "2015-01-01"), check=("2015-01-01", "2018-01-01"),
             holdout=("2018-01-01", "2020-03-19"))
PCODE = {"design": 0, "check": 1, "holdout": 2}
INF = float("inf")
TRIG = ["RSI_OS", "RSI_DIV", "MACD_X", "MACD_DIV", "EMA9_50", "ENGULF", "PINBAR", "INSIDE_BO", "MORNSTAR",
        "BB_REENTRY", "BB_SQUEEZE_BO", "DONCH_BO", "BREAK_RETEST", "SWEEP", "SPRING", "FVG_RET", "OB_RET",
        "SR_BOUNCE", "TL_BOUNCE", "TL_BREAK", "CHANNEL", "DOUBLE_BOTTOM"]
VTRIG = ["POC_BOUNCE", "VAL_BOUNCE", "VA_REENTRY", "VOL_BO", "VOL_CLIMAX"]
FILT = ["F1 higher-TF trend", "F2 close>EMA50", "F3 EMA9>EMA50", "F4 close>EMA200", "F5 RSI<=40 lately",
        "F6 RSI>=50", "F7 MACD hist rising", "F8 near support", "F9 lower band touched", "F10 strong bull candle",
        "F11 London/NY hours", "F12 RSI divergence lately", "F13 in FVG/order block", "F14 ADX>=25", "F15 ADX<20",
        "F16 sweep lately", "F17 volume>=1.5x"]
EXITS = [("X1 1.5R", 1.5, 24, ""), ("X2 2R", 2.0, 24, ""), ("X3 3R", 3.0, 24, ""), ("X4 trailing", INF, 100, "trail")]
PRICE_COMBOS = [(-1, -1)] + [(a, -1) for a in range(16)] + [(a, b) for a in range(16) for b in range(a + 1, 16)]
VOL_COMBOS = [(-1, -1)] + [(a, -1) for a in range(17)] + [(a, b) for a in range(17) for b in range(a + 1, 17)]
PV_COMBOS = [(16, -1)] + [(a, 16) for a in range(16)]
SHORTLIST = 50
HOLD_MAX = 10
RIDGE_ALPHA = 100.0


# ── data and candles ──────────────────────────────────────────────────────────────────────────────────────────
_C = {}


def load_oanda_vol():
    if "ov" not in _C:
        df = pd.read_csv(S.OA5)
        df.index = pd.to_datetime(df.pop("time_utc"), format="%Y-%m-%dT%H:%M:%SZ", utc=True)
        df = df[~df.index.duplicated(keep="last")].sort_index()
        ny = df.index.tz_convert(NY)
        dow, hr = ny.dayofweek, ny.hour
        df = df[~((dow == 5) | ((dow == 4) & (hr >= 17)) | ((dow == 6) & (hr < 17)))]
        _C["ov"] = df[df.index >= pd.Timestamp("2009-01-01", tz="UTC")]
    return _C["ov"]


def sources(tf, track):
    """[(name, 5-minute candles, periods)]: discovery frame first, then (optionally) a separate holdout frame."""
    if track == "volume":
        return [("Oanda (tick volume)", load_oanda_vol(), P_VOL)]
    if tf == "4h":
        return [("Oanda + Twelve Data", S.spliced(), S.P_LONG)]
    return [("Twelve Data", S.load(S.TW5), S.P_TW), ("Oanda", S.load(S.OA5, "2009-01-01"), S.P_OA)]


def fxday(ns):
    wall = pd.DatetimeIndex(ns).tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
    return wall.floor("1D").to_numpy().astype("datetime64[D]")


def candles(df, tf):
    """As run_gbp3.candles (clock candles up to 1 h; 4 h blocks / days / weeks of the forex day) plus tick volume."""
    idx = df.index
    if tf in CLOCK:
        key = idx.floor(CLOCK[tf]).as_unit("ns").asi8
    else:
        sh = idx.tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
        k = sh.floor("4h") if tf == "4h" else sh.floor("1D")
        key = k.as_unit("ns").asi8
    assert np.all(np.diff(key) >= 0)
    br = np.r_[0, np.nonzero(key[1:] != key[:-1])[0] + 1]
    last = np.r_[br[1:] - 1, len(key) - 1]
    O, H, L, C = (df[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    out = dict(o=O[br], h=np.maximum.reduceat(H, br), l=np.minimum.reduceat(L, br), c=C[last])
    if "volume" in df:
        out["v"] = np.add.reduceat(df["volume"].to_numpy(float), br)
    kb = key[br]
    if tf in CLOCK:
        out["t"] = kb
        out["te"] = kb + pd.Timedelta(CLOCK[tf]).value
    else:
        kw = pd.DatetimeIndex(kb)
        sw = kw - pd.Timedelta(hours=7)
        ew = sw + pd.Timedelta(hours=4) if tf == "4h" else kw + pd.Timedelta(hours=17)
        out["t"] = sw.tz_localize(NY, ambiguous="raise", nonexistent="raise").tz_convert("UTC").as_unit("ns").asi8
        out["te"] = pd.DatetimeIndex(ew).tz_localize(NY, ambiguous="raise", nonexistent="raise").tz_convert(
            "UTC").as_unit("ns").asi8
    return out


# ── indicators ────────────────────────────────────────────────────────────────────────────────────────────────
def rsi(c, n=14):
    d = np.diff(c, prepend=c[0])
    g, lo = rma(np.maximum(d, 0), n), rma(np.maximum(-d, 0), n)
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(lo == 0, 100.0, 100 - 100 / (1 + g / lo))


def adx(h, l, c, n=14):
    up, dn = np.diff(h, prepend=h[0]), -np.diff(l, prepend=l[0])
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    atr_, p, m = rma(tr, n), rma(pdm, n), rma(mdm, n)
    with np.errstate(divide="ignore", invalid="ignore"):
        pdi, mdi = 100 * p / atr_, 100 * m / atr_
        dx = np.where(pdi + mdi > 0, 100 * np.abs(pdi - mdi) / (pdi + mdi), 0.0)
    dx = np.where(np.isfinite(dx), dx, np.nan)
    out = np.full(len(c), np.nan)
    ok = np.isfinite(dx)
    if ok.sum() > n:
        i0 = np.argmax(ok)
        out[i0:] = rma(dx[i0:], n)
    return out


@njit(cache=True)
def day_profiles(lo_i, hi_i, vol, starts, ends):
    """Per day: POC, VAL, VAH (prices) from 1-pip bins (ints)."""
    nd = len(starts)
    poc = np.full(nd, np.nan)
    val = np.full(nd, np.nan)
    vah = np.full(nd, np.nan)
    for d in range(nd):
        s, e = starts[d], ends[d]
        pmin, pmax = lo_i[s], hi_i[s]
        for i in range(s, e):
            pmin = min(pmin, lo_i[i])
            pmax = max(pmax, hi_i[i])
        m = pmax - pmin + 1
        if m <= 0 or m > 20000:
            continue
        hist = np.zeros(m)
        for i in range(s, e):
            k = hi_i[i] - lo_i[i] + 1
            if k <= 0:
                continue
            w = vol[i] / k
            for b in range(lo_i[i] - pmin, hi_i[i] - pmin + 1):
                hist[b] += w
        tot = hist.sum()
        if tot <= 0:
            continue
        pk = 0
        for b in range(m):
            if hist[b] > hist[pk]:
                pk = b
        a, z, acc = pk, pk, hist[pk]
        while acc < 0.7 * tot:
            upv = hist[z + 1] if z + 1 < m else -1.0
            dnv = hist[a - 1] if a > 0 else -1.0
            if upv < 0 and dnv < 0:
                break
            if upv >= dnv:
                z += 1
                acc += upv
            else:
                a -= 1
                acc += dnv
        poc[d] = (pmin + pk) * 1e-4
        val[d] = (pmin + a - 0.5) * 1e-4
        vah[d] = (pmin + z + 0.5) * 1e-4
    return poc, val, vah


def daily_levels(src, with_vol):
    """Per forex day of the 5-minute source: high, low and (optionally) POC / VAL / VAH."""
    fx = fxday(src.index.as_unit("ns").asi8)
    br = np.r_[0, np.nonzero(fx[1:] != fx[:-1])[0] + 1]
    days = fx[br]
    hi = np.maximum.reduceat(src["high"].to_numpy(float), br)
    lo = np.minimum.reduceat(src["low"].to_numpy(float), br)
    out = dict(days=days, hi=hi, lo=lo)
    if with_vol:
        li = np.round(src["low"].to_numpy(float) / PIP).astype(np.int64)
        hi_ = np.round(src["high"].to_numpy(float) / PIP).astype(np.int64)
        ends = np.r_[br[1:], len(fx)]
        out["poc"], out["val"], out["vah"] = day_profiles(li, hi_, src["volume"].to_numpy(float), br, ends)
    return out


def frame(df, tf, periods, with_vol=False):
    K = candles(df, tf)
    H = candles(df, HTF[tf])
    o, h, l, c = K["o"], K["h"], K["l"], K["c"]
    n = len(c)
    f = dict(tf=tf, n=n, t=K["t"], te=K["te"], o=o, h=h, l=l, c=c)
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]
    f["atr"] = rma(tr, 14)
    f["atr100"] = pd.Series(f["atr"]).rolling(100).mean().to_numpy()
    for k in (9, 21, 50, 200):
        f[f"e{k}"] = ema(c, k)
    f["rsi"] = rsi(c)
    f["macd"] = ema(c, 12) - ema(c, 26)
    f["msig"] = ema(f["macd"], 9)
    f["mh"] = f["macd"] - f["msig"]
    f["adx"] = adx(h, l, c)
    s = pd.Series(c)
    mid, sd = s.rolling(20).mean().to_numpy(), s.rolling(20).std(ddof=0).to_numpy()
    f["bmid"], f["bup"], f["blo"] = mid, mid + 2 * sd, mid - 2 * sd
    bbw = (f["bup"] - f["blo"]) / np.abs(mid)
    f["bbw"] = bbw
    f["bbq"] = pd.Series(bbw).rolling(120).quantile(0.2).to_numpy()
    hc = H["c"]
    e20, e50 = ema(hc, 20), ema(hc, 50)
    hup, hdn = (hc > e50) & (e20 > e50), (hc < e50) & (e20 < e50)
    j = np.searchsorted(H["te"], K["te"], side="right") - 1
    jj = np.maximum(j, 0)
    f["up"], f["dn"] = np.where(j >= 0, hup[jj], False), np.where(j >= 0, hdn[jj], False)
    f["hj"], f["H"] = j, H
    wall = pd.DatetimeIndex(K["t"]).tz_localize("UTC").tz_convert(NY)
    m = (wall.hour * 60 + wall.minute).to_numpy().astype(np.int64)
    dow = wall.dayofweek.to_numpy()
    f["ny_min"], f["ny_dow"] = m, dow
    nxt = np.r_[K["t"][1:], K["t"][-1] + 10 ** 18]
    lim = 2 * 3600 * 10 ** 9 if tf in INTRA else 4 * 86400 * 10 ** 9
    f["endb"] = (nxt - K["te"]) > lim
    ok = np.isfinite(f["atr"]) & (f["atr"] > 0)
    if tf in INTRA:
        ok &= ~((m >= 960) & (m < 1140)) & ~((dow == 4) & (m >= 900))
    f["ok"] = ok
    ses = np.full(n, "roll", object)
    ses[(m >= 1140) | (m < 120)] = "Asia"
    ses[(m >= 120) & (m < 480)] = "London"
    ses[(m >= 480) & (m < 720)] = "Overlap"
    ses[(m >= 720) & (m < 1020)] = "NY PM"
    f["ses"] = ses
    tt = pd.DatetimeIndex(K["t"])
    per = np.full(n, "", object)
    for p, (a, b) in periods.items():
        per[(tt >= pd.Timestamp(a)) & (tt < pd.Timestamp(b))] = p
    f["per"] = per
    f["pcode"] = np.array([PCODE.get(x, -1) for x in per], np.int64)
    f["year"] = tt.year.to_numpy()
    f["W_open"], f["W_end"] = S.nights_index(K["t"]), S.nights_index(K["te"])
    fxb = fxday(K["t"])
    f["fx"] = fxb.astype(np.int64)
    D = daily_levels(df, with_vol)
    di = np.searchsorted(D["days"], fxb, side="left") - 1
    okd = di >= 0
    dd = np.maximum(di, 0)
    f["pdh"], f["pdl"] = np.where(okd, D["hi"][dd], np.nan), np.where(okd, D["lo"][dd], np.nan)
    if with_vol:
        f["v"] = K["v"]
        f["vavg"] = pd.Series(K["v"]).shift(1).rolling(20).mean().to_numpy()
        for k in ("poc", "val", "vah"):
            f[k] = np.where(okd, D[k][dd], np.nan)
    f["vol"] = with_vol
    _UID[0] += 1
    f["uid"] = _UID[0]
    return f


# ── scans (long logic on the side's view) ─────────────────────────────────────────────────────────────────────
@njit(cache=True)
def pivots(l, h, k):
    n = len(l)
    pl = np.zeros(n, np.bool_)
    ph = np.zeros(n, np.bool_)
    for p in range(k, n - k):
        a = True
        b = True
        for j in range(1, k + 1):
            if not (l[p] < l[p - j] and l[p] < l[p + j]):
                a = False
            if not (h[p] > h[p - j] and h[p] > h[p + j]):
                b = False
        pl[p] = a
        ph[p] = b
    return pl, ph


@njit(cache=True)
def last_two(piv, k):
    n = len(piv)
    A = np.full(n, -1, np.int64)
    B = np.full(n, -1, np.int64)
    la = -1
    lb = -1
    for t in range(n):
        p = t - k
        if p >= 0 and piv[p]:
            lb = la
            la = p
        A[t] = la
        B[t] = lb
    return A, B


@njit(cache=True)
def div_scan(l, osc, pa, pb, atr, omax, k):
    n = len(l)
    ev = np.zeros(n, np.bool_)
    sl = np.full(n, np.nan)
    for t in range(n):
        p2 = pa[t]
        p1 = pb[t]
        if p2 < 0 or p2 != t - k or p1 < 0:
            continue
        d = p2 - p1
        if 5 <= d <= 50 and l[p2] < l[p1] and osc[p2] > osc[p1] and osc[p2] < omax:
            ev[t] = True
            sl[t] = l[p2] - 0.1 * atr[t]
    return ev, sl


@njit(cache=True)
def retest_scan(h, l, c, lvl, atr):
    n = len(c)
    ev = np.zeros(n, np.bool_)
    sl = np.full(n, np.nan)
    active = False
    L = 0.0
    b = -1
    for t in range(1, n):
        if active:
            if t - b > 12:
                active = False
            elif l[t] <= L + 0.2 * atr[t] and c[t] > L:
                ev[t] = True
                sl[t] = l[t] - 0.1 * atr[t]
                active = False
        H = lvl[t]
        if not np.isnan(H) and c[t] > H and c[t - 1] <= H:
            active = True
            L = H
            b = t
    return ev, sl


@njit(cache=True)
def fvg_scan(o, h, l, c, atr):
    n = len(c)
    ev = np.zeros(n, np.bool_)
    sl = np.full(n, np.nan)
    zin = np.zeros(n, np.bool_)
    live = False
    top = 0.0
    bot = 0.0
    g = -1
    for t in range(2, n):
        if live and t - g > 30:
            live = False
        if live:
            if l[t] <= top and h[t] >= bot:
                zin[t] = True
            if l[t] <= top:
                if c[t] > bot and c[t] > o[t]:
                    ev[t] = True
                    sl[t] = min(l[t], bot) - 0.1 * atr[t]
                live = False
        if l[t] > h[t - 2] and (l[t] - h[t - 2]) >= 0.3 * atr[t]:
            live = True
            top = l[t]
            bot = h[t - 2]
            g = t
    return ev, sl, zin


@njit(cache=True)
def ob_scan(o, h, l, c, atr, lvl):
    n = len(c)
    ev = np.zeros(n, np.bool_)
    sl = np.full(n, np.nan)
    zin = np.zeros(n, np.bool_)
    live = False
    zt = 0.0
    zb = 0.0
    d0 = -1
    for t in range(8, n):
        if live and t - d0 > 50:
            live = False
        if live:
            if l[t] <= zt and h[t] >= zb:
                zin[t] = True
            if l[t] <= zt:
                if c[t] > zb and c[t] > o[t]:
                    ev[t] = True
                    sl[t] = min(l[t], zb) - 0.1 * atr[t]
                live = False
        H = lvl[t]
        if c[t] - o[t - 3] >= 2 * atr[t] and not np.isnan(H) and c[t] > H:
            j = -1
            for i in range(t - 4, t - 9, -1):
                if c[i] < o[i]:
                    j = i
                    break
            if j >= 0:
                live = True
                zt = h[j]
                zb = l[j]
                d0 = t
    return ev, sl, zin


@njit(cache=True)
def sr_scan(o, l, c, atr, piv_lo, pdl, k):
    n = len(c)
    ev = np.zeros(n, np.bool_)
    sl = np.full(n, np.nan)
    near = np.zeros(n, np.bool_)
    lv = np.full(5, np.nan)
    li = np.full(5, -1, np.int64)
    for t in range(n):
        p = t - k
        if p >= 0 and piv_lo[p]:
            for j in range(4, 0, -1):
                lv[j] = lv[j - 1]
                li[j] = li[j - 1]
            lv[0] = l[p]
            li[0] = p
        a = atr[t]
        if np.isnan(a):
            continue
        lo3 = l[t]
        for j in range(max(0, t - 2), t):
            lo3 = min(lo3, l[j])
        hit = False
        for j in range(6):
            if j < 5:
                if li[j] < 0 or t - li[j] > 200:
                    continue
                Sv = lv[j]
            else:
                Sv = pdl[t]
            if np.isnan(Sv):
                continue
            if abs(l[t] - Sv) <= 0.15 * a and c[t] > Sv + 0.1 * a and c[t] > o[t]:
                hit = True
            if (Sv <= l[t] and l[t] - Sv <= 0.5 * a) or (lo3 <= Sv and Sv < c[t]):
                near[t] = True
        R = math.floor(l[t] / 0.005 + 1e-7) * 0.005
        if l[t] - R <= 0.5 * a:
            near[t] = True
        R2 = math.floor(c[t] / 0.005 + 1e-7) * 0.005
        if R2 >= c[t]:
            R2 -= 0.005
        if R2 >= lo3:
            near[t] = True
        if hit:
            ev[t] = True
            sl[t] = l[t] - 0.1 * a
    return ev, sl, near


@njit(cache=True)
def tl_scan(o, h, l, c, atr, pla, plb, pha, phb):
    n = len(c)
    eb = np.zeros(n, np.bool_)
    sb = np.full(n, np.nan)
    ek = np.zeros(n, np.bool_)
    sk = np.full(n, np.nan)
    for t in range(10, n):
        p2 = pla[t]
        p1 = plb[t]
        if p1 >= 0 and l[p2] > l[p1] and t - p2 <= 60:
            L = l[p1] + (l[p2] - l[p1]) * (t - p1) / (p2 - p1)
            if l[t] <= L + 0.1 * atr[t] and c[t] > L and c[t] > o[t]:
                eb[t] = True
                sb[t] = l[t] - 0.1 * atr[t]
        q2 = pha[t]
        q1 = phb[t]
        if q1 >= 0 and h[q2] < h[q1]:
            U = h[q1] + (h[q2] - h[q1]) * (t - q1) / (q2 - q1)
            U1 = h[q1] + (h[q2] - h[q1]) * (t - 1 - q1) / (q2 - q1)
            if c[t - 1] <= U1 and c[t] > U:
                lo = l[t]
                for j in range(t - 9, t):
                    lo = min(lo, l[j])
                ek[t] = True
                sk[t] = lo - 0.1 * atr[t]
    return eb, sb, ek, sk


@njit(cache=True)
def chan_scan(l, c, atr, W):
    n = len(c)
    ev = np.zeros(n, np.bool_)
    sl = np.full(n, np.nan)
    xm = (W - 1) / 2.0
    sxx = 0.0
    for x in range(W):
        sxx += (x - xm) ** 2
    for t in range(W - 1, n):
        ym = 0.0
        for x in range(W):
            ym += c[t - W + 1 + x]
        ym /= W
        sxy = 0.0
        for x in range(W):
            sxy += (x - xm) * (c[t - W + 1 + x] - ym)
        b = sxy / sxx
        a = ym - b * xm
        ss = 0.0
        for x in range(W):
            r = c[t - W + 1 + x] - (a + b * x)
            ss += r * r
        s = math.sqrt(ss / (W - 2))
        lower = a + b * (W - 1) - 2 * s
        if b > 0 and l[t] <= lower and c[t] > lower:
            ev[t] = True
            sl[t] = l[t] - 0.1 * atr[t]
    return ev, sl


@njit(cache=True)
def dbl_scan(h, l, c, atr, pla, plb):
    n = len(c)
    ev = np.zeros(n, np.bool_)
    sl = np.full(n, np.nan)
    fired = -1
    for t in range(n):
        p2 = pla[t]
        p1 = plb[t]
        if p1 < 0 or p2 == fired or t - p2 > 30:
            continue
        d = p2 - p1
        if d < 10 or d > 60 or abs(l[p2] - l[p1]) > 0.3 * atr[p2]:
            continue
        N = h[p1]
        for j in range(p1, p2 + 1):
            N = max(N, h[j])
        if c[t] > N:
            prior = False
            for j in range(p2 + 1, t):
                if c[j] > N:
                    prior = True
                    break
            fired = p2
            if not prior:
                ev[t] = True
                sl[t] = min(l[p1], l[p2]) - 0.1 * atr[t]
    return ev, sl


@njit(cache=True)
def va_scan(o, l, c, atr, val, fx, nymin):
    n = len(c)
    ev = np.zeros(n, np.bool_)
    sl = np.full(n, np.nan)
    dopen = o[0]
    dlo = l[0]
    done = False
    for t in range(1, n):
        if fx[t] != fx[t - 1]:
            dopen = o[t]
            dlo = l[t]
            done = False
        else:
            dlo = min(dlo, l[t])
        if done or np.isnan(val[t]):
            continue
        if dopen < val[t] and nymin[t] >= 120 and nymin[t] < 720 and c[t] > val[t] and c[t - 1] <= val[t]:
            ev[t] = True
            sl[t] = dlo - 0.1 * atr[t]
            done = True
    return ev, sl


def rmin(x, n):
    return pd.Series(x).rolling(n, min_periods=n).min().to_numpy()


def rany(x, n):
    return pd.Series(x.astype(float)).rolling(n, min_periods=1).max().to_numpy() > 0


def view(f, side):
    s = 1.0 if side == 1 else -1.0
    v = dict(side=side)
    if side == 1:
        v.update(o=f["o"], h=f["h"], l=f["l"], c=f["c"], tr=f["up"], bup=f["bup"], blo=f["blo"], pdl=f["pdl"],
                 rsi=f["rsi"])
        if f["vol"]:
            v.update(poc=f["poc"], val=f["val"])
    else:
        v.update(o=-f["o"], h=-f["l"], l=-f["h"], c=-f["c"], tr=f["dn"], bup=-f["blo"], blo=-f["bup"],
                 pdl=-f["pdh"], rsi=100 - f["rsi"])
        if f["vol"]:
            v.update(poc=-f["poc"], val=-f["vah"])
    for k in ("e9", "e21", "e50", "e200", "macd", "msig", "mh", "bmid"):
        v[k] = s * f[k]
    return v


def signals(f, side):
    """Events (bool) and stops for every trigger, and the confluence matrix (n × 17), in the side's view."""
    v = view(f, side)
    o, h, l, c, atr = v["o"], v["h"], v["l"], v["c"], f["atr"]
    n = f["n"]
    K = 3
    pl, ph = pivots(l, h, K)
    pla, plb = last_two(pl, K)
    pha, phb = last_two(ph, K)
    phlvl = np.where(pha >= 0, h[np.maximum(pha, 0)], np.nan)
    pllvl = np.where(pla >= 0, l[np.maximum(pla, 0)], np.nan)
    rng = h - l
    body = np.abs(c - o)
    lw = np.minimum(o, c) - l
    prev = lambda x: np.r_[np.nan, x[:-1]]
    E = {}
    E["RSI_OS"] = ((prev(v["rsi"]) < 30) & (v["rsi"] >= 30), rmin(l, 5) - 0.1 * atr)
    E["RSI_DIV"] = div_scan(l, v["rsi"], pla, plb, atr, 40.0, K)
    E["MACD_X"] = ((prev(v["macd"]) <= prev(v["msig"])) & (v["macd"] > v["msig"]), rmin(l, 5) - 0.1 * atr)
    E["MACD_DIV"] = div_scan(l, v["macd"], pla, plb, atr, 0.0, K)
    E["EMA9_50"] = ((prev(v["e9"]) <= prev(v["e50"])) & (v["e9"] > v["e50"]), rmin(l, 10) - 0.1 * atr)
    po, pcl = prev(o), prev(c)
    E["ENGULF"] = ((pcl < po) & (c > o) & (o <= pcl) & (c >= po) & ((c - o) > (po - pcl)),
                   np.minimum(l, prev(l)) - 0.1 * atr)
    E["PINBAR"] = ((rng > 0) & (lw >= 2 * body) & (lw >= 0.6 * rng) & (c >= h - rng / 3) & (rng >= 0.5 * atr)
                   & (l <= rmin(l, 5)), l - 0.1 * atr)
    h2, l2 = np.r_[np.nan, np.nan, h[:-2]], np.r_[np.nan, np.nan, l[:-2]]
    E["INSIDE_BO"] = ((prev(h) <= h2) & (prev(l) >= l2) & (c > h2), l2 - 0.1 * atr)
    o2, c2, a2 = np.r_[np.nan, np.nan, o[:-2]], np.r_[np.nan, np.nan, c[:-2]], np.r_[np.nan, np.nan, atr[:-2]]
    b2 = o2 - c2
    E["MORNSTAR"] = ((c2 < o2) & (b2 >= 0.5 * a2) & (np.abs(pcl - po) <= 0.3 * b2) & (c > o) & (c > (o2 + c2) / 2),
                     rmin(l, 3) - 0.1 * atr)
    E["BB_REENTRY"] = ((pcl < prev(v["blo"])) & (c > v["blo"]), rmin(l, 3) - 0.1 * atr)
    E["BB_SQUEEZE_BO"] = ((prev(f["bbw"]) <= prev(f["bbq"])) & (c > v["bup"]), v["bmid"] - 0.1 * atr)
    don = c > S.rmax_prev(h, 20)
    E["DONCH_BO"] = (don, rmin(l, 5) - 0.1 * atr)
    E["BREAK_RETEST"] = retest_scan(h, l, c, phlvl, atr)
    E["SWEEP"] = ((pla >= 0) & (np.arange(n) - pla <= 50) & (l < pllvl) & (c > pllvl), l - 0.1 * atr)
    lo40, hi40 = S.rmin_prev(l, 40), S.rmax_prev(h, 40)
    E["SPRING"] = (((hi40 - lo40) <= 8 * atr) & (l < lo40) & (c > lo40), l - 0.1 * atr)
    fe, fs, fz = fvg_scan(o, h, l, c, atr)
    E["FVG_RET"] = (fe, fs)
    oe, os_, oz = ob_scan(o, h, l, c, atr, phlvl)
    E["OB_RET"] = (oe, os_)
    se, ss, near = sr_scan(o, l, c, atr, pl, v["pdl"], K)
    E["SR_BOUNCE"] = (se, ss)
    eb, sb, ek, sk = tl_scan(o, h, l, c, atr, pla, plb, pha, phb)
    E["TL_BOUNCE"] = (eb, sb)
    E["TL_BREAK"] = (ek, sk)
    E["CHANNEL"] = chan_scan(l, c, atr, 50)
    E["DOUBLE_BOTTOM"] = dbl_scan(h, l, c, atr, pla, plb)
    if f["vol"]:
        vv, va = f["v"], f["vavg"]
        for name, lvl in (("POC_BOUNCE", v["poc"]), ("VAL_BOUNCE", v["val"])):
            E[name] = ((l <= lvl + 0.1 * atr) & (l >= lvl - 0.5 * atr) & (c > lvl) & (c > o), l - 0.1 * atr)
        E["VA_REENTRY"] = va_scan(o, l, c, atr, v["val"], f["fx"], f["ny_min"])
        E["VOL_BO"] = (don & (vv >= 2 * va), rmin(l, 5) - 0.1 * atr)
        E["VOL_CLIMAX"] = ((vv >= 3 * va) & (rng > 0) & (lw >= 0.5 * rng) & (c >= l + 0.5 * rng) & (l <= rmin(l, 20)),
                           l - 0.1 * atr)
    Fm = np.zeros((n, 17), bool)
    Fm[:, 0] = v["tr"]
    Fm[:, 1] = c > v["e50"]
    Fm[:, 2] = v["e9"] > v["e50"]
    Fm[:, 3] = c > v["e200"]
    Fm[:, 4] = rmin(v["rsi"], 3) <= 40
    Fm[:, 5] = v["rsi"] >= 50
    Fm[:, 6] = v["mh"] > prev(v["mh"])
    Fm[:, 7] = near
    Fm[:, 8] = rany(l <= v["blo"], 3)
    Fm[:, 9] = (c > o) & (c >= l + 0.6 * rng)
    Fm[:, 10] = (f["ny_min"] >= 120) & (f["ny_min"] < 720)
    Fm[:, 11] = rany(E["RSI_DIV"][0], 10)
    Fm[:, 12] = fz | oz
    Fm[:, 13] = f["adx"] >= 25
    Fm[:, 14] = f["adx"] < 20
    Fm[:, 15] = rany(E["SWEEP"][0], 10)
    if f["vol"]:
        Fm[:, 16] = f["v"] >= 1.5 * f["vavg"]
    v["xs_trail"] = c < S.rmin_prev(l, 10)
    v["xs_"] = np.zeros(n, bool)
    v["piv"] = (pl, ph)
    return v, E, Fm


# ── candidates, simulation, combinations ──────────────────────────────────────────────────────────────────────
_SIG = {}
_UID = [0]


def sig(f, side):
    key = (f["uid"], side)
    if key not in _SIG:
        _SIG[key] = signals(f, side)
    return _SIG[key]


def candidates(f, side, trig, ex):
    """All trades of one trigger and exit for one side (no one-at-a-time yet), sorted by entry candle."""
    v, E, Fm = sig(f, side)
    ev, sl = E[trig]
    t0 = np.nonzero(ev & f["ok"] & np.isfinite(sl))[0]
    Ev = v["c"][t0]
    SL = np.minimum(sl[t0], Ev - 3 * PIP)
    R = Ev - SL
    name, tgt, maxb, xs = ex
    TP = Ev + tgt * R
    px, xb, why = S.sim_x(t0, Ev, SL, TP, maxb, v["o"], v["h"], v["l"], v["c"], f["endb"], v["xs_" + xs])
    nights = np.maximum(f["W_open"][xb] - f["W_end"][t0], 0)
    pips = (px - Ev) / PIP
    rp = R / PIP
    return dict(t0=t0, xb=xb, E=Ev, SL=SL, TP=TP, R=R, px=px, why=why, pips=pips, rp=rp, nights=nights,
                rb=(pips - COST - SWAP * nights) / rp, rs=(pips - COST_HI - SWAP_HI * nights) / rp,
                per=f["pcode"][t0], F=Fm[t0], side=side)


@njit(cache=True)
def eval_combos(t0, xb, per, rb, rs, Fc, A, B, out):
    for k in range(len(A)):
        a = A[k]
        b = B[k]
        last = -1
        for i in range(len(t0)):
            if a >= 0 and not Fc[i, a]:
                continue
            if b >= 0 and not Fc[i, b]:
                continue
            if t0[i] <= last:
                continue
            last = xb[i]
            p = per[i]
            if p == 0 or p == 1:
                out[k, 3 * p] += 1
                out[k, 3 * p + 1] += rb[i]
                out[k, 3 * p + 2] += rb[i] * rb[i]
                out[k, 6] += rs[i]
                out[k, 7] += 1


def mstats(n, s, q):
    if n < 2:
        return (n, float("nan"), float("nan"))
    m = s / n
    var = max(q / n - m * m, 0.0) * n / (n - 1)
    return (int(n), m, m / math.sqrt(var / n) if var > 0 else float("nan"))


def search(f, track, tf):
    rows = []
    if track == "price":
        plan = [(t, PRICE_COMBOS) for t in TRIG]
    else:
        plan = [(t, VOL_COMBOS) for t in VTRIG] + [(t, PV_COMBOS) for t in TRIG]
    for trig, combos in plan:
        A = np.array([a for a, b in combos], np.int64)
        B = np.array([b for a, b in combos], np.int64)
        for ex in EXITS:
            out = np.zeros((len(combos), 8))
            for side in (1, -1):
                cd = candidates(f, side, trig, ex)
                if len(cd["t0"]):
                    eval_combos(cd["t0"], cd["xb"], cd["per"], cd["rb"], cd["rs"], cd["F"], A, B, out)
            for k, (a, b) in enumerate(combos):
                nd, md, td = mstats(*out[k, 0:3])
                nc, mc, tc = mstats(*out[k, 3:6])
                rows.append((tf, track, trig, ex[0], a, b, nd, md, td, nc, mc, tc,
                             out[k, 6] / out[k, 7] if out[k, 7] else float("nan")))
        log(tf, track, trig, "searched")
    return pd.DataFrame(rows, columns=["tf", "track", "trigger", "exit", "a", "b", "n_d", "mean_d", "t_d", "n_c",
                                       "mean_c", "t_c", "stress_dc"])


def combo_trades(f, trig, exname, a, b, keep):
    ex = next(e for e in EXITS if e[0] == exname)
    out = []
    for side in (1, -1):
        cd = candidates(f, side, trig, ex)
        m = np.ones(len(cd["t0"]), bool)
        if a >= 0:
            m &= cd["F"][:, a]
        if b >= 0:
            m &= cd["F"][:, b]
        d = pd.DataFrame({k: cd[k][m] for k in ("t0", "xb", "E", "SL", "TP", "R", "px", "why", "pips", "rp",
                                                 "nights")})
        d["side"] = side
        d = d[one_at_a_time(d["t0"].to_numpy(), d["xb"].to_numpy())]
        out.append(d)
    return annotate(f, pd.concat(out, ignore_index=True), keep)


def annotate(f, d, keep):
    d["bars"] = d["xb"] - d["t0"]
    d["tgtR"] = (d["TP"] - d["E"]) / d["R"]
    d["per"] = f["per"][d["t0"]]
    d["ses"] = f["ses"][d["t0"]]
    d["year"] = f["year"][d["t0"]]
    d["stop_atr"] = d["R"] / f["atr"][d["t0"]]
    return d[d["per"].isin(keep)].sort_values("t0").reset_index(drop=True)


def random_combo(f, d, exname, a, b, n_per=20, tag=""):
    ex = next(e for e in EXITS if e[0] == exname)
    rng = np.random.default_rng(SEED + sum(map(ord, f["tf"] + tag)))
    outs = []
    for side in (1, -1):
        q = d[d["side"] == side]
        if len(q) == 0:
            continue
        v, E, Fm = sig(f, side)
        base = f["ok"].copy()
        if a >= 0:
            base &= Fm[:, a]
        if b >= 0:
            base &= Fm[:, b]
        for (p, s_), qq in q.groupby(["per", "ses"]):
            pool = np.nonzero(base & (f["per"] == p) & (f["ses"] == s_))[0]
            if len(pool) == 0:
                continue
            k = len(qq) * n_per
            t0 = np.sort(rng.choice(pool, size=k, replace=True))
            pick = rng.integers(0, len(qq), size=k)
            Ev = v["c"][t0]
            SL = np.minimum(Ev - qq["stop_atr"].to_numpy()[pick] * f["atr"][t0], Ev - 3 * PIP)
            R = Ev - SL
            TP = Ev + qq["tgtR"].to_numpy()[pick] * R
            px, xb, why = S.sim_x(t0, Ev, SL, TP, ex[2], v["o"], v["h"], v["l"], v["c"], f["endb"], v["xs_" + ex[3]])
            outs.append(pd.DataFrame(dict(per=p, pips=(px - Ev) / PIP, rp=R / PIP,
                                          nights=np.maximum(f["W_open"][xb] - f["W_end"][t0], 0))))
    return pd.concat(outs) if outs else pd.DataFrame(columns=["per", "pips", "rp", "nights"])


# ── combined models ──────────────────────────────────────────────────────────────────────────────────────────
def pooled(f):
    """All price-trigger events with exit X2, both sides, with features; sorted by side, entry candle, trigger."""
    ex = EXITS[1]
    parts = []
    hr = (f["ny_min"] / 60.0) * 2 * np.pi / 24
    for side in (1, -1):
        v, E, Fm = sig(f, side)
        for ti, trig in enumerate(TRIG):
            cd = candidates(f, side, trig, ex)
            t0 = cd["t0"]
            if len(t0) == 0:
                continue
            X = np.zeros((len(t0), 16 + 10 + len(TRIG)))
            X[:, :16] = cd["F"][:, :16]
            a = f["atr"][t0]
            X[:, 16] = v["rsi"][t0] / 100
            X[:, 17] = v["mh"][t0] / a
            X[:, 18] = (v["c"][t0] - v["e50"][t0]) / a
            X[:, 19] = (v["c"][t0] - v["e200"][t0]) / a
            X[:, 20] = f["adx"][t0] / 100
            wdt = v["bup"][t0] - v["blo"][t0]
            X[:, 21] = np.where(wdt > 0, (v["c"][t0] - v["blo"][t0]) / np.where(wdt > 0, wdt, 1), np.nan)
            X[:, 22] = a / f["atr100"][t0]
            X[:, 23] = cd["R"] / a
            X[:, 24] = np.sin(hr[t0])
            X[:, 25] = np.cos(hr[t0])
            X[:, 26 + ti] = 1
            parts.append(dict(t0=t0, xb=cd["xb"], side=np.full(len(t0), side), trig=np.full(len(t0), ti),
                              rb=cd["rb"], rs=cd["rs"], per=cd["per"], X=X, cnt=cd["F"][:, :16].sum(1),
                              pips=cd["pips"], rp=cd["rp"], nights=cd["nights"], year=f["year"][t0],
                              E=cd["E"], R=cd["R"], TP=cd["TP"], px=cd["px"]))
    P = {k: np.concatenate([p[k] for p in parts]) for k in parts[0]}
    order = np.lexsort((P["trig"], P["t0"], -P["side"]))
    return {k: v[order] for k, v in P.items()}


def otat_mask(P, sel):
    """One trade at a time per side over the selected events (stable order)."""
    keep = np.zeros(len(sel), bool)
    for side in (1, -1):
        idx = np.nonzero(sel & (P["side"] == side))[0]
        k = one_at_a_time(P["t0"][idx], P["xb"][idx])
        keep[idx[k]] = True
    return keep


def ridge_fit(X, y, alpha=RIDGE_ALPHA):
    mu = np.nanmean(X, 0)
    sd = np.nanstd(X, 0)
    sd[~(sd > 0)] = 1.0
    Z = np.nan_to_num((X - mu) / sd)
    ym = y.mean()
    w = np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T @ (y - ym))
    return mu, sd, w, ym


def ridge_pred(m, X):
    mu, sd, w, ym = m
    return np.nan_to_num((X - mu) / sd) @ w + ym


def fit_models(P, tf):
    """Fitted on design events only. Returns the count model's k and the ridge model with its cut."""
    des = P["per"] == 0
    best = None
    for k in range(4, 11):
        keep = otat_mask(P, des & (P["cnt"] >= k))
        r = P["rb"][keep]
        if len(r) >= NMIN[tf] and len(r) > 1:
            t = r.mean() / (r.std(ddof=1) / math.sqrt(len(r)))
            if best is None or t > best[1]:
                best = (k, t)
    di = np.nonzero(des)[0]
    oof = np.full(len(di), np.nan)
    blocks = np.array_split(np.argsort(P["t0"][di], kind="stable"), 5)
    for bl in blocks:
        tr = np.setdiff1d(np.arange(len(di)), bl)
        m = ridge_fit(P["X"][di[tr]], P["rb"][di[tr]])
        oof[bl] = ridge_pred(m, P["X"][di[bl]])
    cut = float(np.quantile(oof, 0.9))
    model = ridge_fit(P["X"][di], P["rb"][di])
    return dict(k=best[0] if best else None, ridge=model, cut=cut)


def model_select(P, M, kind):
    if kind == "count":
        return P["cnt"] >= M["k"] if M["k"] is not None else np.zeros(len(P["t0"]), bool)
    return ridge_pred(M["ridge"], P["X"]) >= M["cut"]


def model_trades(P, f, sel, keep_codes):
    k = otat_mask(P, sel)
    d = pd.DataFrame({x: P[x][k] for x in ("t0", "xb", "side", "pips", "rp", "nights", "year", "per", "rb")})
    d["bars"] = d["xb"] - d["t0"]
    d["per"] = [f["per"][i] for i in d["t0"]]
    return d[d["per"].isin(keep_codes)].sort_values("t0").reset_index(drop=True)


def model_random(P, f, sel, n_rep=20, tag=""):
    rng = np.random.default_rng(SEED + sum(map(ord, f["tf"] + tag)))
    outs = []
    for p in (0, 1):
        for side in (1, -1):
            pool = np.nonzero((P["per"] == p) & (P["side"] == side))[0]
            m = int((sel & (P["per"] == p) & (P["side"] == side)).sum())
            if m == 0 or len(pool) == 0:
                continue
            for _ in range(n_rep):
                s = np.zeros(len(P["t0"]), bool)
                s[rng.choice(pool, size=min(m, len(pool)), replace=False)] = True
                k = otat_mask(P, s)
                outs.append(pd.DataFrame(dict(per=["design", "check"][p], pips=P["pips"][k], rp=P["rp"][k],
                                              nights=P["nights"][k])))
    return pd.concat(outs) if outs else pd.DataFrame(columns=["per", "pips", "rp", "nights"])


# ── stages ────────────────────────────────────────────────────────────────────────────────────────────────────
def stage2(tf, d, b, nmin):
    row = {p: S.stats(d[d["per"] == p]) for p in ("design", "check")}
    row["stress"] = S.stats(d, COST_HI, SWAP_HI)
    dc, bc = d[d["per"] == "check"], b[b["per"] == "check"]
    row["t_random"] = welch(S.netr(dc), S.netr(bc)) if len(dc) > 1 and len(bc) > 1 else None
    row["random_meanR"] = float(S.netr(bc).mean()) if len(bc) else None
    c = row["check"]
    row["pass"] = bool(c["n"] >= nmin and c["meanR"] > 0 and (c["t0"] or 0) >= 2.0
                       and row["stress"].get("meanR", -9) >= 0 and (row["t_random"] or 0) >= 2.0)
    return row


def hold_eval(d, periods):
    h = d[d["per"] == "holdout"]
    row = dict(all=S.stats(h), stress=S.stats(h, COST_HI, SWAP_HI))
    yrs = {int(y): S.stats(g) for y, g in h.groupby("year")}
    row["years_n"] = len(yrs)
    row["years_pos"] = int(sum(1 for y in yrs.values() if y["meanR"] > 0))
    row["years"] = {y: dict(n=v["n"], meanR=v["meanR"]) for y, v in yrs.items()}
    a = row["all"]
    row["pass"] = bool(a["n"] > 1 and a["meanR"] > 0 and (a["t0"] or 0) >= 2.6 and row["stress"]["meanR"] >= 0
                       and row["years_pos"] >= 0.6 * row["years_n"])
    if a["n"]:
        a_, b_ = periods["holdout"]
        mo = (pd.Timestamp(b_) - pd.Timestamp(a_)).days / 30.44
        row["per_month"] = a["n"] / mo
        row["usd_month_001"] = a["n"] * a["net_pips"] * 0.1 / mo
        row["risk_001"] = a["med_stop"] * 0.1
        row["risk_pct"] = 100 * row["risk_001"] / S.BAL
    return row


def frames_for(tf, track):
    srcs = sources(tf, track)
    name, df, per = srcs[0]
    fd = frame(df, tf, per, track == "volume")
    if len(srcs) > 1:
        hname, hdf, hper = srcs[1]
        fh = frame(hdf, tf, hper, False)
    else:
        hname, hper, fh = name, per, fd
    return dict(name=name, f=fd, per=per, hname=hname, fh=fh, hper=hper)


def label(r):
    fl = [FILT[x] for x in (r["a"], r["b"]) if x >= 0]
    return f"{r['trigger']}" + (" + " + " + ".join(fl) if fl else "") + f" · {r['exit']}"


def main(argv):
    if "--validate" in argv:
        validate()
        return
    if "--md-only" in argv:
        res = json.load(open(os.path.join(OUT, "gbp_confluence.json")))
        write_md(res, os.path.join(OUT, "gbp_confluence.md"))
        return
    res = dict(validation=validate(), tf={}, n_combos=0)
    allrows = []
    finalists = []
    for tf in TFS:
        T = res["tf"].setdefault(tf, dict(tracks={}, models={}))
        for track in ("price", "volume"):
            Fr = frames_for(tf, track)
            f = Fr["f"]
            tab = search(f, track, tf)
            allrows.append(tab)
            res["n_combos"] += len(tab)
            nmin = NMIN[tf]
            el = tab[(tab["n_d"] >= nmin) & (tab["mean_d"] > 0)].sort_values("t_d", ascending=False)
            short = el.head(SHORTLIST)
            rows = []
            for _, r in short.iterrows():
                d = combo_trades(f, r["trigger"], r["exit"], int(r["a"]), int(r["b"]), ("design", "check"))
                b = random_combo(f, d, r["exit"], int(r["a"]), int(r["b"]), tag=label(r))
                s2 = stage2(tf, d, b, nmin)
                rows.append(dict(label=label(r), trigger=r["trigger"], exit=r["exit"], a=int(r["a"]), b=int(r["b"]),
                                 **s2))
                if s2["pass"]:
                    finalists.append(dict(tf=tf, track=track, kind="combo", check_t=s2["check"]["t0"], row=rows[-1]))
            T["tracks"][track] = dict(source=Fr["name"], holdout_source=Fr["hname"], n=len(tab),
                                      n_eligible=int(len(el)),
                                      design_t_ge2=int((tab[(tab["n_d"] >= nmin)]["t_d"] >= 2).sum()),
                                      n_with_min=int((tab["n_d"] >= nmin).sum()), shortlist=rows,
                                      check_pos=int(sum(1 for x in rows if x["check"].get("n") and x["check"]["meanR"] > 0)))
            log(tf, track, "stage 2:", sum(1 for x in rows if x["pass"]), "of", len(rows))
            if track == "price":
                P = pooled(f)
                M = fit_models(P, tf)
                for kind in ("count", "ridge"):
                    sel = model_select(P, M, kind)
                    d = model_trades(P, f, sel, ("design", "check"))
                    b = model_random(P, f, sel, tag=kind)
                    s2 = stage2(tf, d, b, nmin)
                    T["models"][kind] = dict(k=M["k"] if kind == "count" else None,
                                             cut=M["cut"] if kind == "ridge" else None, **s2)
                    if s2["pass"]:
                        finalists.append(dict(tf=tf, track="price", kind=kind, check_t=s2["check"]["t0"],
                                              row=T["models"][kind]))
                _C[("models", tf)] = (M, Fr)
            _C[("frames", tf, track)] = Fr
    # stage 3: once
    combos = sorted([x for x in finalists if x["kind"] == "combo"], key=lambda x: -(x["check_t"] or 0))[:HOLD_MAX]
    models = [x for x in finalists if x["kind"] != "combo"]
    res["holdout"] = []
    for x in combos + models:
        Fr = _C[("frames", x["tf"], x["track"])]
        if x["kind"] == "combo":
            r = x["row"]
            d = combo_trades(Fr["fh"], r["trigger"], r["exit"], r["a"], r["b"], ("holdout",))
            name = r["label"]
        else:
            M, _ = _C[("models", x["tf"])]
            Ph = pooled(Fr["fh"])
            d = model_trades(Ph, Fr["fh"], model_select(Ph, M, x["kind"]), ("holdout",))
            name = f"{x['kind']} model"
        h = hold_eval(d, Fr["hper"])
        res["holdout"].append(dict(tf=x["tf"], track=x["track"], kind=x["kind"], label=name, **h))
        log("holdout", x["tf"], name, "done")
    os.makedirs(OUT, exist_ok=True)
    big = pd.concat(allrows, ignore_index=True)
    with gzip.open(os.path.join(DATA, "gbp_confluence_all.csv.gz"), "wt") as fh_:
        big.to_csv(fh_, index=False)
    with open(os.path.join(OUT, "gbp_confluence.json"), "w") as fh_:
        json.dump(res, fh_, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    res = json.load(open(os.path.join(OUT, "gbp_confluence.json")))
    write_md(res, os.path.join(OUT, "gbp_confluence.md"))
    log("done")


# ── engine checks (mechanics only; no outcome statistics) ──────────────────────────────────────────────────────
def brute_pivots(l, h, k, lo_i, hi_i):
    pl, ph = set(), set()
    for p in range(max(lo_i, k), min(hi_i, len(l) - k)):
        win_l = list(l[p - k:p]) + list(l[p + 1:p + k + 1])
        win_h = list(h[p - k:p]) + list(h[p + 1:p + k + 1])
        if all(l[p] < x for x in win_l):
            pl.add(p)
        if all(h[p] > x for x in win_h):
            ph.add(p)
    return pl, ph


def brute_triggers(f, side, lo_i, hi_i):
    """Plain loops for the stateful triggers on the side's view, searching pivots backwards."""
    v, E, Fm = sig(f, side)
    o, h, l, c, atr = v["o"], v["h"], v["l"], v["c"], f["atr"]
    pl, ph = v["piv"]
    K = 3

    def pivs(arr, t):
        found = []
        for p in range(t - K, -1, -1):
            if arr[p]:
                found.append(p)
                if len(found) == 2:
                    break
        return found

    out = {k: set() for k in ("RSI_DIV", "SWEEP", "FVG_RET", "BREAK_RETEST", "DOUBLE_BOTTOM", "TL_BREAK")}
    for t in range(lo_i, hi_i):
        lows = pivs(pl, t)[:2]
        highs = pivs(ph, t)[:2]
        # RSI_DIV
        if len(lows) == 2 and lows[0] == t - K:
            p2, p1 = lows
            if 5 <= p2 - p1 <= 50 and l[p2] < l[p1] and v["rsi"][p2] > v["rsi"][p1] and v["rsi"][p2] < 40:
                out["RSI_DIV"].add(t)
        # SWEEP
        if lows and t - lows[0] <= 50 and l[t] < l[lows[0]] < c[t]:
            out["SWEEP"].add(t)
        # TL_BREAK
        if len(highs) == 2:
            q2, q1 = highs
            if h[q2] < h[q1]:
                U = lambda x: h[q1] + (h[q2] - h[q1]) * (x - q1) / (q2 - q1)
                if c[t - 1] <= U(t - 1) and c[t] > U(t):
                    out["TL_BREAK"].add(t)
        # DOUBLE_BOTTOM: the first close above the neckline after the second low, within 30 candles
        if len(lows) == 2:
            p2, p1 = lows
            if 10 <= p2 - p1 <= 60 and abs(l[p2] - l[p1]) <= 0.3 * atr[p2] and t - p2 <= 30:
                N = h[p1:p2 + 1].max()
                firsts = [x for x in range(p2 + 1, t + 1) if c[x] > N]
                if firsts and firsts[0] == t:
                    out["DOUBLE_BOTTOM"].add(t)
    # FVG_RET: walk gaps forward
    for t in range(max(lo_i, 40), hi_i):
        g = next((x for x in range(t - 1, max(t - 31, 1), -1) if l[x] > h[x - 2] and l[x] - h[x - 2] >= 0.3 * atr[x]),
                 None)
        if g is None:
            continue
        top, bot = l[g], h[g - 2]
        touched_before = any(l[x] <= top for x in range(g + 1, t))
        if not touched_before and l[t] <= top and c[t] > bot and c[t] > o[t]:
            out["FVG_RET"].add(t)
    # BREAK_RETEST: latest break within 12 candles, no earlier retest
    for t in range(max(lo_i, 40), hi_i):
        for b in range(t - 1, max(t - 13, 0), -1):
            hp = pivs(ph, b)
            if not hp:
                continue
            H = h[hp[0]]
            if c[b] > H and c[b - 1] <= H:
                done_before = any(l[x] <= H + 0.2 * atr[x] and c[x] > H for x in range(b + 1, t))
                later_break = any((lambda hp2: bool(hp2) and c[x] > h[hp2[0]] and c[x - 1] <= h[hp2[0]])(pivs(ph, x))
                                  for x in range(b + 1, t))
                if not done_before and not later_break and l[t] <= H + 0.2 * atr[t] and c[t] > H:
                    out["BREAK_RETEST"].add(t)
                break
    return out


def validate():
    res = {}
    for tf in TFS:
        for track in ("price", "volume"):
            name, df, per = sources(tf, track)[0]
            if tf in ("5m", "15m"):
                df = df[(df.index >= df.index[0] + pd.Timedelta(days=200)) & (df.index < df.index[0] + pd.Timedelta(days=330))]
            f = frame(df, tf, {"check": (str(df.index[0].date()), END)}, track == "volume")
            r = dict(pivot_diff=0, trig_diff=0, trig_n=0, sim_checked=0, sim_mismatch=0, mirror_diff=0, mirror_n=0,
                     eval_checked=0, eval_mismatch=0)
            lo_i, hi_i = 300, min(f["n"] - 5, 300 + (4000 if tf != "4h" else 2500))
            for side in (1, -1):
                v, E, Fm = sig(f, side)
                pl, ph = v["piv"]
                bl, bh = brute_pivots(v["l"], v["h"], 3, lo_i, hi_i)
                r["pivot_diff"] += len(bl ^ set(np.nonzero(pl[lo_i:hi_i])[0] + lo_i))
                r["pivot_diff"] += len(bh ^ set(np.nonzero(ph[lo_i:hi_i])[0] + lo_i))
                bt = brute_triggers(f, side, lo_i, hi_i)
                for k, sset in bt.items():
                    eng = set(np.nonzero(E[k][0][lo_i:hi_i])[0] + lo_i)
                    if k in ("FVG_RET", "BREAK_RETEST"):
                        eng = {x for x in eng if x >= max(lo_i, 40)}
                    r["trig_diff"] += len(sset ^ eng)
                    r["trig_n"] += len(sset)
            # mirror: long signals on the price-negated frame equal short signals on the original
            dm = df.copy()
            dm["open"], dm["high"], dm["low"], dm["close"] = -df["open"], -df["low"], -df["high"], -df["close"]
            fm = frame(dm, tf, {"check": (str(df.index[0].date()), END)}, track == "volume")
            vS, ES, FS = sig(f, -1)
            vM, EM, FM = sig(fm, 1)
            for k in ES:
                r["mirror_diff"] += int((ES[k][0] != EM[k][0]).sum())
                r["mirror_n"] += int(ES[k][0].sum())
            r["mirror_diff_conf"] = int((FS != FM).sum())
            # simulation against a plain loop, and the fast evaluator against the trade-list path
            rng = np.random.default_rng(11)
            trigs = TRIG + (VTRIG if track == "volume" else [])
            for _ in range(12):
                trig = trigs[rng.integers(len(trigs))]
                ex = EXITS[rng.integers(4)]
                a, b = (int(x) for x in rng.choice(np.arange(-1, 16), 2, replace=False))
                d = combo_trades(f, trig, ex[0], a, b, ("check",))
                out = np.zeros((1, 8))
                for side in (1, -1):
                    cd = candidates(f, side, trig, ex)
                    if len(cd["t0"]):
                        eval_combos(cd["t0"], cd["xb"], np.ones(len(cd["t0"]), np.int64), cd["rb"], cd["rs"], cd["F"],
                                    np.array([a]), np.array([b]), out)
                r["eval_checked"] += 1
                if int(out[0, 3]) != len(d) or (len(d) and abs(out[0, 4] / len(d) - S.netr(d).mean()) > 1e-9):
                    r["eval_mismatch"] += 1
                for i in (rng.choice(len(d), size=min(15, len(d)), replace=False) if len(d) else []):
                    q = d.iloc[i]
                    s = int(q.side)
                    px, xb = S.brute_exit(f, s, int(q.t0), s * q.E, s * q.SL, s * q.TP, ex[2], ex[3])
                    r["sim_checked"] += 1
                    if abs(px - s * q.px) > 1e-9 or xb != q.xb:
                        r["sim_mismatch"] += 1
            if track == "volume":
                # volume profile against a direct calculation for three days
                src = df
                fx = fxday(src.index.as_unit("ns").asi8)
                D = daily_levels(src, True)
                bad = 0
                for di in (5, 20, 40):
                    day = D["days"][di]
                    g = src[fx == day]
                    lo_b = np.round(g["low"].to_numpy() / PIP).astype(int)
                    hi_b = np.round(g["high"].to_numpy() / PIP).astype(int)
                    bins = {}
                    for x, y, w in zip(lo_b, hi_b, g["volume"].to_numpy(float)):
                        for z in range(x, y + 1):
                            bins[z] = bins.get(z, 0.0) + w / (y - x + 1)
                    poc_b = min(bins, key=lambda z: (-bins[z], z))
                    bad += int(abs(poc_b * 1e-4 - D["poc"][di]) > 1e-9)
                r["poc_mismatch_of_3"] = bad
            res[f"{tf} {track}"] = r
            log(tf, track, r)
            _SIG.clear()
    return res


# ── report ────────────────────────────────────────────────────────────────────────────────────────────────────
def _r(x, nd=3, sign=True):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def _c(st):
    return f"{st['n']} · {_r(st['meanR'])}" if st.get("n") else "0"


USER_LIST = [
    ("Support / resistance", "SR_BOUNCE (trigger), F8 near support; Addendum R1 level fades"),
    ("Counter-trendline", "TL_BREAK"), ("Trendlines and channels", "TL_BOUNCE, CHANNEL"),
    ("Candlestick patterns", "ENGULF, PINBAR, INSIDE_BO, MORNSTAR; F10 strong candle"),
    ("EMA 9 / 50", "EMA9_50 cross; F3 EMA9 > EMA50; F2 / F4 price vs EMA 50 / 200"),
    ("Bollinger bands", "BB_REENTRY, BB_SQUEEZE_BO; F9; Addendum R2 / S T4"),
    ("MACD", "MACD_X, MACD_DIV; F7"), ("RSI convergence / divergence", "RSI_DIV; F12"),
    ("Oversold / overbought", "RSI_OS; F5, F6"), ("Breakout strategy", "DONCH_BO, BB_SQUEEZE_BO; Addenda Q / S"),
    ("Reversal patterns", "DOUBLE_BOTTOM, MORNSTAR, ENGULF, PINBAR"), ("FVG", "FVG_RET; F13"),
    ("Order block", "OB_RET; F13"), ("Volume profile / POC", "POC_BOUNCE, VAL_BOUNCE, VA_REENTRY (80 % rule)"),
    ("Volume / session volume", "VOL_BO, VOL_CLIMAX; F17; F11 session"), ("Wyckoff", "SPRING"),
    ("Liquidity sweep", "SWEEP; F16; Addendum Q S6 Asian fakeout"), ("Break and retest", "BREAK_RETEST; Addendum Q S4"),
    ("Trend", "F1 higher-timeframe trend, F14 / F15 ADX"),
]


def reading(res):
    """Closest misses and a plain-words summary, all numbers from the results."""
    rows = []
    for tf, T in res["tf"].items():
        for k, X in T["tracks"].items():
            for r in X["shortlist"]:
                d, c = r["design"], r["check"]
                if d.get("n") and c.get("n") and d["meanR"] > 0 and c["meanR"] > 0:
                    rows.append((tf, k, r))
    rows.sort(key=lambda x: -(x[2]["check"].get("t0") or 0))
    seen, best = set(), []
    for tf, k, r in rows:
        key = (tf, r["trigger"])
        if key in seen:
            continue
        seen.add(key)
        best.append((tf, k, r))
        if len(best) == 6:
            break
    L = ["## Closest misses (positive in both discovery periods, best check t; one per trigger and timeframe)", "",
         "| Timeframe | Track | Combination | Design | Check | t (check) | Random t | Why it stopped |", "|---|---|---|---|---|---|---|---|"]
    for tf, k, r in best:
        c = r["check"]
        why = []
        if c["n"] < NMIN[tf]:
            why.append(f"only {c['n']} check trades (needs {NMIN[tf]})")
        if (c.get("t0") or 0) < 2.0:
            why.append("check t < 2")
        if (r["t_random"] or 0) < 2.0:
            why.append("not clearly better than random entries")
        if r["stress"].get("meanR", -9) < 0:
            why.append("loses at stress cost")
        hold = next((h for h in res["holdout"] if h["tf"] == tf and h["label"] == r["label"]), None)
        if hold is not None:
            why.append(f"holdout {_r(hold['all'].get('meanR'))} R ({hold['all']['n']} trades)")
        L.append(f"| {tf} | {k} | {r['label']} | {_c(r['design'])} | {_c(c)} | {_r(c.get('t0'), 1)} | "
                 f"{_r(r['t_random'], 1)} | {'; '.join(why) or 'passed stage 2'} |")
    m5 = res["tf"]["5m"]["models"]["ridge"]
    npos = (sum(X["check_pos"] for T in res["tf"].values() for X in T["tracks"].values()),
            sum(len(X["shortlist"]) for T in res["tf"].values() for X in T["tracks"].values()))
    L += ["", "## What this means in plain words", "",
          "* **5-minute:** not one of the thousands of 5-minute combinations reached design t ≥ 2 — after the 0.9-pip "
          "cost, nothing on 5-minute candles came close.",
          f"* **Most best-looking combinations were luck:** of the {npos[1]} best in the design period, {npos[0]} "
          f"({100 * npos[0] / max(npos[1], 1):.0f} %) stayed positive in the check period — worse than a coin flip. "
          "Real edges would mostly stay positive. (The 4-hour volume list stayed positive more often, but most of its "
          "rows are the same 80 %-rule trades with confluences that hardly change them.)",
          f"* **All confluences together:** the ridge model learned to avoid the worst trades (on 5-minute it beat "
          f"random picks clearly, t {_r(m5['t_random'], 1)}) but its trades still lost ({_r(m5['check'].get('meanR'))} R "
          "in check). The confluence count (trade only when 8–10 confluences agree) lost on every timeframe.",
          "* **Closest misses** (table above) were positive in both periods but on too few trades to tell them from "
          "luck. The two that passed the check stage lost on the untouched data."]
    return "\n".join(L)


def write_md(res, path):
    L = []
    w = L.append
    H = res["holdout"]
    sig_ = [h for h in H if h["pass"]]
    n_short = sum(len(T["tracks"][k]["shortlist"]) for T in res["tf"].values() for k in T["tracks"])
    n_s2 = sum(1 for T in res["tf"].values() for k in T["tracks"] for r in T["tracks"][k]["shortlist"] if r["pass"])
    n_s2 += sum(1 for T in res["tf"].values() for m in T["models"].values() if m["pass"])
    pos = sum(T["tracks"][k]["check_pos"] for T in res["tf"].values() for k in T["tracks"])
    w("# GBPUSD confluence search — every listed setup, alone and combined (Addendum T)")
    w("")
    w("Rules frozen in `research/prereg_v4.md` → Addendum T and pushed before any result. 27 entry triggers × "
      "(no confluence, one, or two of 17 confluences) × 4 exits on 5 m, 15 m, 1 h and 4 h — "
      f"**{res['n_combos']:,} combinations** — plus two models that use all confluences at once (a confluence count "
      "and a ridge regression). Costs: 0.9 pip a trade + 0.5 pip a night held (stress 1.5 + 1.0). R = the trade's risk.")
    w("")
    w("## Answer")
    w("")
    if sig_:
        w("**Passed all three stages:** " + "; ".join(f"{h['tf']} {h['label']}" for h in sig_) + ".")
    else:
        w("**Nothing passed all three stages.** No signal is added to the scripts.")
    w("")
    w(f"* Stage 1 (design): the best 50 per timeframe and data track — {n_short} combinations — went on.")
    w(f"* Luck gauge: of those {n_short} best-looking combinations, **{pos} ({100 * pos / max(n_short, 1):.0f} %) were "
      "still positive in the check period** — a coin flip would give about 50 %.")
    w(f"* Stage 2 (check, with random entries): {n_s2} passed.")
    w(f"* Stage 3 (untouched holdout, once): {len(H)} run, {len(sig_)} passed.")
    w("")
    w("## Holdout runs")
    w("")
    if H:
        w("| Timeframe | Track | Setup | Trades | Mean R | t | Stress R | Years > 0 | Pass |")
        w("|---|---|---|---|---|---|---|---|---|")
        for h in H:
            a = h["all"]
            w(f"| {h['tf']} | {h['track']} | {h['label']} | {a['n']} | {_r(a.get('meanR'))} | {_r(a.get('t0'), 1)} | "
              f"{_r(h['stress'].get('meanR'))} | {h['years_pos']}/{h['years_n']} | {'**pass**' if h['pass'] else 'fail'} |")
    else:
        w("None — no combination or model passed stage 2, so the holdout was not used.")
    w("")
    w(reading(res))
    w("")
    w("## Your list → what was tested")
    w("")
    w("| You listed | Tested as |")
    w("|---|---|")
    for a, b in USER_LIST:
        w(f"| {a} | {b} |")
    w("")
    w("## Combined models (all confluences at once)")
    w("")
    w("| Timeframe | Model | Design | Check | t (check) | Random t | Stress R | Stage 2 |")
    w("|---|---|---|---|---|---|---|---|")
    for tf, T in res["tf"].items():
        for kind, m in T["models"].items():
            nm = f"count ≥ {m['k']}" if kind == "count" else "ridge, top 10 %"
            w(f"| {tf} | {nm} | {_c(m['design'])} | {_c(m['check'])} | {_r(m['check'].get('t0'), 1)} | "
              f"{_r(m['t_random'], 1)} | {_r(m['stress'].get('meanR'))} | {'**pass**' if m['pass'] else '–'} |")
    w("")
    w("## Stage 1 → stage 2, per timeframe and track")
    w("")
    w("| Timeframe | Track | Data | Combinations | With enough trades | Design t ≥ 2 | Shortlist still > 0 in check | Passed stage 2 |")
    w("|---|---|---|---|---|---|---|---|")
    for tf, T in res["tf"].items():
        for k, X in T["tracks"].items():
            w(f"| {tf} | {k} | {X['source']} | {X['n']:,} | {X['n_with_min']:,} | {X['design_t_ge2']:,} | "
              f"{X['check_pos']} / {len(X['shortlist'])} | {sum(1 for r in X['shortlist'] if r['pass'])} |")
    w("")
    w("With thousands of combinations, a few hundred reach design t ≥ 2 by luck alone (about 2–3 % would with no edge "
      "at all); the check period shows whether they keep it.")
    w("")
    for tf, T in res["tf"].items():
        for k, X in T["tracks"].items():
            w(f"### {tf} · {k} track — the 15 best in design and what happened in check")
            w("")
            w("| Combination | Design | Check | t (check) | Random t | Stress R | Stage 2 |")
            w("|---|---|---|---|---|---|---|")
            for r in X["shortlist"][:15]:
                w(f"| {r['label']} | {_c(r['design'])} | {_c(r['check'])} | {_r(r['check'].get('t0'), 1)} | "
                  f"{_r(r['t_random'], 1)} | {_r(r['stress'].get('meanR'))} | {'**pass**' if r['pass'] else '–'} |")
            w("")
    w("## Engine checks")
    w("")
    w("| Frame | Pivot differences | Stateful-trigger events (brute force) | Differences | Mirror: short vs negated-price long (events) | Mirror differences (events / confluence cells) | Fast evaluator vs trade list | Trades re-simulated / mismatches |")
    w("|---|---|---|---|---|---|---|---|")
    for k, v in res["validation"].items():
        w(f"| {k} | {v['pivot_diff']} | {v['trig_n']} | {v['trig_diff']} | {v['mirror_n']} | "
          f"{v['mirror_diff']} / {v['mirror_diff_conf']} | {v['eval_checked'] - v['eval_mismatch']} / {v['eval_checked']} ok | "
          f"{v['sim_checked']} / {v['sim_mismatch']} |")
    w("")
    w("Data: 5 m / 15 m / 1 h price track — discovery Twelve Data 2020–2026, holdout Oanda 2010–2020; 4 h price track — "
      "2006–2020 discovery, 2020–2026 holdout; volume track — Oanda tick volume, 2010–2014 design, 2015–2017 check, "
      "2018–2020 holdout. The full table of every combination is `research/data/gbp_confluence_all.csv.gz` (not in git; "
      "rebuilt by the script).")
    w("")
    open(path, "w").write("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:])
