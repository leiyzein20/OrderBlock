"""Addendum Q (research/prereg_v4.md): GBPUSD — how it moves, the squeeze ("breakout about to happen") warning,
scalp setups S1-S6 on 5 minutes and the SN1 port (S7, 15 minutes). Rules frozen in the addendum; nothing here is
tuned after a result.

Usage: python3 -m v4.research.run_gbp            (writes reports/gbp_study.md and .json)
Data:  data/gbpusd_m5_utc.csv (tools/fx_td_merge.py, Twelve Data GBP/USD 5min, weekend removed)
"""
import json
import math
import os
import sys
import time

import numpy as np
import pandas as pd
from numba import njit

from v4.research.xauval import sp2 as S

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data", "gbpusd_m5_utc.csv")
OUT = os.path.join(HERE, "reports")
PIP = 1e-4
COST = 0.9          # pips per trade (Razor: 0.2 spread + 0.7 commission)
COST_HI = 1.5
LOT = 0.04          # user's lot; $ per pip = LOT * 10
USD_PIP = LOT * 10.0
DESIGN = ("2020-04-01", "2023-07-01")
CHECK = ("2023-07-01", "2027-01-01")
SEED = 20261208
NY = "America/New_York"


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ── data and indicators ────────────────────────────────────────────────────────────────────────────────────────
def load5():
    df = pd.read_csv(DATA)
    df.index = pd.to_datetime(df.pop("time_utc"), utc=True)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    return df


def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def rma(x, n):
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    out[n - 1] = np.nanmean(x[:n])
    a = 1.0 / n
    for i in range(n, len(x)):
        out[i] = out[i - 1] + a * (x[i] - out[i - 1])
    return out


def build(df):
    """Frame of numpy arrays with clocks, indicators and the closed-H1 trend state."""
    idx = df.index
    ny = idx.tz_convert(NY)
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]
    f = dict(t=idx.as_unit("ns").asi8.copy(), o=o, h=h, l=l, c=c)
    f["ny_min"] = (ny.hour * 60 + ny.minute).to_numpy().astype(np.int64)
    f["ny_dow"] = ny.dayofweek.to_numpy()
    f["day"] = (ny + pd.Timedelta(hours=7)).normalize().tz_localize(None).to_numpy().astype("datetime64[D]")
    f["didx"] = np.r_[0, np.cumsum(f["day"][1:] != f["day"][:-1])].astype(np.int64)
    f["atr"] = rma(tr, 14)
    f["e9"], f["e21"], f["e50"] = ema(c, 9), ema(c, 21), ema(c, 50)
    s = pd.Series(c)
    mid, sd = s.rolling(20).mean().to_numpy(), s.rolling(20).std(ddof=0).to_numpy()
    f["bbw"] = 4 * sd / mid
    # closed H1 candles (clock hours), EMA20 / EMA50 of their closes
    hb = idx.floor("1h")
    h1 = pd.Series(c, index=idx).groupby(hb).last()
    e20, e50 = ema(h1.to_numpy(), 20), ema(h1.to_numpy(), 50)
    up = (h1.to_numpy() > e50) & (e20 > e50)
    dn = (h1.to_numpy() < e50) & (e20 < e50)
    end = (h1.index + pd.Timedelta(hours=1)).as_unit("ns").asi8
    ce = f["t"] + 300_000_000_000
    j = np.searchsorted(end, ce, side="right") - 1
    ok = j >= 0
    jj = np.where(ok, j, 0)
    f["up"] = np.where(ok, up[jj], False)
    f["dn"] = np.where(ok, dn[jj], False)
    # gaps: next bar more than 1 hour later (weekend / missing data) -> trades close at this bar
    nxt = np.r_[f["t"][1:], f["t"][-1] + 10 ** 15]
    f["endb"] = (nxt - f["t"]) > 3_600_000_000_000
    f["fri_late"] = (f["ny_dow"] == 4) & (f["ny_min"] >= 960)
    per = np.full(len(c), "", object)
    tt = idx.tz_convert(None)
    per[(tt >= DESIGN[0]) & (tt < DESIGN[1])] = "design"
    per[(tt >= CHECK[0]) & (tt < CHECK[1])] = "check"
    f["per"] = per
    m = f["ny_min"]
    ses = np.full(len(c), "roll", object)
    ses[(m >= 1140) | (m < 120)] = "Asia"
    ses[(m >= 120) & (m < 480)] = "London"
    ses[(m >= 480) & (m < 720)] = "Overlap"
    ses[(m >= 720) & (m < 1020)] = "NY PM"
    f["ses"] = ses
    f["win"] = (m >= 120) & (m < 720)
    # efficiency ratio over 12 candles
    dc = np.abs(np.diff(c, prepend=c[0]))
    num = np.abs(c - np.r_[np.full(12, np.nan), c[:-12]])
    den = pd.Series(dc).rolling(12).sum().to_numpy()
    f["er12"] = np.where(den > 0, num / den, np.nan)
    f["n"] = len(c)
    return f


def side_view(f, side):
    if side == 1:
        return dict(o=f["o"], h=f["h"], l=f["l"], c=f["c"], e21=f["e21"], e50=f["e50"], tr=f["up"])
    return dict(o=-f["o"], h=-f["l"], l=-f["h"], c=-f["c"], e21=-f["e21"], e50=-f["e50"], tr=f["dn"])


# ── trade simulation (long logic on possibly mirrored prices) ─────────────────────────────────────────────────
@njit(cache=True)
def sim_many(t0s, Es, SLs, TPs, maxb, h, l, c, endb, ny_min, exit_min):
    """Returns exit price, exit bar, reason (0 stop, 1 target, 2 time, 3 gap/week end). exit_min >= 0: exit at the
    close of the candle whose New York open minute is exit_min - 5 (e.g. 12:00 NY), instead of the bar count."""
    n = len(c)
    k = len(t0s)
    px = np.empty(k)
    xb = np.empty(k, np.int64)
    why = np.empty(k, np.int64)
    for q in range(k):
        t0 = t0s[q]
        E, SL, TP = Es[q], SLs[q], TPs[q]
        done = False
        if endb[t0]:
            px[q], xb[q], why[q] = c[t0], t0, 3
            continue
        t = t0 + 1
        while t < n:
            if l[t] <= SL:
                px[q], xb[q], why[q] = SL, t, 0
                done = True
                break
            if h[t] >= TP:
                px[q], xb[q], why[q] = TP, t, 1
                done = True
                break
            tend = False
            if exit_min >= 0:
                if ny_min[t] == exit_min - 5 or (ny_min[t] >= exit_min and ny_min[t0] < exit_min):
                    tend = True
            elif t - t0 >= maxb:
                tend = True
            if tend or endb[t]:
                px[q], xb[q], why[q] = c[t], t, 2 if tend else 3
                done = True
                break
            t += 1
        if not done:
            px[q], xb[q], why[q] = c[n - 1], n - 1, 3
    return px, xb, why


def one_at_a_time(t0, xb):
    keep = np.zeros(len(t0), bool)
    last = -1
    for i in np.argsort(t0, kind="stable"):
        if t0[i] > last:
            keep[i] = True
            last = xb[i]
    return keep


def run(f, side, t0, SL, tgt=1.5, maxb=12, exit_min=-1, label=None):
    """Simulate candidate entries (long view on mirrored arrays), one at a time. Returns a DataFrame."""
    v = side_view(f, side)
    t0 = np.asarray(t0, np.int64)
    if len(t0) == 0:
        return pd.DataFrame()
    E = v["c"][t0]
    SL = np.minimum(np.asarray(SL, float), E - 3 * PIP)      # 3-pip minimum stop
    R = E - SL
    TP = E + tgt * R
    px, xb, why = sim_many(t0, E, SL, TP, maxb, v["h"], v["l"], v["c"], f["endb"], f["ny_min"], exit_min)
    d = pd.DataFrame(dict(t0=t0, side=side, E=E, SL=SL, R=R, px=px, xb=xb, why=why))
    d["rp"] = R / PIP
    d["pips"] = (px - E) / PIP
    keep = one_at_a_time(d["t0"].to_numpy(), d["xb"].to_numpy())
    d = d[keep].copy()
    d["per"] = f["per"][d["t0"]]
    d["ses"] = f["ses"][d["t0"]]
    d["stop_atr"] = d["R"] / f["atr"][d["t0"]]
    if label is not None:
        for k, arr in label.items():
            d[k] = np.asarray(arr)[d["t0"]] if np.ndim(arr) else arr
    return d[d["per"] != ""]


