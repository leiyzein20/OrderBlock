"""Addendum S (research/prereg_v4.md): GBPUSD setups T1-T5 on 1-minute, 15-minute, 30-minute, 1-hour, 4-hour and daily
candles, with overnight swap costs, per-timeframe discovery periods and one run on each timeframe's untouched holdout.
Rules frozen in the addendum; nothing here is tuned after a result.

Usage: PYTHONPATH=<repo> python3 -m v4.research.run_gbp3             (writes reports/gbp_timeframes.md and .json)
       PYTHONPATH=<repo> python3 -m v4.research.run_gbp3 --validate  (engine checks only; prints no results)
       PYTHONPATH=<repo> python3 -m v4.research.run_gbp3 --md-only
Data:  data/gbpusd_oanda_m1_utc.csv (1 m), data/gbpusd_m5_utc.csv (Twelve Data 5 m), data/gbpusd_oanda_m5_utc.csv

Engine details fixed before any result was computed (the addendum leaves them open):
* Candle time = nominal open; a higher-timeframe candle counts as closed once the base candle that ends at or after its
  nominal end has closed (all pairs nest: 1m in 15m, 15m in 1h, 30m and 1h in the 4h forex blocks, 4h in the forex day,
  the day in the week that runs Sunday 17:00 to Friday 17:00 New York).
* Stops fill at the stop, or at the candle's open when the open is already beyond it (gaps, e.g. after a weekend);
  targets fill at the target (no gap bonus). Same candle: stop first.
* T3 uses the most recent break within the last 3 candles; the first close back inside is the event (if that candle
  may not be traded, there is no trade). T4's target is the middle band at entry, fixed.
* T5's random baseline draws from candles in T5's own regime (EMA50 above EMA200 for longs), because its exit rule is
  "EMA50 back below EMA200"; T1 / T2 draw from the higher-timeframe trend state as frozen; T3 / T4 from all candles.
* Swap: rollovers at 17:00 New York, Monday to Friday, Wednesday's counted three times. A trade pays the rollovers
  after its entry (entry = close of the signal candle) up to and including the open of its exit candle.
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from numba import njit

from v4.research.run_gbp import NY, PIP, SEED, ema, log, one_at_a_time, rma, welch

HERE = os.path.dirname(os.path.abspath(__file__))
TW5 = os.path.join(HERE, "data", "gbpusd_m5_utc.csv")
OA5 = os.path.join(HERE, "data", "gbpusd_oanda_m5_utc.csv")
OA1 = os.path.join(HERE, "data", "gbpusd_oanda_m1_utc.csv")
OUT = os.path.join(HERE, "reports")
COST, COST_HI = 0.9, 1.5
SWAP, SWAP_HI = 0.5, 1.0
BAL = 60.0
SPLICE = pd.Timestamp("2020-03-18 15:05", tz="UTC")
END = "2026-12-09"
TFS = ["1m", "15m", "30m", "1h", "4h", "1D"]
HTF = {"1m": "15m", "15m": "1h", "30m": "4h", "1h": "4h", "4h": "1D", "1D": "1W"}
CLOCK = {"1m": "1min", "15m": "15min", "30m": "30min", "1h": "1h"}
NMIN = {"1m": 100, "15m": 100, "30m": 100, "1h": 100, "4h": 50, "1D": 25}
INTRA = {"1m", "15m", "30m", "1h"}
P_1M = dict(design=("2010-01-01", "2015-01-01"), check=("2015-01-01", "2018-01-01"), holdout=("2018-01-01", "2020-03-19"))
P_TW = dict(design=("2020-04-01", "2023-07-01"), check=("2023-07-01", END))
P_OA = dict(holdout=("2010-01-01", "2020-03-19"))
P_LONG = dict(design=("2006-01-01", "2013-01-01"), check=("2013-01-01", "2020-03-19"), holdout=("2020-04-01", END))
DISC = ("design", "check")
INF = float("inf")
# (family, variant, target R, max candles, exit signal, random-baseline condition)
VARS = [("T1", "1.5R", 1.5, 12, "", "trend"), ("T1", "2R", 2.0, 12, "", "trend"),
        ("T2", "trailing 10-candle low", INF, 200, "trail", "trend"), ("T2", "3R / 50 candles", 3.0, 50, "", "trend"),
        ("T3", "1.5R", 1.5, 12, "", ""), ("T3", "2R", 2.0, 12, "", ""),
        ("T4", "middle band", None, 12, "", ""),
        ("T5", "until the cross back", INF, 500, "cross", "regime")]
FAMNAME = {"T1": "PULLBACK", "T2": "DONCHIAN BREAKOUT", "T3": "FAKEOUT FADE", "T4": "BAND FADE", "T5": "EMA50/200 CROSS"}
BASE_DAY = np.datetime64("2000-01-03")


# ── data ───────────────────────────────────────────────────────────────────────────────────────────────────────
_CACHE = {}


def load(path, start=None, end=None):
    key = (path, start, end)
    if key in _CACHE:
        return _CACHE[key]
    df = pd.read_csv(path, usecols=["time_utc", "open", "high", "low", "close"])
    df.index = pd.to_datetime(df.pop("time_utc"), format="%Y-%m-%dT%H:%M:%SZ", utc=True)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    ny = df.index.tz_convert(NY)
    dow, hr = ny.dayofweek, ny.hour
    df = df[~((dow == 5) | ((dow == 4) & (hr >= 17)) | ((dow == 6) & (hr < 17)))]
    if start is not None:
        df = df[df.index >= pd.Timestamp(start, tz="UTC")]
    if end is not None:
        df = df[df.index < pd.Timestamp(end, tz="UTC")]
    _CACHE[key] = df
    return df


def spliced():
    if "spliced" not in _CACHE:
        a = load(OA5)
        b = load(TW5)
        _CACHE["spliced"] = pd.concat([a[a.index < SPLICE], b[b.index >= SPLICE]])
    return _CACHE["spliced"]


def sources(tf):
    """[(name, 1m/5m candles, periods)] for a timeframe."""
    if tf == "1m":
        return [("Oanda 1-minute", load(OA1), P_1M)]
    if tf in ("15m", "30m", "1h"):
        return [("Twelve Data", load(TW5), P_TW), ("Oanda", load(OA5, "2009-01-01"), P_OA)]
    return [("Oanda + Twelve Data", spliced(), P_LONG)]


def candles(df, tf):
    """Candles of tf from finer candles: dict(t, te (nominal open / close, ns UTC), o, h, l, c). Clock candles up to 1 h;
    4-hour blocks, days and weeks of the forex day (from 17:00 New York)."""
    idx = df.index
    if tf in CLOCK:
        key = idx.floor(CLOCK[tf]).as_unit("ns").asi8
    else:
        wall = idx.tz_convert(NY).tz_localize(None)
        sh = wall + pd.Timedelta(hours=7)
        if tf == "4h":
            k = sh.floor("4h")
        elif tf == "1D":
            k = sh.floor("1D")
        else:
            d = sh.floor("1D")
            k = d - pd.to_timedelta(d.dayofweek, unit="D")
        key = k.as_unit("ns").asi8
    assert np.all(np.diff(key) >= 0), "candle keys not monotonic"
    br = np.r_[0, np.nonzero(key[1:] != key[:-1])[0] + 1]
    last = np.r_[br[1:] - 1, len(key) - 1]
    O, Hh, Ll, C = (df[x].to_numpy(float) for x in ("open", "high", "low", "close"))
    out = dict(o=O[br], h=np.maximum.reduceat(Hh, br), l=np.minimum.reduceat(Ll, br), c=C[last])
    kb = key[br]
    if tf in CLOCK:
        out["t"] = kb
        out["te"] = kb + pd.Timedelta(CLOCK[tf]).value
    else:
        kw = pd.DatetimeIndex(kb)
        sw = kw - pd.Timedelta(hours=7)
        ew = sw + pd.Timedelta(hours=4) if tf == "4h" else (kw + pd.Timedelta(hours=17) if tf == "1D"
                                                             else kw + pd.Timedelta(days=4, hours=17))
        out["t"] = sw.tz_localize(NY, ambiguous="raise", nonexistent="raise").tz_convert("UTC").as_unit("ns").asi8
        out["te"] = pd.DatetimeIndex(ew).tz_localize(NY, ambiguous="raise", nonexistent="raise").tz_convert(
            "UTC").as_unit("ns").asi8
    return out


def nights_index(ts_ns):
    """Cumulative rollover weight up to the forex day of each time (Mon-Fri 17:00 New York, Wednesday x3)."""
    wall = pd.DatetimeIndex(ts_ns).tz_localize("UTC").tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
    d = wall.floor("1D").to_numpy().astype("datetime64[D]")
    return (np.busday_count(BASE_DAY, d) + 2 * np.busday_count(BASE_DAY, d, weekmask="0010000")).astype(np.int64)


def rmax_prev(x, n):
    return pd.Series(x).shift(1).rolling(n).max().to_numpy()


def rmin_prev(x, n):
    return pd.Series(x).shift(1).rolling(n).min().to_numpy()


def rmin(x, n):
    return pd.Series(x).rolling(n).min().to_numpy()


def frame(df, tf, periods):
    K = candles(df, tf)
    H = candles(df, HTF[tf])
    o, h, l, c = K["o"], K["h"], K["l"], K["c"]
    n = len(c)
    f = dict(tf=tf, n=n, t=K["t"], te=K["te"], o=o, h=h, l=l, c=c)
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]
    f["atr"] = rma(tr, 14)
    f["e21"], f["e50"], f["e200"] = ema(c, 21), ema(c, 50), ema(c, 200)
    s = pd.Series(c)
    mid, sd = s.rolling(20).mean().to_numpy(), s.rolling(20).std(ddof=0).to_numpy()
    f["bmid"], f["bup"], f["blo"] = mid, mid + 2 * sd, mid - 2 * sd
    # higher-timeframe trend from closed candles
    hc = H["c"]
    e20, e50 = ema(hc, 20), ema(hc, 50)
    hup, hdn = (hc > e50) & (e20 > e50), (hc < e50) & (e20 < e50)
    j = np.searchsorted(H["te"], K["te"], side="right") - 1
    okj = j >= 0
    jj = np.maximum(j, 0)
    f["up"], f["dn"] = np.where(okj, hup[jj], False), np.where(okj, hdn[jj], False)
    f["hj"] = j
    f["H"] = H
    # clocks, gaps, permitted entry candles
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
    f["year"] = tt.year.to_numpy()
    f["W_open"] = nights_index(K["t"])
    f["W_end"] = nights_index(K["te"])
    return f


def view(f, side):
    """Long-side view; shorts are mirrored (prices negated, highs and lows swapped)."""
    if side == 1:
        v = dict(o=f["o"], h=f["h"], l=f["l"], c=f["c"], e21=f["e21"], e50=f["e50"], e200=f["e200"], tr=f["up"],
                 bmid=f["bmid"], blo=f["blo"])
    else:
        v = dict(o=-f["o"], h=-f["l"], l=-f["h"], c=-f["c"], e21=-f["e21"], e50=-f["e50"], e200=-f["e200"],
                 tr=f["dn"], bmid=-f["bmid"], blo=-f["bup"])
    v["xs_trail"] = v["c"] < rmin_prev(v["l"], 10)
    v["xs_cross"] = v["e50"] < v["e200"]
    v["xs_none"] = np.zeros(f["n"], bool)
    v["regime"] = v["e50"] > v["e200"]
    return v


# ── simulation ────────────────────────────────────────────────────────────────────────────────────────────────
@njit(cache=True)
def sim_x(t0s, Es, SLs, TPs, maxb, o, h, l, c, endb, xsig):
    """Reason 0 stop, 1 target, 2 time, 3 gap / end of data, 4 exit signal."""
    n = len(c)
    k = len(t0s)
    px = np.empty(k)
    xb = np.empty(k, np.int64)
    why = np.empty(k, np.int64)
    for q in range(k):
        t0, E, SL, TP = t0s[q], Es[q], SLs[q], TPs[q]
        if endb[t0]:
            px[q], xb[q], why[q] = c[t0], t0, 3
            continue
        px[q], xb[q], why[q] = c[n - 1], n - 1, 3
        t = t0 + 1
        while t < n:
            if l[t] <= SL:
                px[q], xb[q], why[q] = min(o[t], SL), t, 0
                break
            if h[t] >= TP:
                px[q], xb[q], why[q] = TP, t, 1
                break
            if xsig[t]:
                px[q], xb[q], why[q] = c[t], t, 4
                break
            if t - t0 >= maxb:
                px[q], xb[q], why[q] = c[t], t, 2
                break
            if endb[t]:
                px[q], xb[q], why[q] = c[t], t, 3
                break
            t += 1
    return px, xb, why


@njit(cache=True)
def t3_scan(c, l, ll20, atr, ok):
    n = len(c)
    ts = np.empty(n, np.int64)
    sl = np.empty(n)
    k = 0
    active = False
    L = 0.0
    b = -1
    for t in range(n):
        if active:
            if t - b > 3:
                active = False
            elif c[t] > L:
                if ok[t]:
                    lo = l[b]
                    for j in range(b + 1, t + 1):
                        lo = min(lo, l[j])
                    ts[k] = t
                    sl[k] = lo - 0.1 * atr[t]
                    k += 1
                active = False
        if not np.isnan(ll20[t]) and c[t] < ll20[t]:
            active = True
            L = ll20[t]
            b = t
    return ts[:k], sl[:k]


def entries(f, v, fam):
    """Signal candles (t0) and stops in the side's view; TP None = target in R; returns (t0, SL, TP or None)."""
    ok, atr = f["ok"], f["atr"]
    h, l, c = v["h"], v["l"], v["c"]
    if fam == "T1":
        touch = rmin(l - v["e21"], 3) <= 0
        ph = np.r_[np.nan, h[:-1]]
        s = ok & v["tr"] & (v["e21"] > v["e50"]) & touch & (c > ph) & (c > v["e21"])
        i = np.nonzero(s)[0]
        return i, rmin(l, 4)[i] - 0.1 * atr[i], None
    if fam == "T2":
        s = ok & v["tr"] & (c > rmax_prev(h, 20))
        i = np.nonzero(s)[0]
        return i, c[i] - 2 * atr[i], None
    if fam == "T3":
        i, sl = t3_scan(c, l, rmin_prev(l, 20), atr, ok)
        return i, sl, None
    if fam == "T4":
        pc, plo = np.r_[np.nan, c[:-1]], np.r_[np.nan, v["blo"][:-1]]
        s = ok & (pc < plo) & (c > v["blo"])
        i = np.nonzero(s)[0]
        return i, rmin(l, 3)[i] - 0.1 * atr[i], v["bmid"][i]
    if fam == "T5":
        p50, p200 = np.r_[np.nan, v["e50"][:-1]], np.r_[np.nan, v["e200"][:-1]]
        s = ok & (p50 <= p200) & (v["e50"] > v["e200"])
        i = np.nonzero(s)[0]
        return i, c[i] - 3 * atr[i], None
    raise ValueError(fam)


