"""Addendum R (research/prereg_v4.md): GBPUSD wider search — fade scalps (R1, R2), day trades (R3, R4), London move
(R5), hour drift (R6), fixing flows (R7), close-the-trade warnings (W1-W5), and one run on the untouched Oanda
2010-2020 holdout. Rules frozen in the addendum; nothing here is tuned after a result.

Usage: python3 -m v4.research.run_gbp2          (writes reports/gbp_search.md and .json)
       python3 -m v4.research.run_gbp2 --md-only
Data:  data/gbpusd_m5_utc.csv (discovery), data/gbpusd_oanda_m5_utc.csv (holdout)
"""
import json
import math
import os
import sys

import numpy as np
import pandas as pd
from numba import njit

from v4.research import run_gbp as G
from v4.research.run_gbp import (COST, COST_HI, NY, PIP, SEED, USD_PIP, asian_levels, build, ema, log, net_r,
                                 one_at_a_time, rolling_max_prev, rolling_min, side_view, sim_many, stats, welch)

HERE = os.path.dirname(os.path.abspath(__file__))
OANDA = os.path.join(HERE, "data", "gbpusd_oanda_m5_utc.csv")
OUT = os.path.join(HERE, "reports")
HOLD = ("2010-01-01", "2020-03-19")
WARM = "2009-01-01"
DISC = ("design", "check")
TIME_FAM = ("R5", "R6", "R7")


# ── frames ─────────────────────────────────────────────────────────────────────────────────────────────────────
def load_oanda():
    df = pd.read_csv(OANDA)
    df.index = pd.to_datetime(df.pop("time_utc"), utc=True)
    df = df[df.index >= pd.Timestamp(WARM, tz="UTC")]
    return df[["open", "high", "low", "close"]]


def frame(df, holdout=False):
    f = build(df)
    idx = df.index
    if holdout:
        tt = idx.tz_convert(None)
        per = np.full(len(df), "", object)
        per[(tt >= HOLD[0]) & (tt < HOLD[1])] = "holdout"
        f["per"] = per
    c = f["c"]
    # H1 EMA20 of the last closed H1 candle (same clock as build()'s H1 trend)
    hb = idx.floor("1h")
    h1 = pd.Series(c, index=idx).groupby(hb).last()
    e20 = ema(h1.to_numpy(), 20)
    end = (h1.index + pd.Timedelta(hours=1)).as_unit("ns").asi8
    j = np.searchsorted(end, f["t"] + 300_000_000_000, side="right") - 1
    f["h1e20"] = np.where(j >= 0, e20[np.maximum(j, 0)], np.nan)
    # H4 candles of the forex day (blocks from 17:00 New York), closed state from the bar that ends the block
    nyn = idx.tz_convert(NY).tz_localize(None) + pd.Timedelta(hours=7)
    key = nyn.floor("4h").asi8
    bi = np.r_[0, np.cumsum(key[1:] != key[:-1])]
    lastbar = np.r_[bi[1:] != bi[:-1], True]
    bc = c[lastbar]
    b20, b50 = ema(bc, 20), ema(bc, 50)
    bup, bdn = (bc > b50) & (b20 > b50), (bc < b50) & (b20 < b50)
    k = np.where(lastbar, bi, bi - 1)
    okk = k >= 0
    f["h4up"] = np.where(okk, bup[np.maximum(k, 0)], False)
    f["h4dn"] = np.where(okk, bdn[np.maximum(k, 0)], False)
    # previous forex day's high / low
    di = f["didx"]
    dh = pd.Series(f["h"]).groupby(di).max().to_numpy()
    dl = pd.Series(f["l"]).groupby(di).min().to_numpy()
    f["pdh"] = np.where(di > 0, dh[np.maximum(di - 1, 0)], np.nan)
    f["pdl"] = np.where(di > 0, dl[np.maximum(di - 1, 0)], np.nan)
    # clocks: London and Tokyo minute of the day
    lon = idx.tz_convert("Europe/London")
    tok = idx.tz_convert("Asia/Tokyo")
    f["lon_min"] = (lon.hour * 60 + lon.minute).to_numpy().astype(np.int64)
    f["tok_min"] = (tok.hour * 60 + tok.minute).to_numpy().astype(np.int64)
    f["year"] = idx.year.to_numpy()
    f["ok_time"] = ~f["fri_late"] & np.isfinite(f["atr"])
    return f


# ── simulation ────────────────────────────────────────────────────────────────────────────────────────────────
@njit(cache=True)
def sim_to_bar(t0s, xbars, Es, SLs, TPs, h, l, c, endb):
    """Exit at stop / target or at the close of bar xbars[q] (time exit). Reason 0 stop, 1 target, 2 time, 3 gap."""
    k = len(t0s)
    px = np.empty(k)
    xb = np.empty(k, np.int64)
    why = np.empty(k, np.int64)
    for q in range(k):
        t0, E, SL, TP = t0s[q], Es[q], SLs[q], TPs[q]
        px[q], xb[q], why[q] = c[t0], t0, 3
        t = t0 + 1
        while t <= xbars[q]:
            if l[t] <= SL:
                px[q], xb[q], why[q] = SL, t, 0
                break
            if h[t] >= TP:
                px[q], xb[q], why[q] = TP, t, 1
                break
            if t == xbars[q] or endb[t]:
                px[q], xb[q], why[q] = c[t], t, 2 if t == xbars[q] else 3
                break
            t += 1
    return px, xb, why