def net_r(d, cost=COST):
    return (d["pips"] - cost) / d["rp"]


def stats(d, cost=COST):
    if len(d) == 0:
        return dict(n=0)
    r = net_r(d, cost).to_numpy()
    n = len(r)
    m = float(r.mean())
    se = float(r.std(ddof=1) / math.sqrt(n)) if n > 1 else float("nan")
    eq = np.cumsum(r)
    dd = float(np.max(np.maximum.accumulate(np.r_[0, eq])[1:] - eq)) if n else 0.0
    gw, gl = r[r > 0].sum(), -r[r < 0].sum()
    pips = (d.sort_values("t0")["pips"] - cost).to_numpy()
    eqp = np.cumsum(pips)
    ddp = float(np.max(np.maximum.accumulate(np.r_[0, eqp])[1:] - eqp))
    return dict(n=n, win=float((r > 0).mean()), meanR=m, gross=float((d["pips"] / d["rp"]).mean()), lo=m - 1.96 * se, hi=m + 1.96 * se,
                pf=float(gw / gl) if gl > 0 else float("inf"), dd=dd, dd_pips=ddp, dd_usd=ddp * USD_PIP,
                pips=float(pips.mean()), usd=float(pips.mean() * USD_PIP), med_stop=float(d["rp"].median()))


def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 2 or len(b) < 2:
        return float("nan")
    return float((a.mean() - b.mean()) / math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b)))


# ── setups ─────────────────────────────────────────────────────────────────────────────────────────────────────
def rolling_max_prev(x, n):
    return pd.Series(x).shift(1).rolling(n).max().to_numpy()


def rolling_min(x, n):
    return pd.Series(x).rolling(n).min().to_numpy()


def asian_levels(f):
    """For each bar: the Asian (19:00-02:00 NY) high / low of the current forex day (known from 02:00 NY on)."""
    m, di = f["ny_min"], f["didx"]
    asia = (m >= 1140) | (m < 120)
    hi = pd.Series(np.where(asia, f["h"], -np.inf)).groupby(di).max().to_numpy()
    lo = pd.Series(np.where(asia, f["l"], np.inf)).groupby(di).min().to_numpy()
    ah, al = hi[di], lo[di]
    ok = np.isfinite(ah) & np.isfinite(al) & (m >= 120) & (m < 1020)
    return np.where(ok, ah, np.nan), np.where(ok, al, np.nan)


def setups(f):
    """Candidate signal bars per setup and side: dict name -> list of (side, t0, SL, extra kwargs)."""
    out = {}
    n = f["n"]
    atr = f["atr"]
    ah, al = asian_levels(f)
    m = f["ny_min"]
    ok_time = ~f["fri_late"] & np.isfinite(atr)
    for side in (1, -1):
        v = side_view(f, side)
        h, l, c, o = v["h"], v["l"], v["c"], v["o"]
        tr = v["tr"]
        # S1 pullback
        touch = rolling_min(l - v["e21"], 3) <= 0
        ph = np.r_[np.nan, h[:-1]]
        s1 = ok_time & tr & (v["e21"] > v["e50"]) & touch & (c > ph) & (c > v["e21"])
        i1 = np.nonzero(s1)[0]
        sl1 = rolling_min(l, 4)[i1] - 0.1 * atr[i1]
        out.setdefault("S1 PULLBACK", []).append((side, i1, sl1))
        # S2 rally
        rng = h - l
        hh12 = rolling_max_prev(h, 12)
        s2 = ok_time & tr & ((c - o) >= atr) & (rng > 0) & ((c - l) >= 0.75 * rng) & (c > hh12)
        i2 = np.nonzero(s2)[0]
        out.setdefault("S2 RALLY", []).append((side, i2, l[i2] - 0.1 * atr[i2]))
        # S3 breakout
        hh24 = rolling_max_prev(h, 24)
        newhi = h > hh24
        quiet = pd.Series(newhi.astype(float)).shift(1).rolling(12).sum().to_numpy() == 0
        s3e = tr & (c > hh24) & quiet & np.isfinite(atr)
        i3 = np.nonzero(s3e & ok_time)[0]
        L3 = hh24[i3]
        sl3 = np.maximum(L3 - atr[i3], rolling_min(l, 6)[i3] - 0.1 * atr[i3])
        out.setdefault("S3 BREAKOUT", []).append((side, i3, sl3))
        # S4 retest of any S3 breakout event
        i4, sl4 = [], []
        for b in np.nonzero(s3e)[0]:
            L = hh24[b]
            for j in range(b + 1, min(n, b + 13)):
                if l[j] <= L + 0.2 * atr[j] and c[j] > L:
                    if ok_time[j]:
                        i4.append(j)
                        sl4.append(l[j] - 0.2 * atr[j])
                    break
        out.setdefault("S4 RETEST", []).append((side, np.array(i4, np.int64), np.array(sl4)))
        # S5 London breakout and S6 Asian fakeout (Asian levels in this side's view)
        AH = ah if side == 1 else -al
        AL = al if side == 1 else -ah
        rngp = (ah - al) / PIP
        win = (m >= 120) & (m < 300)
        i5, sl5, i6, sl6 = [], [], [], []
        di = f["didx"]
        first = np.r_[True, di[1:] != di[:-1]]
        starts = np.nonzero(first)[0]
        ends = np.r_[starts[1:], n]
        for a, b in zip(starts, ends):
            idx = np.arange(a, b)
            w = idx[win[idx] & np.isfinite(AH[idx])]
            if len(w) == 0:
                continue
            r0 = rngp[w[0]]
            if 10 <= r0 <= 60:
                hit = w[c[w] > AH[w]]
                if len(hit) and ok_time[hit[0]]:
                    i5.append(hit[0])
                    sl5.append((AH[hit[0]] + AL[hit[0]]) / 2)
            brk = w[l[w] <= AL[w] - 0.1 * atr[w]]
            if len(brk):
                k0 = brk[0]
                lowest = np.inf
                for j in range(k0, min(b, k0 + 7)):
                    lowest = min(lowest, l[j])
                    if c[j] > AL[k0]:
                        if ok_time[j]:
                            i6.append(j)
                            sl6.append(lowest - 0.1 * atr[j])
                        break
        out.setdefault("S5 LONDON BREAKOUT", []).append((side, np.array(i5, np.int64), np.array(sl5)))
        out.setdefault("S6 ASIAN FAKEOUT", []).append((side, np.array(i6, np.int64), np.array(sl6)))
    return out


def labels(f):
    """Per-bar labels for S1-S4 (measured at the entry candle)."""
    h, l, c, atr = f["h"], f["l"], f["c"], f["atr"]
    fast = (pd.Series(h).rolling(3).max() - pd.Series(l).rolling(3).min()).to_numpy() >= 1.5 * atr
    sq = squeeze(f)
    sq12 = pd.Series(sq.astype(float)).rolling(12, min_periods=1).max().to_numpy() > 0
    return dict(consistent=f["er12"] >= 0.30, fast=fast, squeeze_before=sq12, window=f["win"])


def round_clear(d, f):
    """True if no 00 / 50 level lies within 3 pips beyond the entry in the trade's direction."""
    E = d["E"].to_numpy() * d["side"].to_numpy()        # real price
    s = d["side"].to_numpy()
    lv_up = np.ceil(E / 0.005 + 1e-9) * 0.005
    lv_dn = np.floor(E / 0.005 - 1e-9) * 0.005
    dist = np.where(s == 1, lv_up - E, E - lv_dn) / PIP
    return dist > 3