def trades(f, var, keep=DISC):
    fam, name, tgt, maxb, xs, _ = var
    out = []
    for side in (1, -1):
        v = view(f, side)
        t0, SL, TPfix = entries(f, v, fam)
        if len(t0) == 0:
            continue
        E = v["c"][t0]
        SL = np.minimum(SL, E - 3 * PIP)
        R = E - SL
        if TPfix is not None:
            TP = TPfix
            good = (TP - E) >= 0.5 * R
            t0, E, SL, R, TP = t0[good], E[good], SL[good], R[good], TP[good]
        else:
            TP = E + tgt * R
        px, xb, why = sim_x(t0, E, SL, TP, maxb, v["o"], v["h"], v["l"], v["c"], f["endb"], v["xs_" + (xs or "none")])
        d = pd.DataFrame(dict(t0=t0, side=side, E=E, SL=SL, TP=TP, R=R, px=px, xb=xb, why=why))
        d = d[one_at_a_time(d["t0"].to_numpy(), d["xb"].to_numpy())]
        out.append(d)
    if not out:
        return pd.DataFrame(columns=["t0", "per"])
    d = pd.concat(out, ignore_index=True)
    return annotate(f, d, keep)


def annotate(f, d, keep):
    d["rp"] = d["R"] / PIP
    d["pips"] = (d["px"] - d["E"]) / PIP
    d["tgtR"] = (d["TP"] - d["E"]) / d["R"]
    d["nights"] = np.maximum(f["W_open"][d["xb"]] - f["W_end"][d["t0"]], 0)
    d["bars"] = d["xb"] - d["t0"]
    d["per"] = f["per"][d["t0"]]
    d["ses"] = f["ses"][d["t0"]]
    d["year"] = f["year"][d["t0"]]
    d["stop_atr"] = d["R"] / f["atr"][d["t0"]]
    return d[d["per"].isin(keep)].sort_values("t0").reset_index(drop=True)