def simulate(f, side, t0, SL, tgt=None, TP=None, maxb=12, exit_min=-1, xbar=None, otat=True):
    """Long logic on the side's view (shorts mirrored). SL / TP in view coordinates. Returns a trade DataFrame."""
    v = side_view(f, side)
    t0 = np.asarray(t0, np.int64)
    if len(t0) == 0:
        return pd.DataFrame()
    E = v["c"][t0]
    SL = np.minimum(np.asarray(SL, float), E - 3 * PIP)
    R = E - SL
    TP = E + tgt * R if TP is None else np.asarray(TP, float)
    if xbar is not None:
        px, xb, why = sim_to_bar(t0, np.asarray(xbar, np.int64), E, SL, TP, v["h"], v["l"], v["c"], f["endb"])
    else:
        px, xb, why = sim_many(t0, E, SL, TP, maxb, v["h"], v["l"], v["c"], f["endb"], f["ny_min"], exit_min)
    d = pd.DataFrame(dict(t0=t0, side=side, E=E, SL=SL, TP=TP, R=R, px=px, xb=xb, why=why))
    d["rp"] = R / PIP
    d["pips"] = (px - E) / PIP
    d["tgtR"] = (TP - E) / R
    if otat:
        d = d[one_at_a_time(d["t0"].to_numpy(), d["xb"].to_numpy())].copy()
    d["per"] = f["per"][d["t0"]]
    d["ses"] = f["ses"][d["t0"]]
    d["stop_atr"] = d["R"] / f["atr"][d["t0"]]
    d["year"] = f["year"][d["t0"]]
    d["win"] = f["win"][d["t0"]]
    return d[d["per"] != ""].copy()


def first_per_day(f, i):
    i = np.asarray(i, np.int64)
    if len(i) == 0:
        return i
    _, first = np.unique(f["didx"][i], return_index=True)
    return i[np.sort(first)]


def bar_at(f, i, clock, minute, maxahead=40):
    """For each entry bar i: the first later bar (within maxahead) whose clock minute == minute, else -1."""
    n = f["n"]
    out = np.full(len(i), -1, np.int64)
    ck = f[clock]
    for q, a in enumerate(i):
        for t in range(a + 1, min(n, a + maxahead + 1)):
            if ck[t] == minute:
                out[q] = t
                break
    return out


# ── R1 fade ───────────────────────────────────────────────────────────────────────────────────────────────────
@njit(cache=True)
def fade_scan(c, h, L, brk, atr):
    """Breaks above level L (brk[j] True: close above L[j]); first close back below L[j] within 6 candles -> entry k.
    Returns break bar, entry bar, stop (highest high from break to entry + 0.1 ATR) — in the given (maybe mirrored)
    coordinates."""
    n = len(c)
    J, K, ST = [], [], []
    for j in range(n):
        if not brk[j]:
            continue
        hh = h[j]
        for k in range(j + 1, min(n, j + 7)):
            hh = max(hh, h[k])
            if c[k] < L[j]:
                J.append(j)
                K.append(k)
                ST.append(hh + 0.1 * atr[k])
                break
    return np.array(J, np.int64), np.array(K, np.int64), np.array(ST)


def r1_candidates(f):
    """Returns {side: (t0, SL_view)} for fades of breaks (side -1 = fade of a break above = short)."""
    out = {}
    ah, al = asian_levels(f)
    m = f["ny_min"]
    winmask = (m >= 120) & (m < 720) & f["ok_time"]
    for side in (-1, 1):
        if side == -1:      # breaks above, real prices
            c, h = f["c"], f["h"]
            lv = dict(two_h=rolling_max_prev(f["h"], 24), asia=ah, pd=f["pdh"])
        else:               # breaks below, mirrored prices
            c, h = -f["c"], -f["l"]
            lv = dict(two_h=-pd.Series(f["l"]).shift(1).rolling(24).min().to_numpy(), asia=-al, pd=-f["pdl"])
        pc = np.r_[c[0], c[:-1]]
        best = {}
        for name, L in lv.items():
            L = np.asarray(L, float)
            ok = np.isfinite(L)
            if name == "two_h":
                brk = ok & (c > L)
            else:
                brk = ok & (c > L) & (pc <= L)
            J, K, ST = fade_scan(c, h, np.where(ok, L, np.inf), brk, f["atr"])
            for j, k, s in zip(J, K, ST):
                if winmask[k] and (k not in best or j < best[k][0]):
                    best[k] = (j, s)
        # round 00 / 50 levels
        Lr = np.floor(c / 0.005 + 1e-9) * 0.005
        brk = (pc < Lr) & (c >= Lr) & np.isfinite(f["atr"])
        J, K, ST = fade_scan(c, h, np.where(brk, Lr - 1e-12, np.inf), brk, f["atr"])
        for j, k, s in zip(J, K, ST):
            if winmask[k] and (k not in best or j < best[k][0]):
                best[k] = (j, s)
        ks = np.array(sorted(best), np.int64)
        st = np.array([best[k][1] for k in ks])
        out[side] = (ks, -st)          # view coordinates: SL_view = -stop (see Addendum R notes in the report)
    return out