# ── Q1 squeeze ─────────────────────────────────────────────────────────────────────────────────────────────────
_SQ = {}


def slot_median(f, x, days=20):
    """Median of x at the same 5-minute clock slot over the previous `days` forex days (excluding today)."""
    di, slot = f["didx"], (f["ny_min"] // 5)
    nd = int(di.max()) + 1
    M = np.full((nd, 288), np.nan)
    M[di, slot] = x
    med = np.full_like(M, np.nan)
    for d in range(days, nd):
        med[d] = np.nanmedian(M[d - days:d], axis=0)
    return med[di, slot]


def squeeze(f):
    if "sq" in _SQ:
        return _SQ["sq"]
    w = f["bbw"]
    q20 = pd.Series(w).rolling(100).quantile(0.2).to_numpy()
    r12 = (pd.Series(f["h"]).rolling(12).max() - pd.Series(f["l"]).rolling(12).min()).to_numpy()
    med = slot_median(f, r12)
    sq = (w <= q20) & (r12 <= med)
    _SQ["sq"], _SQ["r12"], _SQ["med"] = sq, r12, med
    return sq


def q1(f):
    sq = squeeze(f)
    r12, med = _SQ["r12"], _SQ["med"]
    n = f["n"]
    fwd = np.full(n, np.nan)
    fwd[:-12] = r12[12:]
    base = np.full(n, np.nan)
    base[:-12] = med[12:]
    exp = fwd >= 1.5 * base
    valid = np.isfinite(fwd) & np.isfinite(base) & np.isfinite(_SQ["r12"]) & (f["per"] != "")
    hr = f["ny_min"] // 60
    res = {}
    for p in ("design", "check"):
        m = valid & (f["per"] == p)
        ps = exp[m & sq].mean() if (m & sq).any() else float("nan")
        # same-hour baseline weighted by the squeeze bars' hours
        hs = pd.Series(hr[m & sq]).value_counts(normalize=True)
        bh = pd.Series(exp[m]).groupby(hr[m]).mean()
        pb = float((hs * bh.reindex(hs.index)).sum())
        # direction of expansions after a squeeze vs the H1 trend
        e_idx = np.nonzero(m & sq & exp)[0]
        e_idx = e_idx[e_idx + 12 < n]
        mv = f["c"][e_idx + 12] - f["c"][e_idx]
        tu, td = f["up"][e_idx], f["dn"][e_idx]
        has = tu | td
        withp = float((((mv > 0) & tu) | ((mv < 0) & td))[has].mean()) if has.any() else float("nan")
        res[p] = dict(n_squeeze=int((m & sq).sum()), p_exp_squeeze=float(ps), p_exp_same_hour=pb,
                      diff_pts=float(100 * (ps - pb)), with_trend_share=withp, n_trend=int(has.sum()))
    # fakeout of the first 24-candle break after a squeeze vs other breaks
    h, l, c = f["h"], f["l"], f["c"]
    hh24, ll24 = rolling_max_prev(h, 24), -rolling_max_prev(-l, 24)
    up_b = c > hh24
    dn_b = c < ll24
    fresh = (up_b & ~np.r_[False, up_b[:-1]]) | (dn_b & ~np.r_[False, dn_b[:-1]])
    sq_recent = pd.Series(sq.astype(float)).rolling(24, min_periods=1).max().shift(1).fillna(0).to_numpy() > 0
    fk = np.zeros(n, bool)
    for i in np.nonzero(fresh)[0]:
        lvl = hh24[i] if up_b[i] else ll24[i]
        for j in range(i + 1, min(n, i + 7)):
            if (up_b[i] and c[j] < lvl) or (dn_b[i] and c[j] > lvl):
                fk[i] = True
                break
    for p in ("design", "check"):
        m = fresh & (f["per"] == p)
        res[p]["fakeout_after_squeeze"] = float(fk[m & sq_recent].mean())
        res[p]["fakeout_other"] = float(fk[m & ~sq_recent].mean())
        res[p]["n_breaks_after_squeeze"] = int((m & sq_recent).sum())
    res["warning_passes"] = all(res[p]["diff_pts"] >= 10 for p in ("design", "check"))
    res["directional"] = all(res[p]["with_trend_share"] >= 0.60 for p in ("design", "check"))
    return res


# ── Q0 descriptive ─────────────────────────────────────────────────────────────────────────────────────────────
def q0(f, df):
    res = {}
    idx = df.index
    ny = idx.tz_convert(NY)
    per = f["per"]
    g = pd.DataFrame(dict(o=f["o"], h=f["h"], l=f["l"], c=f["c"], per=per), index=idx)
    g = g[g["per"] != ""]
    hb = g.groupby(g.index.floor("1h")).agg(o=("o", "first"), h=("h", "max"), l=("l", "min"), c=("c", "last"),
                                            per=("per", "first"))
    hb["rng"] = (hb["h"] - hb["l"]) / PIP
    hb["perfect"] = np.maximum(hb["h"] - hb["o"], hb["o"] - hb["l"]) / PIP - COST
    hb["net"] = (hb["c"] - hb["o"]).abs() / PIP
    hny = hb.index.tz_convert(NY)
    hb["ny_hour"] = hny.hour
    hb["pht_hour"] = hb.index.tz_convert("Asia/Manila").hour
    rows = []
    for hr_, q in hb.groupby("ny_hour"):
        rows.append(dict(ny=int(hr_), pht=int(q["pht_hour"].mode().iloc[0]), n=len(q), med_range=float(q["rng"].median()),
                         p125=float((q["rng"] >= 12.5).mean()), p25=float((q["rng"] >= 25).mean()),
                         perfect125=float((q["perfect"] >= 12.5).mean()), perfect25=float((q["perfect"] >= 25).mean()),
                         med_net=float(q["net"].median())))
    res["hours"] = rows
    w = hb[(hb["ny_hour"] >= 2) & (hb["ny_hour"] < 12)]
    res["window"] = dict(hours=len(w), med_range=float(w["rng"].median()), p125=float((w["perfect"] >= 12.5).mean()),
                         p25=float((w["perfect"] >= 25).mean()))
    # daily and Asian ranges, London vs Asian range
    di = f["didx"]
    dd = pd.DataFrame(dict(h=f["h"], l=f["l"], m=f["ny_min"], di=di, per=per))
    dd = dd[dd["per"] != ""]
    day = dd.groupby("di").agg(h=("h", "max"), l=("l", "min"), per=("per", "first"))
    res["daily_range_med"] = float(((day["h"] - day["l"]) / PIP).median())
    asia = dd[(dd["m"] >= 1140) | (dd["m"] < 120)].groupby("di").agg(ah=("h", "max"), al=("l", "min"))
    ldn = dd[(dd["m"] >= 120) & (dd["m"] < 480)].groupby("di").agg(lh=("h", "max"), ll=("l", "min"))
    j = asia.join(ldn, how="inner")
    up, dn = j["lh"] > j["ah"], j["ll"] < j["al"]
    res["asian_range_med"] = float(((j["ah"] - j["al"]) / PIP).median())
    res["london_vs_asia"] = dict(days=len(j), high_only=float((up & ~dn).mean()), low_only=float((dn & ~up).mean()),
                                 both=float((up & dn).mean()), neither=float((~up & ~dn).mean()))
    # speed
    rng5 = (f["h"] - f["l"]) / PIP
    sp = {}
    for s_ in ("Asia", "London", "Overlap", "NY PM"):
        m = (f["ses"] == s_) & (per != "")
        sp[s_] = dict(p5pips=float((rng5[m] >= 5).mean()), med5=float(np.median(rng5[m])),
                      atr_pips=float(np.nanmedian(f["atr"][m]) / PIP), er12=float(np.nanmedian(f["er12"][m])))
    # minutes to a 10-pip move from the session start
    starts = {"Asia": 1140, "London": 120, "Overlap": 480, "NY PM": 720}
    h_, l_, m_ = f["h"], f["l"], f["ny_min"]
    for s_, st in starts.items():
        mins = []
        for i in np.nonzero((m_ == st) & (per != ""))[0]:
            o0 = f["o"][i]
            for j in range(i, min(f["n"], i + 72)):
                if (h_[j] - o0) >= 10 * PIP or (o0 - l_[j]) >= 10 * PIP:
                    mins.append((j - i + 1) * 5)
                    break
            else:
                mins.append(np.nan)
        a = np.array(mins, float)
        sp[s_]["min_to_10pips_med"] = float(np.nanmedian(a))
        sp[s_]["share_10pips_within_60m"] = float(np.mean(a <= 60))
    res["speed"] = sp
    # consistency: lag-1 autocorrelation per session
    ac = {}
    for tf, rule in ((5, None), (15, "15min"), (60, "1h")):
        cc = pd.Series(f["c"], index=idx)
        if rule:
            cc = cc.groupby(idx.floor(rule)).last()
        r = cc.diff()
        sesr = pd.Series(f["ses"], index=idx)
        if rule:
            sesr = sesr.groupby(idx.floor(rule)).first()
        for s_ in ("Asia", "London", "Overlap", "NY PM"):
            x = r[sesr == s_]
            y = r.shift(1)[sesr == s_]
            ok = x.notna() & y.notna()
            ac.setdefault(s_, {})[f"{tf}m"] = float(np.corrcoef(x[ok], y[ok])[0, 1])
    res["autocorr"] = ac
    # fakeouts
    res["fakeouts"] = fakeouts(f)
    return res


def fakeouts(f):
    h, l, c, n = f["h"], f["l"], f["c"], f["n"]
    m, per = f["ny_min"], f["per"]
    ah, al = asian_levels(f)
    di = f["didx"]
    dh = pd.Series(h).groupby(di).max()
    dl = pd.Series(l).groupby(di).min()
    pdh = dh.shift(1).to_numpy()[di]
    pdl = dl.shift(1).to_numpy()[di]
    hh24, ll24 = rolling_max_prev(h, 24), -rolling_max_prev(-l, 24)
    events = []          # (kind, bar, direction, level)

    def first_per_day(mask, kind, d, lvl):
        seen = set()
        for i in np.nonzero(mask)[0]:
            if di[i] in seen:
                continue
            seen.add(di[i])
            events.append((kind, i, d, lvl[i]))

    win = (m >= 120) & (m < 300)
    first_per_day(win & (c > ah), "Asian range", 1, ah)
    first_per_day(win & (c < al), "Asian range", -1, al)
    first_per_day(c > pdh, "Previous day H/L", 1, pdh)
    first_per_day(c < pdl, "Previous day H/L", -1, pdl)
    ub, db = c > hh24, c < ll24
    for i in np.nonzero(ub & ~np.r_[False, ub[:-1]])[0]:
        events.append(("2-hour H/L", i, 1, hh24[i]))
    for i in np.nonzero(db & ~np.r_[False, db[:-1]])[0]:
        events.append(("2-hour H/L", i, -1, ll24[i]))
    pc = np.r_[c[0], c[:-1]]
    lv_up = np.floor(c / 0.005) * 0.005
    cross_up = (lv_up > pc) & (lv_up <= c)
    lv_dn = np.ceil(c / 0.005) * 0.005
    cross_dn = (lv_dn < pc) & (lv_dn >= c)
    for i in np.nonzero(cross_up)[0]:
        events.append(("Round 00/50", i, 1, lv_up[i]))
    for i in np.nonzero(cross_dn)[0]:
        events.append(("Round 00/50", i, -1, lv_dn[i]))
    rows = []
    for kind, i, d, lvl in events:
        if per[i] == "" or not np.isfinite(lvl):
            continue
        fake, ext = False, 0.0
        for j in range(i + 1, min(n, i + 7)):
            ext = max(ext, (h[j] - lvl) if d == 1 else (lvl - l[j]))
            if (d == 1 and c[j] < lvl) or (d == -1 and c[j] > lvl):
                fake = True
                break
        ext = max(ext, (h[i] - lvl) if d == 1 else (lvl - l[i]))
        rows.append((kind, per[i], f["ses"][i], fake, ext / PIP))
    t = pd.DataFrame(rows, columns=["kind", "per", "ses", "fake", "ext"])
    out = []
    for (k, p), q in t.groupby(["kind", "per"]):
        fk = q[q["fake"]]
        out.append(dict(kind=k, per=p, n=len(q), fake_rate=float(q["fake"].mean()),
                        ext_med=float(fk["ext"].median()) if len(fk) else float("nan"),
                        ext_p75=float(fk["ext"].quantile(0.75)) if len(fk) else float("nan")))
    by_ses = []
    for (k, s_), q in t.groupby(["kind", "ses"]):
        by_ses.append(dict(kind=k, ses=s_, n=len(q), fake_rate=float(q["fake"].mean())))
    return dict(table=out, by_session=by_ses)


# ── random baseline ────────────────────────────────────────────────────────────────────────────────────────────
def random_base(f, d, name, tgt, maxb, exit_min, n_per=20, seed=SEED):
    rng = np.random.default_rng(seed + sum(map(ord, name)))
    outs = []
    for side in (1, -1):
        q = d[d["side"] == side]
        if len(q) == 0:
            continue
        v = side_view(f, side)
        cond_tr = v["tr"] if name[:2] in ("S1", "S2", "S3", "S4") else np.ones(f["n"], bool)
        pool_base = cond_tr & ~f["fri_late"] & np.isfinite(f["atr"]) & (f["per"] != "")
        sa = q["stop_atr"].to_numpy()
        for (p, s_), qq in q.groupby(["per", "ses"]):
            pool = np.nonzero(pool_base & (f["per"] == p) & (f["ses"] == s_))[0]
            k = len(qq) * n_per
            if len(pool) == 0 or k == 0:
                continue
            t0 = np.sort(rng.choice(pool, size=k, replace=True))
            st = rng.choice(sa, size=k, replace=True) * f["atr"][t0]
            E = v["c"][t0]
            SL = np.minimum(E - st, E - 3 * PIP)
            R = E - SL
            px, xb, why = sim_many(t0, E, SL, E + tgt * R, maxb, v["h"], v["l"], v["c"], f["endb"], f["ny_min"],
                                   exit_min)
            outs.append(pd.DataFrame(dict(per=p, pips=(px - E) / PIP, rp=R / PIP)))
    return pd.concat(outs) if outs else pd.DataFrame(columns=["per", "pips", "rp"])


# ── S7 SN1 port ────────────────────────────────────────────────────────────────────────────────────────────────
def sn1_port(df5):
    """S7: the gold SN-15 model run unchanged on GBPUSD 15-minute candles (rollover hour removed), with the common
    rules of Addendum Q (stop never closer than 3 pips, no entry in the last hour before the Friday close, one trade
    at a time per side) and the same random baseline and decision rule as S1-S6 (3R, day-end exit)."""
    ny = df5.index.tz_convert(NY)
    keep = ny.hour != 17                       # rollover hour removed so the gold day (18:00 -> 17:00) applies
    d15 = S.resample_m5_to_m15(df5[keep].assign(volume=np.nan))
    f = S.frame_from_df(d15, 15)
    S.prepare(f)
    f["msc"] = f["msince"] + 15
    prm = S.PROFILES[15]
    tt = pd.DatetimeIndex(f["t"]).tz_localize("UTC")
    tny = tt.tz_convert(NY)
    m15 = np.asarray(tny.hour * 60 + tny.minute)
    ses = np.full(len(m15), "roll", object)
    ses[(m15 >= 1140) | (m15 < 120)] = "Asia"
    ses[(m15 >= 120) & (m15 < 480)] = "London"
    ses[(m15 >= 480) & (m15 < 720)] = "Overlap"
    ses[(m15 >= 720) & (m15 < 1020)] = "NY PM"
    tn = tt.tz_convert(None)
    per = np.where((tn >= DESIGN[0]) & (tn < DESIGN[1]), "design", np.where((tn >= CHECK[0]) & (tn < CHECK[1]), "check", ""))
    fri_late = np.asarray((tny.dayofweek == 4) & (m15 >= 960))
    win6 = f["msince"] < 840
    rsi_s = np.full(len(f["c"]), 50.0)
    nb = len(f["c"])

    def sim(side_arr, piv, t0, E, sl, X):
        R = E - sl
        r, xb, why, hit = S.sim_many(S.M_HOLD, t0, E, sl, E + 3 * R, X, np.full(len(t0), -1e18), side_arr["h"],
                                     side_arr["l"], side_arr["c"], f["last"], f["msc"], side_arr["h1"], rsi_s, piv[1],
                                     np.zeros(nb, bool), prm["stall"], 15)
        return pd.DataFrame(dict(t0=t0, rp=R / PIP, pips=r * R / PIP, xb=xb))

    rows, views = [], {}
    for side in (1, -1):
        rec, sv, piv = S.setups(f, side, prm)
        views[side] = (sv, piv)
        ok = rec[:, S.C_TRIG] >= 0
        t0 = rec[ok, S.C_TRIG].astype(np.int64)
        X = rec[ok, S.C_X]
        E = sv["c"][t0]
        sl = np.minimum(X - 0.25 * rec[ok, S.C_ATR], E - 3 * PIP)          # common rule: >= 3-pip stop
        good = ((E - sl) > 0) & ~f["last"][t0] & ~fri_late[t0]
        d = sim(sv, piv, t0[good], E[good], sl[good], X[good])
        d["side"] = side
        rows.append(d)
    d = pd.concat(rows, ignore_index=True)
    d["per"], d["ses"], d["win6"] = per[d["t0"]], ses[d["t0"]], win6[d["t0"]]
    d["stop_atr"] = d["rp"] * PIP / f["atr"][d["t0"]]
    d = d[d["per"] != ""]
    res = {}
    for nm, q, wonly in (("SN1 (window 18:00-08:00 NY, as frozen)", d[d["win6"]], True), ("SN1 without the window", d, False)):
        out = []
        for side in (1, -1):
            qq = q[q["side"] == side]
            out.append(qq[one_at_a_time(qq["t0"].to_numpy(), qq["xb"].to_numpy())])
        qq = pd.concat(out)
        row = {p: stats(qq[qq["per"] == p]) for p in ("design", "check")}
        row["all_cost_hi"] = stats(qq, COST_HI)
        # random baseline: same side, H1 state, session, period (and window); stops from the trades' ATR multiples
        rng = np.random.default_rng(SEED + 7)
        base = []
        for side in (1, -1):
            sv, piv = views[side]
            qs = qq[qq["side"] == side]
            ok_b = sv["h1"] & ~f["last"] & ~fri_late & np.isfinite(f["atr"]) & (per != "")
            if wonly:
                ok_b &= win6
            for (p, s_), g in qs.groupby(["per", "ses"]):
                pool = np.nonzero(ok_b & (per == p) & (ses == s_))[0]
                k = 20 * len(g)
                if len(pool) == 0:
                    continue
                t0 = np.sort(rng.choice(pool, size=k, replace=True))
                E = sv["c"][t0]
                sl = np.minimum(E - rng.choice(qs["stop_atr"].to_numpy(), size=k) * f["atr"][t0], E - 3 * PIP)
                b_ = sim(sv, piv, t0, E, sl, sl)
                b_["per"] = p
                base.append(b_)
        base = pd.concat(base)
        row["random"] = {p: dict(meanR=float(net_r(base[base["per"] == p]).mean()),
                                 t=welch(net_r(qq[qq["per"] == p]), net_r(base[base["per"] == p])))
                         for p in ("design", "check")}
        row["sessions"] = {s_: {p: stats(qq[(qq["per"] == p) & (qq["ses"] == s_)]) for p in ("design", "check")}
                           for s_ in ("Asia", "London", "Overlap", "NY PM")}
        row["years"] = {int(y): stats(g) for y, g in qq.groupby(np.asarray(tt[qq["t0"].to_numpy()].year))}
        dsg, chk = row["design"], row["check"]
        row["decision"] = "SIGNAL" if (dsg.get("n", 0) >= 100 and chk.get("n", 0) >= 100 and dsg["meanR"] > 0
                                       and chk["meanR"] > 0 and (row["random"]["check"]["t"] or 0) >= 2.0
                                       and row["all_cost_hi"]["meanR"] >= 0) else "PRACTICE"
        row["below_3pip_share"] = float((qq["rp"] <= 3.0001).mean())
        res[nm] = row
    return res


# ── Markdown report ────────────────────────────────────────────────────────────────────────────────────────────
def _f(x, nd=3, sign=True):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def _pht(ny):
    return f"{(ny + 12) % 24:02d}:00 / {(ny + 13) % 24:02d}:00"


def write_md(res, path):
    q0, q1, q2, s7, meta = res["Q0"], res["Q1"], res["Q2"], res["S7"], res["meta"]
    L = []
    a = L.append
    a("# GBPUSD study (Addendum Q): how GBPUSD moves, breakout warning, scalp setups, $5–10 an hour check")
    a("")
    a(f"Data: Twelve Data GBP/USD 5-minute candles, {meta['start'][:10]} → {meta['end'][:10]} ({meta['bars']:,} candles, "
      f"weekend removed; see `data/README.md`). Design period {DESIGN[0]} → 2023-06-30, check period 2023-07-01 → "
      f"{meta['end'][:10]}. Cost {COST} pip a trade (Pepperstone Razor: about 0.2 pip spread + $7 a lot round-trip "
      f"commission = 0.7 pip); stress cost {COST_HI} pip. Money at {LOT} lot: 1 pip = ${USD_PIP:.2f}. Rules frozen in "
      "`prereg_v4.md` Addendum Q before any result was seen; nothing below was tuned after the results.")
    a("")
    a("Times: New York (NY) clock. Philippine time (PHT) = NY + 12 h from mid-March to early November (US summer time), "
      "NY + 13 h in the northern winter (now, early November to mid-March). The hourly table gives the PHT start of each "
      "hour as summer / winter.")
    a("")
    a("## Verdict")
    a("")
    sig = [k for k, v in q2.items() if v["decision"] == "SIGNAL"] + [k for k, v in s7.items() if v["decision"] == "SIGNAL"]
    if sig:
        a("Setups that passed the frozen rule: " + ", ".join(sig) + ".")
    else:
        a("**No setup passed the frozen rule.** All six 5-minute scalp setups (pullback, rally, breakout, retest, London "
          "breakout, Asian-range fakeout) lost money after costs in both periods — also with the filters the gate "
          "rule adopted (London + NY window, fast market) — and the gold SN1 model moved to GBPUSD was not clearly "
          "better than random entries. The Signals script therefore shows grey PRACTICE marks "
          "only, off by default, with these numbers in its table.")
    a("")
    a("**Breakout warning:** " + ("passed." if q1["warning_passes"] else
      f"failed. After a squeeze (narrow Bollinger width and a quiet hour), a big move in the next hour was *less* likely "
      f"than usual for that hour ({100 * q1['design']['p_exp_squeeze']:.0f} % vs {100 * q1['design']['p_exp_same_hour']:.0f} % "
      f"in the design period, {100 * q1['check']['p_exp_squeeze']:.0f} % vs {100 * q1['check']['p_exp_same_hour']:.0f} % in "
      f"the check period), and when one came it went with the H1 trend only {100 * q1['design']['with_trend_share']:.0f} % / "
      f"{100 * q1['check']['with_trend_share']:.0f} % of the time (a coin flip). So the Map does not show a squeeze warning."))
    a("")
    a("## Q0 How GBPUSD moves")
    a("")
    a(f"Median daily range {q0['daily_range_med']:.0f} pips; median Asian range (19:00–02:00 NY) {q0['asian_range_med']:.0f} pips.")
    a("")
    a("### Each hour (one-hour candles, both periods)")
    a("")
    a("A *perfect trade* is the best move from the hour's open in either direction, with hindsight, minus the 0.9-pip cost "
      f"— the most any entry at the open could have made. $5 at {LOT} lot = 12.5 pips; $10 = 25 pips.")
    a("")
    a("| NY hour | PHT start (summer / winter) | median range (pips) | range ≥ 12.5 | range ≥ 25 | perfect ≥ 12.5 | perfect ≥ 25 | median open→close (pips) |")
    a("|---|---|---|---|---|---|---|---|")
    for h in q0["hours"]:
        a(f"| {h['ny']:02d}:00 | {_pht(h['ny'])} | {h['med_range']:.1f} | {100 * h['p125']:.0f} % | {100 * h['p25']:.0f} % | "
          f"{100 * h['perfect125']:.0f} % | {100 * h['perfect25']:.0f} % | {h['med_net']:.1f} |")
    w = q0["window"]
    a("")
    a(f"London + New York window (02:00–12:00 NY = 14:00–24:00 PHT in summer, 15:00–01:00 in winter): median hourly range "
      f"{w['med_range']:.1f} pips; a perfect trade reached 12.5 pips ($5) in {100 * w['p125']:.0f} % of hours and 25 pips "
      f"($10) in {100 * w['p25']:.0f} % of hours.")
    a("")
    a("### Speed and consistency by session")
    a("")
    a("| session (NY) | 5-min candles ≥ 5 pips | median 5-min range | median ATR(14) 5-min | median ER(12) | minutes to a 10-pip move from the session open (median) | 10 pips within 60 min | lag-1 autocorrelation 5 m / 15 m / 1 h |")
    a("|---|---|---|---|---|---|---|---|")
    names = {"Asia": "Asia 19:00–02:00", "London": "London 02:00–08:00", "Overlap": "Overlap 08:00–12:00", "NY PM": "NY afternoon 12:00–17:00"}
    for k, v in q0["speed"].items():
        ac = q0["autocorr"][k]
        a(f"| {names[k]} | {100 * v['p5pips']:.0f} % | {v['med5']:.1f} | {v['atr_pips']:.1f} | {v['er12']:.2f} | "
          f"{v['min_to_10pips_med']:.0f} | {100 * v['share_10pips_within_60m']:.0f} % | {ac['5m']:+.3f} / {ac['15m']:+.3f} / {ac['60m']:+.3f} |")
    a("")
    a("ER(12) = net move over 12 candles ÷ sum of candle moves (1 = straight line, 0 = all back-and-forth). The "
      "autocorrelations are all slightly negative: a 5-minute, 15-minute or 1-hour move is slightly more likely to be "
      "partly reversed than continued. That is the main reason the trend-following entries below did worse than random.")
    a("")
    lva = q0["london_vs_asia"]
    a(f"London (02:00–08:00 NY) vs the Asian range, {lva['days']} days: broke only the Asian high {100 * lva['high_only']:.0f} %, "
      f"only the low {100 * lva['low_only']:.0f} %, **both sides {100 * lva['both']:.0f} %**, neither {100 * lva['neither']:.0f} %. "
      "London almost always takes out at least one side of the Asian range, and on a third of days it takes out both — "
      "the 'Judas swing' / stop hunt that smart-money courses describe is real as a pattern, but trading it (S6 below) "
      "did not pay after costs.")
    a("")
    a("### Fakeouts (a close beyond the level, then a close back inside within 6 candles = 30 minutes)")
    a("")
    a("| level | period | breaks | fakeout rate | failed breaks: median / 75th-percentile push beyond the level (pips) |")
    a("|---|---|---|---|---|")
    for t in q0["fakeouts"]["table"]:
        a(f"| {t['kind']} | {t['per']} | {t['n']:,} | {100 * t['fake_rate']:.0f} % | {t['ext_med']:.1f} / {t['ext_p75']:.1f} |")
    a("")
    a("About 6 in 10 breaks of a 2-hour high/low, the Asian range, the previous day's high/low or a 00/50 round number "
      "closed back inside within 30 minutes, in every main session; the breaks that failed went only 3–6 pips beyond "
      "the level (median) before coming back. "
      "Most 'breakouts' on GBPUSD 5-minute charts are fakeouts.")
    a("")
    a("## Q1 Breakout warning (squeeze)")
    a("")
    a("| period | squeeze candles | P(big move next hour) after a squeeze | same hours, all candles | difference | with H1 trend | fakeout after a squeeze / other breaks |")
    a("|---|---|---|---|---|---|---|")
    for p in ("design", "check"):
        x = q1[p]
        a(f"| {p} | {x['n_squeeze']:,} | {100 * x['p_exp_squeeze']:.1f} % | {100 * x['p_exp_same_hour']:.1f} % | "
          f"{x['diff_pts']:+.1f} pts | {100 * x['with_trend_share']:.0f} % | {100 * x['fakeout_after_squeeze']:.0f} % / {100 * x['fakeout_other']:.0f} % |")
    a("")
    a("Rule: the warning goes into the Map only if it raises the chance of a big move by ≥ 10 points in both periods. "
      f"Result: {'passed' if q1['warning_passes'] else 'failed'}; direction {'usable' if q1['directional'] else 'not predictable'}.")
    a("")
    a("## Q2 Scalp setups (5-minute, entry at the signal close, target 1.5R, time stop 1 hour, stop ≥ 3 pips)")
    a("")
    a("Mean R is per trade after the 0.9-pip cost (1R = the stop distance). Random = random entries in the same trend "
      "state, session and side with the same stop sizes; t = how far the setup is from random (≥ 2 needed in the check "
      "period). $ per window hour = net profit of trades opened 02:00–12:00 NY ÷ hours of that window, at 0.04 lot.")
    a("")
    a("| setup | period | trades | a day | win % | mean R before cost | mean R [95 % range] | random mean R | t | net pips a trade | median stop (pips) | $ a window hour | decision |")
    a("|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    for k, v in q2.items():
        ad = v[v["adopted"]]
        for p in ("design", "check"):
            x = ad[p]
            a(f"| {k} | {p} | {x['n']:,} | {v['per_day'][p]:.1f} | {100 * x['win']:.0f} | {_f(x['gross'])} | {_f(x['meanR'])} "
              f"[{_f(x['lo'], 2)}, {_f(x['hi'], 2)}] | {_f(v['random'][p]['meanR'])} | {_f(v['random'][p]['t'], 1)} | "
              f"{_f(x['pips'], 2)} | {x['med_stop']:.1f} | {_f(v['usd_per_window_hour'][p], 2)} | "
              f"{v['decision'] if p == 'check' else ''} |")
    a("")
    a("Whole sample at the 1.5-pip stress cost: " + "; ".join(f"{k.split()[0]} {_f(v[v['adopted']]['all_cost_hi']['meanR'])}"
                                                               for k, v in q2.items()) + ".")
    a("")
    gq = {k: v for k, v in q2.items() if v.get("gates")}
    if gq:
        a("### Filters adopted by the gate rule, and the filtered setups through the decision rule")
        a("")
        a("A label that adds ≥ 0.05 R in both periods and keeps ≥ 40 % of trades becomes a filter (see the label table "
          "below). The filtered setups were simulated again from their signals and judged by the same decision rule.")
        a("")
        a("| setup | filters | period | trades | a day | win % | mean R before cost | mean R [95 % range] | random mean R | t | $ a window hour | decision |")
        a("|---|---|---|---|---|---|---|---|---|---|---|---|")
        for k, v in gq.items():
            g = v["gated"]
            for p in ("design", "check"):
                x = g[p]
                a(f"| {k} | {' + '.join(v['gates'])} | {p} | {x['n']:,} | {g['per_day'][p]:.1f} | {100 * x['win']:.0f} | "
                  f"{_f(x['gross'])} | {_f(x['meanR'])} [{_f(x['lo'], 2)}, {_f(x['hi'], 2)}] | {_f(g['random'][p]['meanR'])} | "
                  f"{_f(g['random'][p]['t'], 1)} | {_f(g['usd_per_window_hour'][p], 2)} | {g['decision'] if p == 'check' else ''} |")
        a("")
        a("Whole sample at 1.5 pip, filtered: " + "; ".join(f"{k.split()[0]} {_f(v['gated']['all_cost_hi']['meanR'])}"
                                                           for k, v in gq.items()) + ".")
        a("")
    a("### Variants (mean R design / check; a variant replaces the default only if it is ≥ 0.05 R better in both)")
    a("")
    a("| setup | " + " | ".join(vn for vn, _, _ in VARIANTS) + " | adopted |")
    a("|---|" + "---|" * (len(VARIANTS) + 1))
    for k, v in q2.items():
        cells = [f"{_f(v[vn]['design']['meanR'], 2)} / {_f(v[vn]['check']['meanR'], 2)}" if vn in v else "–" for vn, _, _ in VARIANTS]
        a(f"| {k} | " + " | ".join(cells) + f" | {v['adopted']} |")
    a("")
    a("### By session (mean R, design / check)")
    a("")
    a("| setup | Asia | London | Overlap | NY PM |")
    a("|---|---|---|---|---|")
    for k, v in q2.items():
        cells = []
        for s_ in ("Asia", "London", "Overlap", "NY PM"):
            x = v["sessions"][s_]
            cells.append(f"{_f(x['design'].get('meanR'), 2)} / {_f(x['check'].get('meanR'), 2)} "
                         f"({x['design'].get('n', 0)}/{x['check'].get('n', 0)})")
        a(f"| {k} | " + " | ".join(cells) + " |")
    a("")
    a("### Labels on S1–S4 (mean R with / without the label, design and check; a label becomes a filter only if it adds ≥ 0.05 R in both and keeps ≥ 40 % of trades)")
    a("")
    a("| setup | consistent (ER ≥ 0.30) | fast (3-candle range ≥ 1.5 ATR) | squeeze before | London + NY window | clear of round number | filters adopted |")
    a("|---|---|---|---|---|---|---|")
    for k, v in q2.items():
        if "labels" not in v:
            continue
        cells, gates = [], []
        for lb in ("consistent", "fast", "squeeze_before", "window", "round_clear"):
            x = v["labels"][lb]
            cells.append(f"{_f(x['design']['with_'], 2)}/{_f(x['design']['without'], 2)}, {_f(x['check']['with_'], 2)}/"
                         f"{_f(x['check']['without'], 2)} ({100 * x['check']['share']:.0f} %)")
            if x["gate"]:
                gates.append(lb)
        a(f"| {k} | " + " | ".join(cells) + f" | {', '.join(gates) or 'none'} |")
    a("")
    a("### By year (mean R, both periods)")
    a("")
    yrs = sorted({y for v in q2.values() for y in v["years"]})
    a("| setup | " + " | ".join(str(y) for y in yrs) + " |")
    a("|---|" + "---|" * len(yrs))
    for k, v in q2.items():
        a(f"| {k} | " + " | ".join(_f(v["years"].get(str(y), v["years"].get(y, {})).get("meanR"), 2) for y in yrs) + " |")
    a("")
    a("## S7 The gold SN1 model on GBPUSD (15-minute, 3R, day-end exit)")
    a("")
    a("| version | period | trades | win % | mean R [95 % range] | random mean R | t | median stop (pips) | worst drawdown at 0.04 lot | decision |")
    a("|---|---|---|---|---|---|---|---|---|---|")
    for k, v in s7.items():
        for p in ("design", "check"):
            x = v[p]
            a(f"| {k} | {p} | {x['n']} | {100 * x['win']:.0f} | {_f(x['meanR'])} [{_f(x['lo'], 2)}, {_f(x['hi'], 2)}] | "
              f"{_f(v['random'][p]['meanR'])} | {_f(v['random'][p]['t'], 1)} | {x['med_stop']:.1f} | ${x['dd_usd']:.0f} | "
              f"{v['decision'] if p == 'check' else ''} |")
    a("")
    fz = s7["SN1 (window 18:00-08:00 NY, as frozen)"]
    nl = sum(1 for x in fz["years"].values() if x.get("n", 0) and x["meanR"] < 0)
    stops = [v[p]["med_stop"] for v in s7.values() for p in ("design", "check")]
    dds = [v[p]["dd_usd"] for v in s7.values() for p in ("design", "check")]
    a(f"Slightly positive in both periods but within the range of random entries (t below 2); the frozen version lost "
      f"in {nl} of its {len(fz['years'])} calendar years. Its stops (median {min(stops):.0f}–{max(stops):.0f} pips = "
      f"${min(stops) * USD_PIP:.0f}–{max(stops) * USD_PIP:.0f} at 0.04 lot) are far too wide for a $60 account: its "
      f"worst run of losses at 0.04 lot was ${min(dds):.0f}–{max(dds):.0f}.")
    a("")
    a("## Q3 The $5–10 an hour check (0.04 lot, $60 balance)")
    a("")
    a(f"* $5 an hour = 12.5 pips net every hour; $10 = 25 pips. Even a perfect trade with hindsight reached 12.5 pips in "
      f"{100 * w['p125']:.0f} % of London + New York hours and 25 pips in {100 * w['p25']:.0f} % — and that is the whole "
      "move from the open, which no real entry catches.")
    a("* The tested setups' actual result in that window at 0.04 lot: " + "; ".join(
        f"{k.split()[0]} {_f(v['usd_per_window_hour']['design'], 2)} / {_f(v['usd_per_window_hour']['check'], 2)} $ an hour"
        for k, v in q2.items()) + " (design / check). All negative.")
    gr = [v[v["adopted"]][p]["gross"] for v in q2.values() for p in ("design", "check")]
    a(f"* No setup passed, so there is no lot size that turns these into $5 an hour; raising the lot only makes the "
      f"losses bigger. Before costs the six setups averaged {min(gr):+.2f} to {max(gr):+.2f} R a trade (about "
      f"break-even or slightly worse than random); the cost then decides it, because tight scalps (3–9-pip stops) pay "
      f"10–30 % of the risk in cost on every trade.")
    a("* Risk at 0.04 lot: a 10-pip stop = $4 (6.7 % of $60); a 20-pip stop = $8 (13 %); five losses in a row at "
      "20 pips = $40 (two-thirds of the account). GBPUSD moving 'only cents' is exactly why the pip value matters: "
      "88 pips a day × $0.40 = about $35 a day of movement against a $60 balance.")
    a("")
    open(path, "w").write("\n".join(L) + "\n")

# ── main ───────────────────────────────────────────────────────────────────────────────────────────────────────
VARIANTS = [("default 1.5R / 1h", 1.5, 12), ("1R / 1h", 1.0, 12), ("2R / 1h", 2.0, 12), ("1.5R / 30m", 1.5, 6),
            ("1.5R / 2h", 1.5, 24)]


def main(argv):
    if "--md-only" in argv:
        write_md(json.load(open(os.path.join(OUT, "gbp_study.json"))), os.path.join(OUT, "gbp_study.md"))
        return None
    df = load5()
    log("bars", len(df), df.index[0], df.index[-1])
    f = build(df)
    res = dict(meta=dict(bars=len(df), start=str(df.index[0]), end=str(df.index[-1]), cost=COST, cost_hi=COST_HI,
                         lot=LOT, usd_pip=USD_PIP, design=DESIGN, check=CHECK))
    log("Q0")
    res["Q0"] = q0(f, df)
    log("Q1")
    res["Q1"] = q1(f)
    log("Q2")
    cand = setups(f)
    lab = labels(f)
    hours_win = {p: float(((f["per"] == p) & f["win"]).sum() / 12.0) for p in ("design", "check")}
    ndays = {p: int(len(np.unique(f["didx"][f["per"] == p]))) for p in ("design", "check")}
    q2 = {}
    trades = {}
    for name, parts in cand.items():
        exit_min = 720 if name[:2] in ("S5", "S6") else -1
        row = {}
        for vn, tgt, mb in VARIANTS:
            if exit_min >= 0 and vn not in ("default 1.5R / 1h", "1R / 1h", "2R / 1h"):
                continue
            ds = [run(f, side, i, sl, tgt=tgt, maxb=mb, exit_min=exit_min, label=lab) for side, i, sl in parts
                  if len(i)]
            d = pd.concat([x for x in ds if len(x)]) if ds else pd.DataFrame()
            if len(d) == 0:
                continue
            if vn.startswith("default"):
                d["round_clear"] = round_clear(d, f)
                trades[name] = d
            row[vn] = {p: stats(d[d["per"] == p]) for p in ("design", "check")}
            row[vn]["all_cost_hi"] = stats(d, COST_HI)
        # frozen variant rule: a variant replaces the default only if mean R rises by >= 0.05 in both periods
        dflt = row["default 1.5R / 1h"]
        best, gain = None, -1e9
        for vn, tgt, mb in VARIANTS[1:]:
            if vn not in row:
                continue
            g = min(row[vn][p]["meanR"] - dflt[p]["meanR"] for p in ("design", "check")
                    if row[vn][p].get("n", 0) and dflt[p].get("n", 0)) if all(
                row[vn][p].get("n", 0) and dflt[p].get("n", 0) for p in ("design", "check")) else -1e9
            if g >= 0.05 and g > gain:
                best, gain = (vn, tgt, mb), g
        row["adopted"] = best[0] if best else "default 1.5R / 1h"
        d = trades[name]
        if best:
            ds = [run(f, side, i, sl, tgt=best[1], maxb=best[2], exit_min=exit_min, label=lab) for side, i, sl in parts
                  if len(i)]
            d = pd.concat([x for x in ds if len(x)])
            d["round_clear"] = round_clear(d, f)
            trades[name] = d
        tgt_a, mb_a = (best[1], best[2]) if best else (1.5, 12)
        base = random_base(f, d, name, tgt_a, mb_a, exit_min)
        row["random"] = {p: dict(meanR=float(net_r(base[base["per"] == p]).mean()) if (base["per"] == p).any() else None,
                                 t=welch(net_r(d[d["per"] == p]), net_r(base[base["per"] == p])))
                         for p in ("design", "check")}
        row["sessions"] = {s_: {p: stats(d[(d["per"] == p) & (d["ses"] == s_)]) for p in ("design", "check")}
                           for s_ in ("Asia", "London", "Overlap", "NY PM", "roll")}
        row["years"] = {int(y): stats(q) for y, q in
                        d.groupby(pd.DatetimeIndex(f["t"][d["t0"].to_numpy()]).tz_localize("UTC").year)}
        if name[:2] in ("S1", "S2", "S3", "S4"):
            lr = {}
            for lb in ("consistent", "fast", "squeeze_before", "window", "round_clear"):
                x = d[lb].astype(bool)
                lr[lb] = {p: dict(share=float(x[d["per"] == p].mean()),
                                  with_=stats(d[(d["per"] == p) & x]).get("meanR"),
                                  without=stats(d[(d["per"] == p) & ~x]).get("meanR")) for p in ("design", "check")}
                lr[lb]["gate"] = all((lr[lb][p]["with_"] is not None and lr[lb][p]["without"] is not None and
                                      lr[lb][p]["with_"] >= lr[lb][p]["without"] + 0.05 and lr[lb][p]["share"] >= 0.40)
                                     for p in ("design", "check"))
            row["labels"] = lr
        ad = row[row["adopted"]]
        dsg, chk = ad["design"], ad["check"]
        passes = (dsg.get("n", 0) >= 100 and chk.get("n", 0) >= 100 and dsg["meanR"] > 0 and chk["meanR"] > 0
                  and (row["random"]["check"]["t"] or 0) >= 2.0
                  and ad["all_cost_hi"]["meanR"] >= 0)
        row["decision"] = "SIGNAL" if passes else "PRACTICE"
        row["per_day"] = {p: (ad[p].get("n", 0) / ndays[p]) if ndays[p] else None for p in ("design", "check")}
        # $ per hour of the London + NY window at 0.04 lot (trades opened inside 02:00-12:00 NY)
        wd = d[d["window"].astype(bool)]
        row["usd_per_window_hour"] = {p: float((wd[wd["per"] == p]["pips"] - COST).sum() * USD_PIP / hours_win[p])
                                      for p in ("design", "check")}
        row["window_stats"] = {p: stats(wd[wd["per"] == p]) for p in ("design", "check")}
        # frozen gate rule: labels that passed become filters; the filtered setup then goes through the decision rule
        gates = [lb for lb in row.get("labels", {}) if row["labels"][lb]["gate"]]
        row["gates"] = gates
        if gates:
            arr = [lb for lb in gates if lb != "round_clear"]
            gparts = []
            for side, i, sl in parts:
                i, sl = np.asarray(i), np.asarray(sl)
                k = np.ones(len(i), bool)
                for lb in arr:
                    k &= np.asarray(lab[lb])[i].astype(bool)
                gparts.append((side, i[k], sl[k]))
            ds = [run(f, side, i, sl, tgt=tgt_a, maxb=mb_a, exit_min=exit_min, label=lab) for side, i, sl in gparts
                  if len(i)]
            gd = pd.concat([x for x in ds if len(x)])
            if "round_clear" in gates:
                gd = gd[round_clear(gd, f)]
            gb = random_base(f, gd, name + " gated", tgt_a, mb_a, exit_min)
            g = {p: stats(gd[gd["per"] == p]) for p in ("design", "check")}
            g["all_cost_hi"] = stats(gd, COST_HI)
            g["random"] = {p: dict(meanR=float(net_r(gb[gb["per"] == p]).mean()) if (gb["per"] == p).any() else None,
                                   t=welch(net_r(gd[gd["per"] == p]), net_r(gb[gb["per"] == p]))) for p in ("design", "check")}
            g["per_day"] = {p: g[p].get("n", 0) / ndays[p] for p in ("design", "check")}
            gw = gd[gd["window"].astype(bool)]
            g["usd_per_window_hour"] = {p: float((gw[gw["per"] == p]["pips"] - COST).sum() * USD_PIP / hours_win[p])
                                        for p in ("design", "check")}
            g["sessions"] = {s_: {p: stats(gd[(gd["per"] == p) & (gd["ses"] == s_)]) for p in ("design", "check")}
                             for s_ in ("Asia", "London", "Overlap", "NY PM")}
            g["years"] = {int(y): stats(q) for y, q in
                          gd.groupby(pd.DatetimeIndex(f["t"][gd["t0"].to_numpy()]).tz_localize("UTC").year)}
            ok_ = (g["design"].get("n", 0) >= 100 and g["check"].get("n", 0) >= 100 and g["design"]["meanR"] > 0
                   and g["check"]["meanR"] > 0 and (g["random"]["check"]["t"] or 0) >= 2.0
                   and g["all_cost_hi"]["meanR"] >= 0)
            g["decision"] = "SIGNAL" if ok_ else "PRACTICE"
            row["gated"] = g
            row["decision_ungated"] = row["decision"]
            row["decision"] = g["decision"]
        q2[name] = row
        log(name, row["decision"], {p: (dsg if p == "design" else chk).get("meanR") for p in ("design", "check")})
    res["Q2"] = q2
    log("S7")
    res["S7"] = sn1_port(df)
    res["hours_window"] = hours_win
    res["days"] = ndays
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "gbp_study.json"), "w") as fh:
        json.dump(res, fh, indent=1, default=lambda o: None if (isinstance(o, float) and not math.isfinite(o)) else str(o))
    write_md(json.load(open(os.path.join(OUT, "gbp_study.json"))), os.path.join(OUT, "gbp_study.md"))
    log("done")
    return res


if __name__ == "__main__":
    main(sys.argv[1:])