def random_base(f, d, var, n_per=20):
    fam, name, tgt, maxb, xs, cond = var
    rng = np.random.default_rng(SEED + sum(map(ord, f["tf"] + fam + name)))
    outs = []
    for side in (1, -1):
        q = d[d["side"] == side]
        if len(q) == 0:
            continue
        v = view(f, side)
        base = f["ok"].copy()
        if cond == "trend":
            base &= v["tr"]
        elif cond == "regime":
            base &= v["regime"]
        for (p, s_), qq in q.groupby(["per", "ses"]):
            pool = np.nonzero(base & (f["per"] == p) & (f["ses"] == s_))[0]
            if len(pool) == 0:
                continue
            k = len(qq) * n_per
            t0 = np.sort(rng.choice(pool, size=k, replace=True))
            pick = rng.integers(0, len(qq), size=k)
            E = v["c"][t0]
            SL = np.minimum(E - qq["stop_atr"].to_numpy()[pick] * f["atr"][t0], E - 3 * PIP)
            R = E - SL
            TP = E + qq["tgtR"].to_numpy()[pick] * R
            px, xb, why = sim_x(t0, E, SL, TP, maxb, v["o"], v["h"], v["l"], v["c"], f["endb"],
                                v["xs_" + (xs or "none")])
            outs.append(pd.DataFrame(dict(per=p, pips=(px - E) / PIP, rp=R / PIP,
                                          nights=np.maximum(f["W_open"][xb] - f["W_end"][t0], 0))))
    return pd.concat(outs) if outs else pd.DataFrame(columns=["per", "pips", "rp", "nights"])