# ── R2 band fade ───────────────────────────────────────────────────────────────────────────────────────────────
def r2_candidates(f):
    out = {}
    for side in (1, -1):
        v = side_view(f, side)
        c, l = v["c"], v["l"]
        s = pd.Series(c)
        mid = s.rolling(20).mean().to_numpy()
        lo = mid - 2 * s.rolling(20).std(ddof=0).to_numpy()
        pc, plo = np.r_[np.nan, c[:-1]], np.r_[np.nan, lo[:-1]]
        sig = (pc < plo) & (c > lo) & f["ok_time"]
        i = np.nonzero(sig)[0]
        out[side] = (i, rolling_min(l, 3)[i] - 0.1 * f["atr"][i], mid[i])
    return out


# ── R3 / R4 day trades ─────────────────────────────────────────────────────────────────────────────────────────
def r3_candidates(f):
    out = {}
    m = f["ny_min"]
    w = (m >= 120) & (m < 660) & f["ok_time"]
    for side in (1, -1):
        v = side_view(f, side)
        e = f["h1e20"] if side == 1 else -f["h1e20"]
        tr = (f["h4up"] & f["up"]) if side == 1 else (f["h4dn"] & f["dn"])
        sig = w & tr & (v["l"] <= e) & (v["c"] > e) & (v["c"] > v["o"])
        i = first_per_day(f, np.nonzero(sig)[0])
        out[side] = (i, rolling_min(v["l"], 12)[i] - 0.1 * f["atr"][i])
    return out


def r4_candidates(f):
    out = {}
    m = f["ny_min"]
    w = (m >= 120) & (m < 660)
    for side in (1, -1):
        v = side_view(f, side)
        lev = f["pdh"] if side == 1 else -f["pdl"]
        tr = f["h4up"] if side == 1 else f["h4dn"]
        first = first_per_day(f, np.nonzero(w & np.isfinite(lev) & (v["c"] > lev))[0])
        i = first[tr[first] & f["ok_time"][first]]
        out[side] = (i, rolling_min(v["l"], 12)[i] - 0.1 * f["atr"][i])
    return out