# ── statistics ────────────────────────────────────────────────────────────────────────────────────────────────
def netr(d, cost=COST, swap=SWAP):
    return ((d["pips"] - cost - swap * d["nights"]) / d["rp"]).to_numpy(float)


def stats(d, cost=COST, swap=SWAP):
    if len(d) == 0:
        return dict(n=0)
    r = netr(d, cost, swap)
    n = len(r)
    m = float(r.mean())
    se = float(r.std(ddof=1) / math.sqrt(n)) if n > 1 else float("nan")
    eq = np.cumsum(r)
    dd = float(np.max(np.maximum.accumulate(np.r_[0, eq])[1:] - eq))
    netp = (d["pips"] - cost - swap * d["nights"]).to_numpy(float)
    eqp = np.cumsum(netp)
    ddp = float(np.max(np.maximum.accumulate(np.r_[0, eqp])[1:] - eqp))
    gw, gl = r[r > 0].sum(), -r[r < 0].sum()
    lose = r < 0
    run = best = 0
    for x in lose:
        run = run + 1 if x else 0
        best = max(best, run)
    return dict(n=n, meanR=m, t0=m / se if se and se > 0 else float("nan"), win=float((r > 0).mean()),
                pf=float(gw / gl) if gl > 0 else None, ddR=dd, dd_pips=ddp, net_pips=float(netp.mean()),
                med_stop=float(d["rp"].median()), bars=float(d["bars"].mean()) if "bars" in d else None,
                nights=float(d["nights"].mean()), swapR=float((swap * d["nights"] / d["rp"]).mean()),
                lose_run=int(best), grossR=float((d["pips"] / d["rp"]).mean()),
                costR=float(((cost + swap * d["nights"]) / d["rp"]).mean()))


def months(periods, p):
    a, b = periods[p]
    return (pd.Timestamp(b) - pd.Timestamp(a)).days / 30.44


def discovery(f, var, periods):
    d = trades(f, var, DISC)
    row = dict(family=var[0], variant=var[1])
    for p in DISC:
        row[p] = stats(d[d["per"] == p])
    row["stress"] = stats(d, COST_HI, SWAP_HI)
    b = random_base(f, d, var)
    row["random"] = {}
    for p in DISC:
        dp, bp = d[d["per"] == p], b[b["per"] == p]
        row["random"][p] = dict(meanR=float(netr(bp).mean()) if len(bp) else None,
                                t=welch(netr(dp), netr(bp)) if len(dp) > 1 and len(bp) > 1 else None)
    nmin = NMIN[f["tf"]]
    row["minR"] = min((row[p]["meanR"] if row[p]["n"] else -9.0) for p in DISC)
    tchk = row["random"]["check"]["t"]
    row["pass"] = bool(all(row[p]["n"] >= nmin and row[p]["meanR"] > 0 for p in DISC) and tchk is not None
                       and tchk >= 2.0 and row["stress"].get("meanR", -9) >= 0)
    row["per_month"] = {p: row[p]["n"] / months(periods, p) for p in DISC}
    return row


def holdout(f, var, periods):
    d = trades(f, var, ("holdout",))
    row = dict(all=stats(d), stress=stats(d, COST_HI, SWAP_HI))
    yrs = {int(y): stats(g) for y, g in d.groupby("year")}
    row["years"] = yrs
    row["years_n"] = len(yrs)
    row["years_pos"] = int(sum(1 for y in yrs.values() if y["meanR"] > 0))
    a = row["all"]
    row["pass"] = bool(a["n"] > 1 and a["meanR"] > 0 and (a["t0"] or 0) >= 2.6 and row["stress"]["meanR"] >= 0
                       and row["years_pos"] >= 0.6 * row["years_n"])
    mo = months(periods, "holdout")
    row["per_month"] = a["n"] / mo if a["n"] else 0.0
    if a["n"]:
        row["usd_month_001"] = a["n"] * a["net_pips"] * 0.1 / mo
        row["risk_001"] = a["med_stop"] * 0.1
        row["risk_pct"] = 100 * row["risk_001"] / BAL
        row["lot_1pct"] = 0.01 * BAL / (a["med_stop"] * 10.0)
        row["dd_usd_001"] = a["dd_pips"] * 0.1
    return row


# ── engine checks (mechanics only, no outcome statistics) ──────────────────────────────────────────────────────
def brute_exit(f, side, t0, E, SL, TP, maxb, xs):
    """Plain loop on the raw (not mirrored) prices."""
    o, h, l, c, n = f["o"], f["h"], f["l"], f["c"], f["n"]
    if f["endb"][t0]:
        return c[t0], t0
    for t in range(t0 + 1, n):
        if side == 1:
            if l[t] <= SL:
                return min(o[t], SL), t
            if h[t] >= TP:
                return TP, t
        else:
            if h[t] >= SL:
                return max(o[t], SL), t
            if l[t] <= TP:
                return TP, t
        if xs == "trail":
            lo, hi = l[max(0, t - 10):t], h[max(0, t - 10):t]
            if t >= 10 and ((side == 1 and c[t] < lo.min()) or (side == -1 and c[t] > hi.max())):
                return c[t], t
        if xs == "cross" and ((side == 1 and f["e50"][t] < f["e200"][t]) or (side == -1 and f["e50"][t] > f["e200"][t])):
            return c[t], t
        if t - t0 >= maxb or f["endb"][t]:
            return c[t], t
    return c[n - 1], n - 1


def brute_entries_t1_t3(f, side, lo_i, hi_i):
    """Independent loops for T1 and T3 signal candles in [lo_i, hi_i) on raw prices."""
    o, h, l, c, atr, ok = f["o"], f["h"], f["l"], f["c"], f["atr"], f["ok"]
    e21, e50 = f["e21"], f["e50"]
    tr = f["up"] if side == 1 else f["dn"]
    t1, t3 = [], []
    for t in range(max(lo_i, 25), hi_i):
        if side == 1:
            touch = any(l[t - k] <= e21[t - k] for k in range(3))
            cond = tr[t] and e21[t] > e50[t] and touch and c[t] > h[t - 1] and c[t] > e21[t]
        else:
            touch = any(h[t - k] >= e21[t - k] for k in range(3))
            cond = tr[t] and e21[t] < e50[t] and touch and c[t] < l[t - 1] and c[t] < e21[t]
        if cond and ok[t]:
            t1.append(t)
    # T3: most recent break within 3 candles, first close back inside
    for t in range(max(lo_i, 25), hi_i):
        if not ok[t]:
            continue
        for b in range(t - 1, t - 4, -1):
            lvl = (l[b - 20:b].min() if side == 1 else h[b - 20:b].max())
            brk = c[b] < lvl if side == 1 else c[b] > lvl
            if not brk:
                continue
            later = any((c[x] < (l[x - 20:x].min()) if side == 1 else c[x] > h[x - 20:x].max()) for x in range(b + 1, t))
            back_before = any((c[x] > lvl if side == 1 else c[x] < lvl) for x in range(b + 1, t))
            back_now = c[t] > lvl if side == 1 else c[t] < lvl
            if not later and not back_before and back_now:
                t3.append(t)
            break
    return np.array(t1, np.int64), np.array(t3, np.int64)