# ── R5 / R6 / R7 time-based ───────────────────────────────────────────────────────────────────────────────────
def r5_trades(f, direction, xmin):
    m, di = f["ny_min"], f["didx"]
    o2 = pd.Series(np.where(m == 120, f["o"], np.nan)).groupby(di).transform("first").to_numpy()
    k = np.nonzero((m == 475) & np.isfinite(o2) & f["ok_time"])[0]
    mv = (f["c"][k] - o2[k]) / PIP
    k, mv = k[np.abs(mv) >= 20], mv[np.abs(mv) >= 20]
    xb = bar_at(f, k, "ny_min", xmin - 5, (xmin - 475) // 5 + 6)
    k, mv, xb = k[xb > 0], mv[xb > 0], xb[xb > 0]
    sd = np.sign(mv).astype(int) * (1 if direction == "same" else -1)
    parts = []
    for side in (1, -1):
        q = sd == side
        if q.any():
            E = side_view(f, side)["c"][k[q]]
            parts.append(simulate(f, side, k[q], E - 20 * PIP, TP=E + 1.0, xbar=xb[q], otat=False))
    return pd.concat(parts) if parts else pd.DataFrame()


def hour_drift(f, period):
    """Mean and t of (hour close - hour open) in pips per New York hour, in one period."""
    m = f["ny_min"]
    res = {}
    for H in range(24):
        a = np.nonzero((m == H * 60) & (f["per"] == period))[0]
        b = a + 11
        ok = (b < f["n"]) & (f["ny_min"][np.minimum(b, f["n"] - 1)] == H * 60 + 55)
        a, b = a[ok], b[ok]
        x = (f["c"][b] - f["o"][a]) / PIP
        res[H] = dict(n=int(len(x)), mean=float(x.mean()), t=float(x.mean() / (x.std(ddof=1) / math.sqrt(len(x)))))
    return res


def r6_trades(f, H, sign):
    m = f["ny_min"]
    e_min = (H * 60 - 5) % 1440
    k = np.nonzero((m == e_min) & f["ok_time"])[0]
    xb = bar_at(f, k, "ny_min", H * 60 + 55, 14)
    k, xb = k[xb > 0], xb[xb > 0]
    E = side_view(f, sign)["c"][k]
    return simulate(f, sign, k, E - 15 * PIP, TP=E + 1.0, xbar=xb, otat=False)


R7_LEGS = [("London pre-fix 1 h (short)", "lon_min", 895, 955, -1), ("London pre-fix 2 h (short)", "lon_min", 835, 955, -1),
           ("London post-fix 1 h (long)", "lon_min", 955, 1015, 1), ("London post-fix 2 h (long)", "lon_min", 955, 1075, 1),
           ("Tokyo pre-fix 1 h (short)", "tok_min", 530, 590, -1), ("Tokyo post-fix 1 h (long)", "tok_min", 590, 650, 1)]


def r7_trades(f, leg):
    _, clock, a, b, side = leg
    k = np.nonzero((f[clock] == a) & f["ok_time"])[0]
    xb = bar_at(f, k, clock, b, (b - a) // 5 + 4)
    k, xb = k[xb > 0], xb[xb > 0]
    E = side_view(f, side)["c"][k]
    return simulate(f, side, k, E - 10 * PIP, TP=E + 1.0, xbar=xb, otat=False)


# ── variants ───────────────────────────────────────────────────────────────────────────────────────────────────
def variants(f):
    """{family: [(variant name, trades DataFrame, random-baseline spec or None)]}."""
    V = {}
    c1 = r1_candidates(f)
    rows = []
    for tgt in (1.0, 1.5, 2.0):
        for trend in (False, True):
            parts = []
            for side, (i, sl) in c1.items():
                if trend:
                    tr = f["up"] if side == 1 else f["dn"]
                    k = tr[i]
                    i2, sl2 = i[k], sl[k]
                else:
                    i2, sl2 = i, sl
                parts.append(simulate(f, side, i2, sl2, tgt=tgt, maxb=12))
            nm = f"{tgt:g}R" + (" · H1 with the trade" if trend else " · any H1")
            rows.append((nm, pd.concat(parts), dict(cond="h1" if trend else "all", maxb=12, exit_min=-1)))
    V["R1 FADE"] = rows
    c2 = r2_candidates(f)
    m = f["ny_min"]
    sess = {"Asia 19-01 NY": (m >= 1140) | (m < 60), "London+NY 02-12 NY": (m >= 120) & (m < 720)}
    rows = []
    for tname in ("middle band", "1R", "1.5R"):
        for sname, smask in sess.items():
            parts = []
            for side, (i, sl, mid) in c2.items():
                k = smask[i]
                i2, sl2, mid2 = i[k], sl[k], mid[k]
                if tname == "middle band":
                    E = side_view(f, side)["c"][i2]
                    R = E - np.minimum(sl2, E - 3 * PIP)
                    keep = (mid2 - E) >= 0.5 * R
                    parts.append(simulate(f, side, i2[keep], sl2[keep], TP=mid2[keep], maxb=12))
                else:
                    parts.append(simulate(f, side, i2, sl2, tgt=1.0 if tname == "1R" else 1.5, maxb=12))
            rows.append((f"{tname} · {sname}", pd.concat(parts), dict(cond="all", maxb=12, exit_min=-1)))
    V["R2 BAND FADE"] = rows
    for fam, cand, cond in (("R3 TREND PULLBACK (day)", r3_candidates(f), "h4h1"), ("R4 PREV-DAY BREAKOUT (day)", r4_candidates(f), "h4")):
        rows = []
        for tgt in (1.5, 2.0, 3.0):
            parts = [simulate(f, side, i, sl, tgt=tgt, maxb=10 ** 6, exit_min=1020) for side, (i, sl) in cand.items()]
            rows.append((f"{tgt:g}R, day end", pd.concat(parts), dict(cond=cond, maxb=10 ** 6, exit_min=1020)))
        V[fam] = rows
    rows = []
    for direction in ("same", "opposite"):
        for xmin, xl in ((600, "10:00"), (720, "12:00"), (960, "16:00")):
            rows.append((f"{direction} as London, exit {xl} NY", r5_trades(f, direction, xmin), None))
    V["R5 LONDON MOVE -> NY"] = rows
    V["R7 FIX FLOWS"] = [(leg[0], r7_trades(f, leg), None) for leg in R7_LEGS]
    return V


def random_base2(f, d, spec, name, n_per=20):
    """Random entries in the same side, trend state, session and period; stop (ATR units) and target (R) drawn
    jointly from the trades; same exits and cost."""
    rng = np.random.default_rng(SEED + sum(map(ord, name)))
    outs = []
    for side in (1, -1):
        q = d[d["side"] == side]
        if len(q) == 0:
            continue
        v = side_view(f, side)
        if spec["cond"] == "h1":
            cond = f["up"] if side == 1 else f["dn"]
        elif spec["cond"] == "h4h1":
            cond = (f["h4up"] & f["up"]) if side == 1 else (f["h4dn"] & f["dn"])
        elif spec["cond"] == "h4":
            cond = f["h4up"] if side == 1 else f["h4dn"]
        else:
            cond = np.ones(f["n"], bool)
        base = cond & f["ok_time"] & (f["per"] != "")
        for (p, s_), qq in q.groupby(["per", "ses"]):
            pool = np.nonzero(base & (f["per"] == p) & (f["ses"] == s_))[0]
            k = len(qq) * n_per
            if len(pool) == 0:
                continue
            t0 = np.sort(rng.choice(pool, size=k, replace=True))
            pick = rng.integers(0, len(qq), size=k)
            st = qq["stop_atr"].to_numpy()[pick] * f["atr"][t0]
            tg = qq["tgtR"].to_numpy()[pick]
            E = v["c"][t0]
            SL = np.minimum(E - st, E - 3 * PIP)
            R = E - SL
            px, xb, why = sim_many(t0, E, SL, E + tg * R, spec["maxb"], v["h"], v["l"], v["c"], f["endb"], f["ny_min"],
                                   spec["exit_min"])
            outs.append(pd.DataFrame(dict(per=p, pips=(px - E) / PIP, rp=R / PIP)))
    return pd.concat(outs) if outs else pd.DataFrame(columns=["per", "pips", "rp"])


def t_zero(d, cost=COST):
    r = net_r(d, cost).to_numpy()
    if len(r) < 2:
        return float("nan")
    return float(r.mean() / (r.std(ddof=1) / math.sqrt(len(r))))


def evaluate(f, fam, name, d, spec):
    row = {p: stats(d[d["per"] == p]) for p in DISC}
    row["disc_cost_hi"] = stats(d[d["per"].isin(DISC)], COST_HI)
    row["t_zero"] = {p: t_zero(d[d["per"] == p]) for p in DISC}
    if spec is not None:
        b = random_base2(f, d, spec, fam + name)
        row["random"] = {p: dict(meanR=float(net_r(b[b["per"] == p]).mean()) if (b["per"] == p).any() else None,
                                 t=welch(net_r(d[d["per"] == p]), net_r(b[b["per"] == p]))) for p in DISC}
    row["minR"] = min(row[p].get("meanR", -9) if row[p].get("n", 0) else -9 for p in DISC)
    nmin = 60 if fam[:2] in ("R3", "R4") + TIME_FAM else 100
    tchk = row["random"]["check"]["t"] if spec is not None else row["t_zero"]["check"]
    row["disc_pass"] = bool(all(row[p].get("n", 0) >= nmin and row[p]["meanR"] > 0 for p in DISC)
                            and (tchk or 0) >= 2.0 and row["disc_cost_hi"].get("meanR", -9) >= 0)
    return row


# ── exit warnings ─────────────────────────────────────────────────────────────────────────────────────────────
@njit(cache=True)
def warn_scan(t0s, xbs, Es, Rs, o, h, l, c, atr, against, nprog):
    """First firing bar (before the exit bar) of W1-W5 for each trade, -1 if none; long logic on view prices."""
    k = len(t0s)
    out = np.full((k, 5), -1, np.int64)
    for q in range(k):
        t0, xb, E, R = t0s[q], xbs[q], Es[q], Rs[q]
        lo0 = l[t0]
        best = -1e18
        reached = False
        for t in range(t0 + 1, xb):
            best = max(best, h[t])
            if best >= E + R:
                reached = True
            if out[q, 0] < 0 and against[t] and not against[t - 1]:
                out[q, 0] = t
            if out[q, 1] < 0 and c[t] < lo0:
                out[q, 1] = t
            if out[q, 2] < 0 and (o[t] - c[t]) >= atr[t]:
                out[q, 2] = t
            if out[q, 3] < 0 and t == t0 + nprog[q] and best < E + 0.5 * R:
                out[q, 3] = t
            if out[q, 4] < 0 and reached and c[t] <= E:
                out[q, 4] = t
    return out


WNAMES = ["W1 H1 FLIP", "W2 SIGNAL CANDLE BROKEN", "W3 STRONG CANDLE AGAINST", "W4 NO PROGRESS", "W5 GAVE BACK"]


def warnings_table(f, trades):
    """trades: list of (DataFrame, nprog). Returns per-period rows of warned-trade stats per warning."""
    rows = []
    for d, nprog in trades:
        for side in (1, -1):
            q = d[d["side"] == side]
            if len(q) == 0:
                continue
            v = side_view(f, side)
            against = f["dn"] if side == 1 else f["up"]
            w = warn_scan(q["t0"].to_numpy(np.int64), q["xb"].to_numpy(np.int64), q["E"].to_numpy(), q["R"].to_numpy(),
                          v["o"], v["h"], v["l"], v["c"], f["atr"], against, np.full(len(q), nprog, np.int64))
            for wi in range(5):
                tw = w[:, wi]
                m_ = tw >= 0
                if not m_.any():
                    continue
                qq = q[m_]
                close_pips = (v["c"][tw[m_]] - qq["E"].to_numpy()) / PIP
                rows.append(pd.DataFrame(dict(w=WNAMES[wi], per=qq["per"].to_numpy(), rp=qq["rp"].to_numpy(),
                                              hold=qq["pips"].to_numpy(), close=close_pips, tp=(qq["why"] == 1).to_numpy())))
    if not rows:
        return {}
    x = pd.concat(rows)
    x["diff"] = (x["close"] - x["hold"]) / x["rp"]
    res = {}
    for (wn, p), g in x.groupby(["w", "per"]):
        res.setdefault(wn, {})[p] = dict(n=int(len(g)), close_minus_hold=float(g["diff"].mean()),
                                         hold_R=float(((g["hold"] - COST) / g["rp"]).mean()),
                                         close_R=float(((g["close"] - COST) / g["rp"]).mean()), tp_after=float(g["tp"].mean()))
    return res


# ── Q setups (info) ───────────────────────────────────────────────────────────────────────────────────────────
Q_GATES = {"S1 PULLBACK": ("fast", "window"), "S2 RALLY": ("window",), "S3 BREAKOUT": ("window",),
           "S4 RETEST": ("fast", "window"), "S5 LONDON BREAKOUT": (), "S6 ASIAN FAKEOUT": ()}


def q_setups(f):
    G._SQ.clear()                      # squeeze() caches per process; one frame at a time
    cand, lab = G.setups(f), G.labels(f)
    out = {}
    for name, parts in cand.items():
        exit_min = 720 if name[:2] in ("S5", "S6") else -1
        ds = []
        for side, i, sl in parts:
            i, sl = np.asarray(i, np.int64), np.asarray(sl, float)
            k = np.ones(len(i), bool)
            for g in Q_GATES[name]:
                k &= np.asarray(lab[g])[i].astype(bool)
            if k.any():
                ds.append(simulate(f, side, i[k], sl[k], tgt=1.5, maxb=12, exit_min=exit_min))
        out[name] = pd.concat(ds)
    return out


# ── main ──────────────────────────────────────────────────────────────────────────────────────────────────────
def hold_eval(d):
    h = d[d["per"] == "holdout"]
    row = dict(all=stats(h), cost_hi=stats(h, COST_HI), t_zero=t_zero(h))
    yrs = {int(y): stats(g) for y, g in h.groupby("year")}
    row["years"] = yrs
    row["years_pos"] = int(sum(1 for y in range(2010, 2020) if yrs.get(y, {}).get("n", 0) and yrs[y]["meanR"] > 0))
    a = row["all"]
    row["pass"] = bool(a.get("n", 0) > 0 and a["meanR"] > 0 and row["t_zero"] >= 2.6 and row["cost_hi"]["meanR"] >= 0
                       and row["years_pos"] >= 6)
    return row


def money(d, f, per):
    q = d[d["per"] == per]
    days = len(np.unique(f["didx"][f["per"] == per]))
    hours = float(((f["per"] == per) & f["win"]).sum() / 12.0)
    net = (q["pips"] - COST).sum() * USD_PIP
    ph = net / hours if hours else float("nan")
    lot5 = 0.04 * 5.0 / ph if ph and ph > 0 else None
    s = stats(q)
    return dict(per_day=len(q) / days, usd_day=net / days, usd_hour=ph, lot_for_5=lot5,
                dd_usd_at_lot=(s.get("dd_pips", 0) * 10 * lot5) if lot5 else None)


def main(argv):
    if "--md-only" in argv:
        write_md(json.load(open(os.path.join(OUT, "gbp_search.json"))), os.path.join(OUT, "gbp_search.md"))
        return None
    res = dict(meta=dict(cost=COST, cost_hi=COST_HI, holdout=HOLD, design=G.DESIGN, check=G.CHECK))
    log("discovery frame")
    df = G.load5()
    f = frame(df)
    V = variants(f)
    hd = {p: hour_drift(f, p) for p in DISC}
    res["hour_drift"] = hd
    qual = [H for H in range(24) if all(abs(hd[p][H]["t"]) >= 2.5 for p in DISC)
            and np.sign(hd["design"][H]["mean"]) == np.sign(hd["check"][H]["mean"])]
    res["R6_hours"] = qual
    V["R6 HOUR DRIFT"] = [(f"NY hour {H:02d}:00 ({'long' if hd['design'][H]['mean'] > 0 else 'short'})",
                           r6_trades(f, H, 1 if hd["design"][H]["mean"] > 0 else -1), None) for H in qual]
    disc, chosen = {}, {}
    for fam, rows in V.items():
        disc[fam] = {}
        for nm, d, spec in rows:
            if len(d) == 0:
                continue
            disc[fam][nm] = evaluate(f, fam, nm, d, spec)
            log(fam, nm, round(disc[fam][nm]["minR"], 3), disc[fam][nm]["disc_pass"])
        if fam.startswith("R6"):
            chosen[fam] = list(disc[fam])
        elif disc[fam]:
            chosen[fam] = [max(disc[fam], key=lambda k: (disc[fam][k]["minR"], -list(disc[fam]).index(k)))]
    res["discovery"] = disc
    res["chosen"] = chosen
    # warnings on discovery trades (chosen variants of R1-R4 and Q's S1-S6)
    spec_of = {fam: {nm: (d, sp) for nm, d, sp in rows} for fam, rows in V.items()}
    qd = q_setups(f)
    wl = [(spec_of[fam][chosen[fam][0]][0], 12 if fam[:2] in ("R3", "R4") else 6) for fam in chosen if fam[:2] in ("R1", "R2", "R3", "R4")]
    wl += [(d, 6) for d in qd.values()]
    wdisc = warnings_table(f, wl)
    # money for discovery-passing chosen variants
    log("holdout frame (one run)")
    dh = load_oanda()
    fh = frame(dh, holdout=True)
    Vh = variants(fh)
    hdr = {}
    hold = {}
    for fam, names in chosen.items():
        hold[fam] = {}
        for nm in names:
            if fam.startswith("R6"):
                H = int(nm.split()[2][:2])
                d = r6_trades(fh, H, 1 if hd["design"][H]["mean"] > 0 else -1)
            else:
                d = {n_: d_ for n_, d_, _ in Vh[fam]}[nm]
            hold[fam][nm] = hold_eval(d)
            hdr[(fam, nm)] = d
            log("holdout", fam, nm, hold[fam][nm]["all"].get("meanR"), hold[fam][nm]["t_zero"], hold[fam][nm]["pass"])
    res["holdout"] = hold
    res["hour_drift_holdout"] = hour_drift(fh, "holdout")
    qh = q_setups(fh)
    res["holdout_info"] = {k: hold_eval(v) for k, v in qh.items()}
    # S7 SN1 port on the holdout (info): run_gbp's periods pointed at the holdout dates for this one call
    d0, c0 = G.DESIGN, G.CHECK
    try:
        G.DESIGN, G.CHECK = HOLD, ("2099-01-01", "2099-01-02")
        s7 = G.sn1_port(dh[dh.index >= pd.Timestamp(WARM, tz="UTC")])
        res["holdout_info"]["S7 SN1 PORT (15 m)"] = {k: dict(all=v["design"], random_t=v["random"]["design"]["t"])
                                                    for k, v in s7.items()}
    finally:
        G.DESIGN, G.CHECK = d0, c0
    wl_h = [(hdr[(fam, chosen[fam][0])], 12 if fam[:2] in ("R3", "R4") else 6) for fam in chosen if fam[:2] in ("R1", "R2", "R3", "R4")]
    wl_h += [(d, 6) for d in qh.values()]
    wh = warnings_table(fh, wl_h)
    W = {}
    for wn in WNAMES:
        W[wn] = {**wdisc.get(wn, {}), **wh.get(wn, {})}
        ps = ("design", "check", "holdout")
        W[wn]["close_now"] = bool(all(W[wn].get(p, {}).get("n", 0) >= 200 and W[wn][p]["close_minus_hold"] >= 0.05 for p in ps))
    res["warnings"] = W
    dec = {}
    for fam, names in chosen.items():
        for nm in names:
            ok = disc[fam][nm]["disc_pass"] and hold[fam][nm]["pass"]
            dec[f"{fam} · {nm}"] = "SIGNAL" if ok else "PRACTICE"
            if ok:
                d_disc = spec_of[fam][nm][0]
                res.setdefault("money", {})[f"{fam} · {nm}"] = {p: money(d_disc, f, p) for p in DISC}
                res["money"][f"{fam} · {nm}"]["holdout"] = money(hdr[(fam, nm)], fh, "holdout")
    res["decision"] = dec
    os.makedirs(OUT, exist_ok=True)
    with open(os.path.join(OUT, "gbp_search.json"), "w") as fh_:
        json.dump(res, fh_, indent=1, default=lambda o: None if (isinstance(o, float) and not math.isfinite(o)) else
                  (int(o) if isinstance(o, np.integer) else (float(o) if isinstance(o, np.floating) else str(o))))
    write_md(json.load(open(os.path.join(OUT, "gbp_search.json"))), os.path.join(OUT, "gbp_search.md"))
    log("done")
    return res


def _r(x, nd=3):
    return "–" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:+.{nd}f}"


def _t(x):
    return "–" if x is None or (isinstance(x, float) and not math.isfinite(x)) else f"{x:+.1f}"


def write_md(res, path):
    L = []
    a = L.append
    disc, hold, chosen, dec = res["discovery"], res["holdout"], res["chosen"], res["decision"]
    a("# GBPUSD wider search (Addendum R): fade scalps, day trades, time-of-day effects, close-the-trade warnings")
    a("")
    a("Rules frozen in `prereg_v4.md` Addendum R before any result. **Discovery** = Twelve Data GBP/USD 5-minute candles, "
      f"design {res['meta']['design'][0]} → {res['meta']['design'][1]}, check {res['meta']['check'][0]} → today (already "
      "used in Addendum Q, used here to choose). **Holdout** = Oanda GBP/USD 5-minute candles "
      f"{res['meta']['holdout'][0]} → {res['meta']['holdout'][1]}, never looked at before, run **once** after the "
      "choices were fixed. Cost 0.9 pip a trade (Pepperstone Razor), stress 1.5 pip. Mean R = average result per trade "
      "in units of the stop distance, after cost. t = how far the result is from chance (≥ 2 needed in discovery, ≥ 2.6 "
      "in the holdout).")
    a("")
    sig = [k for k, v in dec.items() if v == "SIGNAL"]
    a("## Verdict")
    a("")
    if sig:
        a("**Passed both discovery and the untouched holdout:** " + "; ".join(sig) + ".")
    else:
        a("**Nothing passed both tests.** No family's chosen version made money in both discovery periods *and* in the "
          "untouched 2010–2020 data at the frozen thresholds, so the Signals script keeps practice marks only.")
    dp = [f"{fam} · {nm}" for fam, names in chosen.items() for nm in names if disc[fam][nm]["disc_pass"]]
    hp = [f"{fam} · {nm}" for fam, names in chosen.items() for nm in names if hold[fam][nm]["pass"]]
    a("")
    a(f"Passed discovery: {', '.join(dp) if dp else 'none'}. Passed the holdout: {', '.join(hp) if hp else 'none'}.")
    a("")
    a("## Discovery (2020–2026): every variant")
    a("")
    a("| family | variant | design trades | design mean R | check trades | check mean R | check t | mean R at 1.5 pip | "
      "passes | chosen |")
    a("|---|---|---|---|---|---|---|---|---|---|")
    for fam, rows in disc.items():
        for nm, r in rows.items():
            t = r["random"]["check"]["t"] if "random" in r else r["t_zero"]["check"]
            tl = " (vs random)" if "random" in r else " (vs 0)"
            a(f"| {fam} | {nm} | {r['design'].get('n', 0):,} | {_r(r['design'].get('meanR'))} | {r['check'].get('n', 0):,} | "
              f"{_r(r['check'].get('meanR'))} | {_t(t)}{tl} | {_r(r['disc_cost_hi'].get('meanR'))} | "
              f"{'yes' if r['disc_pass'] else 'no'} | {'◀' if nm in chosen.get(fam, []) else ''} |")
    a("")
    hd = res["hour_drift"]
    hh = res.get("hour_drift_holdout", {})
    a("### R6 hour drift (mean pips from the hour's open to its close, t in brackets)")
    a("")
    a("| NY hour | design | check | holdout 2010–2020 |")
    a("|---|---|---|---|")
    for H in range(24):
        k = str(H)
        row = [hd[p][k] for p in DISC] + ([hh[k]] if k in hh else [])
        a(f"| {H:02d}:00 | " + " | ".join(f"{x['mean']:+.2f} ({x['t']:+.1f})" for x in row) + " |")
    a("")
    a(f"Hours that qualified (|t| ≥ 2.5 in both discovery periods, same sign): "
      f"{', '.join(f'{int(H):02d}:00' for H in res['R6_hours']) if res['R6_hours'] else 'none'}.")
    a("")
    a("## Holdout (Oanda 2010-01-01 → 2020-03-18, run once): the chosen version of each family")
    a("")
    a("| family | variant | trades | win % | mean R [95 % range] | t vs 0 | mean R at 1.5 pip | years > 0 (of 10) | "
      "holdout | decision |")
    a("|---|---|---|---|---|---|---|---|---|---|")
    for fam, names in chosen.items():
        for nm in names:
            h = hold[fam][nm]
            s_ = h["all"]
            rng = f"{_r(s_.get('meanR'))} [{_r(s_.get('lo'), 2)}, {_r(s_.get('hi'), 2)}]" if s_.get("n") else "–"
            a(f"| {fam} | {nm} | {s_.get('n', 0):,} | {100 * s_.get('win', 0):.0f} | {rng} | {_t(h['t_zero'])} | "
              f"{_r(h['cost_hi'].get('meanR'))} | {h['years_pos']} | {'pass' if h['pass'] else 'fail'} | "
              f"{dec[f'{fam} · {nm}']} |")
    a("")
    a("### Holdout by year (mean R of the chosen versions)")
    a("")
    yrs = list(range(2010, 2021))
    a("| family · variant | " + " | ".join(str(y) for y in yrs) + " |")
    a("|---|" + "---|" * len(yrs))
    for fam, names in chosen.items():
        for nm in names:
            y = hold[fam][nm]["years"]
            a(f"| {fam} · {nm} | " + " | ".join(_r(y.get(str(k), {}).get("meanR"), 2) for k in yrs) + " |")
    a("")
    a("### Info only: Addendum Q's setups on the holdout")
    a("")
    a("| setup | trades | win % | mean R | t vs 0 | years > 0 |")
    a("|---|---|---|---|---|---|")
    for k, h in res["holdout_info"].items():
        if k.startswith("S7"):
            for nm, v in h.items():
                s_ = v["all"]
                a(f"| S7 {nm} | {s_.get('n', 0):,} | {100 * s_.get('win', 0):.0f} | {_r(s_.get('meanR'))} | "
                  f"{_t(v.get('random_t'))} (vs random) | – |")
            continue
        s_ = h["all"]
        a(f"| {k} | {s_.get('n', 0):,} | {100 * s_.get('win', 0):.0f} | {_r(s_.get('meanR'))} | {_t(h['t_zero'])} | "
          f"{h['years_pos']} |")
    a("")
    a("## Close-the-trade warnings (all scalp and day-trade trades pooled)")
    a("")
    a("For trades where the warning fired before the normal exit: the average result of closing at that candle minus "
      "the average of holding (positive = closing was better), and how many of those trades still reached the target. "
      "CLOSE NOW needs ≥ +0.05 R in design, check and holdout.")
    a("")
    a("| warning | period | warned trades | close at warning (R) | hold (R) | close − hold | still hit target | result |")
    a("|---|---|---|---|---|---|---|---|")
    for wn, w in res["warnings"].items():
        for p in ("design", "check", "holdout"):
            x = w.get(p)
            if not x:
                continue
            a(f"| {wn} | {p} | {x['n']:,} | {_r(x['close_R'], 2)} | {_r(x['hold_R'], 2)} | {_r(x['close_minus_hold'])} | "
              f"{100 * x['tp_after']:.0f} % | {'CLOSE NOW' if w['close_now'] else 'WATCH'} |")
    a("")
    if res.get("money"):
        a("## Money check for the passing setups (0.04 lot unless stated)")
        a("")
        a("| setup | period | trades a day | $ a day | $ a London + NY hour | lot for $5 an hour | worst drawdown at that lot |")
        a("|---|---|---|---|---|---|---|")
        for k, mm in res["money"].items():
            for p, x in mm.items():
                a(f"| {k} | {p} | {x['per_day']:.2f} | {x['usd_day']:+.2f} | {x['usd_hour']:+.3f} | "
                  f"{('%.2f' % x['lot_for_5']) if x['lot_for_5'] else '–'} | "
                  f"{('$%.0f' % x['dd_usd_at_lot']) if x['dd_usd_at_lot'] else '–'} |")
        a("")
    open(path, "w").write("\n".join(L) + "\n")


if __name__ == "__main__":
    main(sys.argv[1:])