def validate(seed=7):
    rng = np.random.default_rng(seed)
    res = {}
    for tf in TFS:
        name, df, periods = sources(tf)[0]
        if tf == "1m":
            df = df[(df.index >= "2015-06-01") & (df.index < "2016-01-01")]
        f = frame(df, tf, {"check": (str(df.index[0].date()), END)})
        r = dict(sim_checked=0, sim_mismatch=0, htf_bad=0, nights_mismatch=0, t1_diff=0, t3_diff=0)
        for var in VARS:
            if var[0] == "T5" and tf in ("1m", "15m", "30m"):
                continue
            d = trades(f, var, ("check",))
            if len(d) == 0:
                continue
            for i in rng.choice(len(d), size=min(40, len(d)), replace=False):
                q = d.iloc[i]
                s = int(q.side)
                px, xb = brute_exit(f, s, int(q.t0), s * q.E, s * q.SL, s * q.TP, var[3], var[4])
                r["sim_checked"] += 1
                if abs(px - s * q.px) > 1e-9 or xb != q.xb:
                    r["sim_mismatch"] += 1
                # rollovers: Mon-Fri 17:00 New York instants after the entry and at or before the exit candle's open
                a = pd.Timestamp(int(f["te"][int(q.t0)]), tz="UTC").tz_convert(NY)
                b = pd.Timestamp(int(f["t"][int(q.xb)]), tz="UTC").tz_convert(NY)
                cnt = 0
                for day in pd.date_range(a.tz_localize(None).date(), b.tz_localize(None).date(), freq="D"):
                    inst = (day + pd.Timedelta(hours=17)).tz_localize(NY)
                    if a < inst <= b and inst.dayofweek < 5:
                        cnt += 3 if inst.dayofweek == 2 else 1
                if int(q.xb) > int(q.t0) and cnt != int(q.nights):
                    r["nights_mismatch"] += 1
        # higher-timeframe candle used is closed, and the next one is not
        H = f["H"]
        for i in rng.choice(np.arange(300, f["n"]), size=300, replace=False):
            j = f["hj"][i]
            if j < 0 or H["te"][j] > f["te"][i] or (j + 1 < len(H["te"]) and H["te"][j + 1] <= f["te"][i]):
                r["htf_bad"] += 1
        # entry rules recomputed independently on a slice
        lo_i, hi_i = 300, min(f["n"], 300 + (6000 if tf in INTRA else 3000))
        for s in (1, -1):
            v = view(f, s)
            a1, _, _ = entries(f, v, "T1")
            a3, _, _ = entries(f, v, "T3")
            b1, b3 = brute_entries_t1_t3(f, s, lo_i, hi_i)
            a1 = a1[(a1 >= max(lo_i, 25)) & (a1 < hi_i)]
            a3 = a3[(a3 >= max(lo_i, 25)) & (a3 < hi_i)]
            r["t1_diff"] += len(set(a1) ^ set(b1))
            r["t3_diff"] += len(set(a3) ^ set(b3))
            r.setdefault("t1_n", 0)
            r.setdefault("t3_n", 0)
            r["t1_n"] += len(b1)
            r["t3_n"] += len(b3)
        res[tf] = r
        log(tf, r)
    return res


# ── main ──────────────────────────────────────────────────────────────────────────────────────────────────────
def data_note():
    rows = {}
    for tf in TFS:
        for name, df, periods in sources(tf):
            K = candles(df, tf)
            rows.setdefault(tf, []).append(dict(source=name, candles=len(K["c"]),
                                                first=str(pd.Timestamp(K["t"][0], tz="UTC")),
                                                last=str(pd.Timestamp(K["t"][-1], tz="UTC")),
                                                periods={k: list(v) for k, v in periods.items()}))
    return rows


def main(argv):
    if "--validate" in argv:
        validate()
        return
    if "--md-only" in argv:
        res = json.load(open(os.path.join(OUT, "gbp_timeframes.json")))
        write_md(res, os.path.join(OUT, "gbp_timeframes.md"))
        return
    res = dict(validation=validate(), data=data_note(), tf={})
    for tf in TFS:
        srcs = sources(tf)
        dname, ddf, dper = srcs[0]
        fd = frame(ddf, tf, dper)
        rows = []
        for var in VARS:
            if var[0] == "T5" and tf not in ("1h", "4h", "1D"):
                continue
            rows.append(discovery(fd, var, dper))
            log(tf, var[0], var[1], "design n", rows[-1]["design"]["n"], "check n", rows[-1]["check"]["n"])
        chosen = {}
        for row in rows:
            fam = row["family"]
            if fam not in chosen or row["minR"] > chosen[fam]["minR"]:
                chosen[fam] = row
        # holdout: once, chosen variant per family
        if len(srcs) > 1:
            hname, hdf, hper = srcs[1]
            fh = frame(hdf, tf, hper)
        else:
            hname, hper, fh = dname, dper, fd
        hold = {}
        for fam, row in chosen.items():
            var = next(v for v in VARS if v[0] == fam and v[1] == row["variant"])
            hold[fam] = holdout(fh, var, hper)
            hold[fam]["variant"] = row["variant"]
            hold[fam]["signal"] = bool(row["pass"] and hold[fam]["pass"])
            log(tf, fam, "holdout done")
        res["tf"][tf] = dict(discovery_source=dname, holdout_source=hname, rows=rows,
                             chosen={k: v["variant"] for k, v in chosen.items()}, holdout=hold)
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "gbp_timeframes.json"), "w") as fh_:
        json.dump(res, fh_, indent=1, default=lambda x: x.item() if hasattr(x, "item") else str(x))
    res = json.load(open(os.path.join(OUT, "gbp_timeframes.json")))
    write_md(res, os.path.join(OUT, "gbp_timeframes.md"))
    log("done")


def _r(x, nd=3, sign=True):
    if x is None or (isinstance(x, float) and not math.isfinite(x)):
        return "–"
    return f"{x:+.{nd}f}" if sign else f"{x:.{nd}f}"


def _cell(st):
    return f"{st['n']} · {_r(st['meanR'])}" if st.get("n") else "0"


def reading(res):
    """Plain-English reading, numbers pulled from the results."""
    T = res["tf"]

    def hv(tf, fam, k="meanR"):
        return T[tf]["holdout"][fam]["all"].get(k)

    def row(tf, fam, var):
        return next(r for r in T[tf]["rows"] if r["family"] == fam and r["variant"] == var)

    one = [T["1m"]["holdout"][f]["all"] for f in T["1m"]["holdout"]]
    stops_1h_up = [T[tf]["holdout"][f]["risk_pct"] for tf in ("1h", "4h", "1D") for f in T[tf]["holdout"]
                   if T[tf]["holdout"][f]["all"].get("n")]
    r4 = row("4h", "T2", "trailing 10-candle low")
    L = ["## What this means in plain words", ""]
    L.append(f"* **1-minute scalping:** every setup lost about {min(-a['meanR'] for a in one):.2f}–"
             f"{max(-a['meanR'] for a in one):.2f} R a trade in 2018–2020. Before costs they were close to zero "
             f"({', '.join(_r(a['grossR'], 2) for a in one)} R); the 0.9-pip cost is about a quarter of a 3–4 pip stop, "
             "so costs alone sink it.")
    L.append(f"* **15-minute to 1-hour:** smaller losses, still not an edge. The best holdout result was the 1-hour "
             f"breakout with a 3R target ({_r(hv('1h', 'T2'))} R, t {_r(hv('1h', 'T2', 't0'), 1)}) — "
             "a result that size happens by luck often.")
    L.append(f"* **4-hour:** the breakout with a trailing exit looked good in discovery ({_r(r4['design']['meanR'])} R "
             f"and {_r(r4['check']['meanR'])} R) but it did not beat random entries clearly enough "
             f"(t {_r(r4['random']['check']['t'], 1)}, needs 2.0) and in 2020–2026 it lost "
             f"({_r(hv('4h', 'T2'))} R).")
    ds = [T["1D"]["holdout"][f]["all"]["med_stop"] for f in T["1D"]["holdout"] if T["1D"]["holdout"][f]["all"].get("n")]
    L.append(f"* **Daily:** too few trades to tell (about 1 a month or fewer), and the median stops are "
             f"{min(ds):.0f}–{max(ds):.0f} pips.")
    L.append(f"* **Money:** on 1-hour candles and above, one trade at the smallest lot (0.01) risks "
             f"{min(stops_1h_up):.1f}–{max(stops_1h_up):.1f} % of a $60 account. 1 % risk would need a lot smaller "
             "than 0.01, which the broker does not allow.")
    return "\n".join(L)


def write_md(res, path):
    L = []
    w = L.append
    sig = [(tf, fam, h) for tf, T in res["tf"].items() for fam, h in T["holdout"].items() if h["signal"]]
    dpass = [(tf, r) for tf, T in res["tf"].items() for r in T["rows"] if r["pass"]]
    hpass = [(tf, fam, h) for tf, T in res["tf"].items() for fam, h in T["holdout"].items() if h["pass"]]
    w("# GBPUSD on other timeframes — 1 m, 15 m, 30 m, 1 h, 4 h, daily (Addendum S)")
    w("")
    w("Rules frozen in `research/prereg_v4.md` → Addendum S and pushed before any result was computed. Five kinds of "
      "setup, written once in candles, run on every timeframe: **T1** pullback in the trend, **T2** 20-candle breakout "
      "(trend following), **T3** fakeout fade, **T4** Bollinger-band fade, **T5** EMA50/200 cross (1 h, 4 h, daily). "
      "Costs: 0.9 pip a trade plus 0.5 pip for every night held (Wednesday ×3); stress test 1.5 pip + 1.0 pip a night. "
      "R = the trade's risk (entry to stop); +0.10 R means a tenth of the risk won per trade on average, after costs.")
    w("")
    w("## Answer")
    w("")
    if sig:
        w("**Passed both the discovery test and the untouched holdout:** " + "; ".join(
            f"{tf} {fam} {FAMNAME[fam]} ({h['variant']})" for tf, fam, h in sig) + ".")
    else:
        w("**No setup on any timeframe passed both tests.** Nothing is added to the scripts as a signal.")
    w("")
    w(f"* Setups that passed discovery: {len(dpass)} of {sum(len(T['rows']) for T in res['tf'].values())} "
      + ("(" + "; ".join(f"{tf} {r['family']} {r['variant']}" for tf, r in dpass) + ")" if dpass else "") + ".")
    w(f"* Chosen setups that passed the holdout on their own: {len(hpass)} of "
      f"{sum(len(T['holdout']) for T in res['tf'].values())}"
      + (" (" + "; ".join(f"{tf} {fam}" for tf, fam, _ in hpass) + ")" if hpass else "") + ".")
    w("")
    w("## Untouched holdout — the one run of each chosen setup")
    w("")
    w("| Timeframe | Setup (variant chosen in discovery) | Trades | Mean R | t | Stress R | Years > 0 | Passed discovery | Holdout | SIGNAL |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for tf, T in res["tf"].items():
        for fam, h in T["holdout"].items():
            a = h["all"]
            dp = next(r for r in T["rows"] if r["family"] == fam and r["variant"] == h["variant"])["pass"]
            w(f"| {tf} | {fam} {FAMNAME[fam]} ({h['variant']}) | {a['n']} | {_r(a.get('meanR'))} | "
              f"{_r(a.get('t0'), 1)} | {_r(h['stress'].get('meanR'))} | {h['years_pos']}/{h['years_n']} | "
              f"{'yes' if dp else 'no'} | {'pass' if h['pass'] else 'fail'} | {'**SIGNAL**' if h['signal'] else '–'} |")
    w("")
    w("Holdout pass = mean R > 0, t ≥ 2.6, stress mean R ≥ 0, and mean R > 0 in at least 60 % of its years.")
    w("")
    w("## Before and after costs (holdout)")
    w("")
    w("Before costs = the price move alone, in R. Costs = spread + commission (0.9 pip) + swap, in R of each trade's "
      "own stop. A small stop makes the same 0.9 pip a bigger share of the risk.")
    w("")
    w("| Timeframe | Setup | Median stop (pips) | Before costs (R) | Costs (R) | After costs (R) |")
    w("|---|---|---|---|---|---|")
    for tf, T in res["tf"].items():
        for fam, h in T["holdout"].items():
            a = h["all"]
            if a.get("n"):
                w(f"| {tf} | {fam} {FAMNAME[fam]} | {a['med_stop']:.1f} | {_r(a.get('grossR'))} | "
                  f"{_r(-a['costR']) if a.get('costR') is not None else '–'} | {_r(a['meanR'])} |")
    w("")
    w(reading(res))
    w("")
    w("## Discovery — every variant")
    w("")
    w("Cells: trades · mean R. Random t = the check period against random entries with the same stops, targets, exits, "
      "session and trend state (needs ≥ 2.0). Stress = design + check at 1.5 pip + 1.0 pip a night. ✓ = the variant "
      "chosen for the holdout (best of design and check, the worse of the two counts).")
    w("")
    for tf, T in res["tf"].items():
        w(f"### {tf} — discovery: {T['discovery_source']}; holdout: {T['holdout_source']}")
        w("")
        w("| Setup | Variant | Design | Check | Random t (check) | Stress R | Trades a month | Median stop (pips) | Nights held | Pass |")
        w("|---|---|---|---|---|---|---|---|---|---|")
        for r in T["rows"]:
            ch = "✓ " if T["chosen"].get(r["family"]) == r["variant"] else ""
            c = r["check"]
            w(f"| {r['family']} {FAMNAME[r['family']]} | {ch}{r['variant']} | {_cell(r['design'])} | {_cell(c)} | "
              f"{_r(r['random']['check']['t'], 1)} | {_r(r['stress'].get('meanR'))} | "
              f"{_r(r['per_month']['check'], 1, False)} | {_r(c.get('med_stop'), 1, False)} | "
              f"{_r(c.get('nights'), 2, False)} | {'**pass**' if r['pass'] else '–'} |")
        w("")
    w("## Money check for the chosen setups (holdout period, $60 balance)")
    w("")
    w("0.01 lot = $0.10 a pip, the smallest size. Risk at 0.01 lot uses the median stop; 1 % risk of $60 = $0.60.")
    w("")
    w("| Timeframe | Setup | Trades a month | Median stop | Risk at 0.01 lot | % of $60 | Lot for 1 % risk | $ a month at 0.01 lot | Worst drawdown at 0.01 lot | Longest losing run |")
    w("|---|---|---|---|---|---|---|---|---|---|")
    for tf, T in res["tf"].items():
        for fam, h in T["holdout"].items():
            if not h["all"].get("n"):
                continue
            w(f"| {tf} | {fam} | {h['per_month']:.1f} | {h['all']['med_stop']:.1f} pips | ${h['risk_001']:.2f} | "
              f"{h['risk_pct']:.1f} % | {h['lot_1pct']:.3f} | ${h['usd_month_001']:+.2f} | ${h['dd_usd_001']:.2f} | "
              f"{h['all']['lose_run']} |")
    w("")
    w("## Data")
    w("")
    w("| Timeframe | Source | Candles | First | Last | Periods |")
    w("|---|---|---|---|---|---|")
    for tf, rows in res["data"].items():
        for r in rows:
            per = "; ".join(f"{k} {a} → {b}" for k, (a, b) in r["periods"].items())
            w(f"| {tf} | {r['source']} | {r['candles']:,} | {r['first'][:16]} | {r['last'][:16]} | {per} |")
    w("")
    w("Period end dates are exclusive. 15 m / 30 m / 1 h: discovery on Twelve Data 2020–2026, holdout on Oanda "
      "2010–2020 (as Addendum R). 4 h / daily: Oanda to 18 Mar 2020 then Twelve Data, so the holdout is the most recent "
      "years. 1 m: Oanda only.")
    w("")
    w("## Engine checks")
    w("")
    w("| Timeframe | Trades re-simulated by a plain loop | Mismatches | Higher-timeframe candle not yet closed | Swap-night mismatches | T1 / T3 entries recomputed | Differences |")
    w("|---|---|---|---|---|---|---|")
    for tf, v in res["validation"].items():
        w(f"| {tf} | {v['sim_checked']} | {v['sim_mismatch']} | {v['htf_bad']} / 300 | {v['nights_mismatch']} | "
          f"{v['t1_n']} / {v['t3_n']} | {v['t1_diff']} / {v['t3_diff']} |")
    w("")
    w("Details fixed before the run (see the module docstring of `run_gbp3.py`): stops fill at the open when price "
      "gaps beyond them; T3 uses the most recent break; T4's target is the middle band at entry; T5's random entries "
      "come from its own EMA50-above-EMA200 regime; swap is charged for rollovers after entry up to the exit candle's "
      "open. The swap of 0.5 pip a night is an assumption — Pepperstone's live GBPUSD swap could not be read.")
    w("")
    open(path, "w").write("\n".join(L))


if __name__ == "__main__":
    main(sys.argv[1:])
