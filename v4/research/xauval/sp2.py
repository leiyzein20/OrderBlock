"""SP2 sniper pullback engine (prereg_v4.md Addenda O and P).

SP2's rules (another session's rulebook, `XAUUSD_sniper_pullback_strategy_SP2.md`) coded from its text: liquidity
pool (confirmed swing low) -> sweep -> reclaim -> BOS (close above the lower high) -> higher low -> trigger (close
above the highest high since the BOS). Long logic is coded once; shorts run on the price-mirrored series.

Frames are dicts of numpy arrays. Times: `t` = bar open (UTC, int64 ns); `msince` = minutes from 18:00 New York to
the bar's open; the gold day rolls at 17:00 New York."""
from __future__ import annotations

import math

import numpy as np
import pandas as pd
from numba import njit

NY = "America/New_York"
PROFILES = {
    15: dict(k=2, pool_age=32, reclaim=2, bos_n=16, hl_n=24, pb_look=32, stall=8),
    5: dict(k=3, pool_age=48, reclaim=3, bos_n=24, hl_n=48, pb_look=48, stall=24),
    1: dict(k=3, pool_age=48, reclaim=3, bos_n=24, hl_n=48, pb_look=48, stall=24),
}
ERAS = [(2004, 2007), (2008, 2011), (2012, 2015), (2016, 2019), (2020, 2023), (2024, 2026)]
DESIGN, CHECK = (2008, 2016), (2017, 2026)

# setup record columns
(C_I0, C_L, C_X, C_LH, C_ATR, C_RV, C_RECL, C_BOS, C_G2, C_G4, C_SEC, C_RES, C_TRIG, C_HL, C_END, C_WHY, C_E0,
 C_E0STOP, C_CONS, C_HLCONF, C_X0, C_NHL, C_POOLPB, C_HLBAR) = range(24)
NF = 24
WHY = {0: "running", 1: "breakdown", 2: "no reclaim", 3: "no BOS", 4: "failed BOS", 5: "expired", 6: "trigger",
       7: "day end"}


# ── data ────────────────────────────────────────────────────────────────────────────────────────────────────────
def frame_from_df(df: pd.DataFrame, tf: int) -> dict:
    """df: UTC-indexed open/high/low/close[/volume]. Returns the frame dict with clocks."""
    idx = df.index
    ny = idx.tz_convert(NY)
    ny_min = (ny.hour * 60 + ny.minute).to_numpy()
    gd = (ny + pd.Timedelta(hours=7)).normalize().tz_localize(None)
    gday = gd.to_numpy().astype("datetime64[D]")
    gidx = np.r_[0, np.cumsum(gday[1:] != gday[:-1])].astype(np.int64)
    last = np.r_[gidx[1:] != gidx[:-1], True]
    f = dict(tf=tf, t=idx.as_unit("ns").asi8.copy(), o=df["open"].to_numpy(float), h=df["high"].to_numpy(float),
             l=df["low"].to_numpy(float), c=df["close"].to_numpy(float),
             v=df["volume"].to_numpy(float) if "volume" in df else np.full(len(df), np.nan),
             ny_min=ny_min.astype(np.int64), msince=((ny_min - 1080) % 1440).astype(np.int64), gday=gday,
             gidx=gidx, last=last, year=pd.DatetimeIndex(gd).year.to_numpy())
    f["ny_dow"] = ny.dayofweek.to_numpy()
    return f


def load(path: str, tf: int, start=None, end=None) -> dict:
    df = pd.read_csv(path)
    df.index = pd.to_datetime(df.pop("time_utc"), utc=True)
    df = df[~df.index.duplicated(keep="last")].sort_index()
    if start is not None:
        df = df[df.index >= pd.Timestamp(start, tz="UTC")]
    if end is not None:
        df = df[df.index < pd.Timestamp(end, tz="UTC")]
    return frame_from_df(df, tf)


def resample_m5_to_m15(df5: pd.DataFrame) -> pd.DataFrame:
    """Complete groups of three 5-minute bars -> 15-minute bars (times aligned to the quarter hour)."""
    g = df5.index.floor("15min")
    agg = df5.groupby(g).agg(open=("open", "first"), high=("high", "max"), low=("low", "min"),
                             close=("close", "last"), n=("close", "size"))
    if "volume" in df5:
        agg["volume"] = df5.groupby(g)["volume"].sum()
    return agg[agg["n"] == 3].drop(columns="n")


# ── indicators ──────────────────────────────────────────────────────────────────────────────────────────────────
def ema(x, n):
    return pd.Series(x).ewm(span=n, adjust=False).mean().to_numpy()


def rma(x, n):
    return pd.Series(x).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()


def atr(f, n=14):
    h, l, c = f["h"], f["l"], f["c"]
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    return rma(tr, n)


def rsi(c, n=14):
    d = np.diff(c, prepend=c[0])
    up, dn = rma(np.maximum(d, 0), n), rma(np.maximum(-d, 0), n)
    return np.where(dn == 0, 100.0, 100 - 100 / (1 + up / np.where(dn == 0, 1, dn)))


def adx(f, n=14):
    h, l, c = f["h"], f["l"], f["c"]
    up, dn = np.diff(h, prepend=h[0]), -np.diff(l, prepend=l[0])
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    pc = np.r_[c[0], c[:-1]]
    tr = rma(np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc))), n)
    pdi, mdi = 100 * rma(pdm, n) / tr, 100 * rma(mdm, n) / tr
    dx = 100 * np.abs(pdi - mdi) / np.where(pdi + mdi == 0, 1, pdi + mdi)
    return rma(dx, n)


def chop(f, n=14):
    h, l, c = f["h"], f["l"], f["c"]
    pc = np.r_[c[0], c[:-1]]
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    s = pd.Series(tr).rolling(n).sum().to_numpy()
    rng = pd.Series(h).rolling(n).max().to_numpy() - pd.Series(l).rolling(n).min().to_numpy()
    return 100 * np.log10(s / np.where(rng > 0, rng, np.nan)) / math.log10(n)


def gold_day_start_utc(gday: np.ndarray) -> np.ndarray:
    """18:00 New York on the evening before each gold day, as UTC int64 ns."""
    u = np.unique(gday)
    loc = pd.DatetimeIndex(u.astype("datetime64[ns]")) - pd.Timedelta(days=1) + pd.Timedelta(hours=18)
    utc = loc.tz_localize(NY, ambiguous=True, nonexistent="shift_forward").tz_convert("UTC").as_unit("ns").asi8
    return utc[np.searchsorted(u, gday)]


def htf_state(f: dict, base: dict, block: int, fast=20, slow=50):
    """Closed-candle EMA state of a higher timeframe built from `base` (block minutes from 18:00 New York; 1440 =
    gold day). Returns (bull, bear) aligned to f's bars: the HTF candle is seen once its nominal end <= bar close."""
    key_day = base["gidx"]
    blk = base["msince"] // block
    df = pd.DataFrame({"d": key_day, "b": blk, "c": base["c"], "g": base["gday"].astype("datetime64[ns]")})
    grp = df.groupby(["d", "b"], sort=True)
    cl = grp["c"].last().to_numpy()
    g = grp["g"].first().to_numpy().astype("datetime64[D]")
    b = grp["b"].first().to_numpy()
    start = gold_day_start_utc(g)
    end = start + np.minimum((b + 1) * block, 1380).astype(np.int64) * 60_000_000_000
    e1, e2 = ema(cl, fast), ema(cl, slow)
    bull = (cl > e2) & (e1 > e2)
    bear = (cl < e2) & (e1 < e2)
    order = np.argsort(end, kind="stable")
    end, bull, bear = end[order], bull[order], bear[order]
    ce = f["t"] + f["tf"] * 60_000_000_000
    j = np.searchsorted(end, ce, side="right") - 1
    ok = j >= 0
    jb = np.where(ok, j, 0)
    return np.where(ok, bull[jb], False), np.where(ok, bear[jb], False)


def rel_volume(f: dict, days=20, need=10, avg=6, need_avg=3):
    """RV = volume / median volume of the same slot over the previous `days` gold days (>= `need` present);
    rv6 = mean of the non-missing RV values among the last `avg` bars (>= `need_avg`)."""
    v = f["v"]
    n = len(v)
    if not np.isfinite(v).any():
        return np.full(n, np.nan), np.full(n, np.nan)
    slot = (f["msince"] // f["tf"]).astype(np.int64)
    ns = int(slot.max()) + 1
    nd = int(f["gidx"].max()) + 1
    M = np.full((nd, ns), np.nan)
    M[f["gidx"], slot] = v
    med = np.full((nd, ns), np.nan)
    for d0 in range(0, nd, 256):
        d1 = min(nd, d0 + 256)
        lo = max(0, d0 - days)
        W = M[lo:d1]
        for d in range(d0, d1):
            a = W[max(0, d - days) - lo:d - lo]
            if len(a) == 0:
                continue
            cnt = np.isfinite(a).sum(axis=0)
            with np.errstate(all="ignore"), __import__("warnings").catch_warnings():
                __import__("warnings").simplefilter("ignore")
                m = np.nanmedian(np.where(np.isfinite(a), a, np.nan), axis=0) if cnt.max() > 0 else np.full(ns, np.nan)
            med[d] = np.where(cnt >= need, m, np.nan)
    base = med[f["gidx"], slot]
    rv = np.where(base > 0, v / np.where(base > 0, base, 1), np.nan)
    s = pd.Series(rv)
    cnt = s.notna().astype(float).rolling(avg, min_periods=1).sum()
    mean = s.rolling(avg, min_periods=1).mean()
    rv6 = np.where(cnt >= need_avg, mean, np.nan)
    return rv, rv6


def session_vwap(f: dict):
    hlc3 = (f["h"] + f["l"] + f["c"]) / 3
    v = np.nan_to_num(f["v"], nan=0.0)
    pv = pd.Series(hlc3 * v).groupby(f["gidx"]).cumsum().to_numpy()
    vv = pd.Series(v).groupby(f["gidx"]).cumsum().to_numpy()
    return np.where(vv > 0, pv / np.where(vv > 0, vv, 1), np.nan)


def prior_day_profile(f: dict, row_frac=0.0003, va=0.70):
    """Prior gold day's tick-volume profile -> (POC, VAH, VAL) for every bar of the next gold day."""
    n = len(f["c"])
    poc, vah, val = np.full(n, np.nan), np.full(n, np.nan), np.full(n, np.nan)
    gi = f["gidx"]
    bounds = np.r_[0, np.nonzero(np.diff(gi))[0] + 1, n]
    prev = None
    for a, b in zip(bounds[:-1], bounds[1:]):
        if prev is not None:
            poc[a:b], vah[a:b], val[a:b] = prev
        h, l, v = f["h"][a:b], f["l"][a:b], np.nan_to_num(f["v"][a:b])
        hi, lo = h.max(), l.min()
        step = row_frac * hi
        if step <= 0 or v.sum() <= 0:
            prev = None
            continue
        nr = int((hi - lo) / step) + 1
        prof = np.zeros(nr)
        r0 = ((l - lo) / step).astype(int)
        r1 = ((h - lo) / step).astype(int)
        for x0, x1, vol in zip(r0, r1, v):
            prof[x0:x1 + 1] += vol / (x1 - x0 + 1)
        p = int(prof.argmax())
        tot, acc, i, j = prof.sum(), prof[p], p, p
        while acc < va * tot and (i > 0 or j < nr - 1):
            dn = prof[i - 1] if i > 0 else -1
            up = prof[j + 1] if j < nr - 1 else -1
            if up >= dn:
                j += 1
                acc += prof[j]
            else:
                i -= 1
                acc += prof[i]
        prev = (lo + (p + 0.5) * step, lo + (j + 1) * step, lo + i * step)
    return poc, vah, val


def prepare(f: dict, base_htf: dict | None = None) -> dict:
    """All indicator arrays SP2 and Addendum P need."""
    base = base_htf if base_htf is not None else f
    f["atr"] = atr(f)
    f["e9"], f["e21"], f["e50"] = ema(f["c"], 9), ema(f["c"], 21), ema(f["c"], 50)
    for nm, blk in (("h1", 60), ("h2", 120), ("h3", 180), ("h4", 240), ("d1", 1440)):
        f[nm + "_bull"], f[nm + "_bear"] = htf_state(f, base, blk)
    f["rv"], f["rv6"] = rel_volume(f)
    return f


def prepare_extra(f: dict) -> dict:
    c = f["c"]
    f["rsi"] = rsi(c)
    m = ema(c, 12) - ema(c, 26)
    f["macd_hist"] = m - ema(m, 9)
    s = pd.Series(c)
    mid, sd = s.rolling(20).mean().to_numpy(), s.rolling(20).std(ddof=0).to_numpy()
    f["bb_up"], f["bb_lo"] = mid + 2 * sd, mid - 2 * sd
    bw = (f["bb_up"] - f["bb_lo"]) / mid
    f["bb_sq"] = (bw <= pd.Series(bw).rolling(100).quantile(0.2).to_numpy())
    f["adx"] = adx(f)
    f["chop"] = chop(f)
    f["vwap"] = session_vwap(f)
    f["vma20"] = pd.Series(f["v"]).rolling(20).mean().shift(1).to_numpy()
    f["poc"], f["vah"], f["val"] = prior_day_profile(f)
    # prior gold day's low / high and the Asia-session (18:00-02:00 New York) low / high of the current gold day
    gi = f["gidx"]
    dl = pd.Series(f["l"]).groupby(gi).min()
    dh = pd.Series(f["h"]).groupby(gi).max()
    f["pdl"] = dl.shift(1).reindex(gi).to_numpy()
    f["pdh"] = dh.shift(1).reindex(gi).to_numpy()
    asia = f["msince"] < 480
    al = pd.Series(np.where(asia, f["l"], np.inf)).groupby(gi).cummin().to_numpy()
    ah = pd.Series(np.where(asia, f["h"], -np.inf)).groupby(gi).cummax().to_numpy()
    f["asia_lo"], f["asia_hi"] = np.where(np.isfinite(al), al, np.nan), np.where(np.isfinite(ah), ah, np.nan)
    return f


# ── the state machine (one side; long logic on possibly mirrored prices) ────────────────────────────────────────
@njit(cache=True)
def pivots(h, l, k):
    n = len(h)
    phv = np.full(n, np.nan)
    plv = np.full(n, np.nan)
    plb = np.full(n, -1, np.int64)
    for t in range(2 * k, n):
        p = t - k
        ok = True
        for j in range(1, k + 1):
            if not (h[p] > h[p - j]) or not (h[p] >= h[p + j]):
                ok = False
                break
        if ok:
            phv[t] = h[p]
        ok = True
        for j in range(1, k + 1):
            if not (l[p] < l[p - j]) or not (l[p] <= l[p + j]):
                ok = False
                break
        if ok:
            plv[t] = l[p]
            plb[t] = p
    return phv, plv, plb


@njit(cache=True)
def run_side(o, h, l, c, at, e9, e21, e50, g1, g2, rv6, gidx, phv, plv, plb, pool_age, reclaim_n, bos_n, hl_n):
    n = len(c)
    cap = n // 3 + 1000
    rec = np.full((cap, 24), np.nan)
    nr = 0
    plev = np.empty(512)
    pbar = np.empty(512, np.int64)
    npool = 0
    lastPH = np.nan
    state = 0
    cur = -1
    i0 = -1
    L = X = LH = atr0 = HH = HL = 0.0
    down = 0
    recl = -1
    bos = -1
    hlconf = -1
    for t in range(n):
        # 1 day reset
        if t > 0 and gidx[t] != gidx[t - 1] and state != 0:
            rec[cur, 14] = t - 1
            rec[cur, 15] = 7
            rec[cur, 2] = X
            state = 0
        # 2 pivots
        if not np.isnan(phv[t]):
            lastPH = phv[t]
        if not np.isnan(plv[t]):
            if npool >= 512:
                for q in range(1, npool):
                    plev[q - 1] = plev[q]
                    pbar[q - 1] = pbar[q]
                npool -= 1
            plev[npool] = plv[t]
            pbar[npool] = plb[t]
            npool += 1
        # 3 pools: ageing and consumption
        swept = np.nan
        spb = -1
        m = 0
        for q in range(npool):
            if t - pbar[q] > pool_age:
                continue
            if l[t] < plev[q]:
                if np.isnan(swept) or plev[q] < swept:
                    swept = plev[q]
                    spb = pbar[q]
                continue
            plev[m] = plev[q]
            pbar[m] = pbar[q]
            m += 1
        npool = m
        # 4 IDLE -> SWEPT
        if state == 0 and not np.isnan(swept) and g1[t] and not np.isnan(lastPH) and lastPH > c[t]:
            if nr >= cap:
                break
            state = 1
            cur = nr
            nr += 1
            i0 = t
            L = swept
            X = l[t]
            LH = lastPH
            atr0 = at[t]
            down = 0
            recl = -1
            bos = -1
            hlconf = -1
            rec[cur, 0] = t
            rec[cur, 1] = L
            rec[cur, 3] = LH
            rec[cur, 4] = atr0
            rec[cur, 5] = rv6[t]
            rec[cur, 6] = -1
            rec[cur, 7] = -1
            rec[cur, 10] = 0
            rec[cur, 11] = 0
            rec[cur, 12] = -1
            rec[cur, 16] = -1
            rec[cur, 18] = 0
            rec[cur, 20] = l[t]
            rec[cur, 21] = 0
            rec[cur, 22] = spb
            rec[cur, 15] = 0
        # 5 SWEPT / RECLAIMED
        if state == 1 or state == 2:
            if l[t] < X:
                X = l[t]
                if state == 2:
                    rec[cur, 10] = 1
            # E0 (first bullish candle after the sweep above the previous high and above L, before any BOS)
            if t > i0 and rec[cur, 16] < 0 and c[t] > o[t] and c[t] > h[t - 1] and c[t] > L:
                rec[cur, 16] = t
                rec[cur, 17] = X - 0.25 * atr0
            if c[t] < L - 0.3 * atr0:
                down += 1
            else:
                down = 0
            if down >= 2:
                rec[cur, 14] = t
                rec[cur, 15] = 1
                rec[cur, 2] = X
                state = 0
            else:
                if state == 1:
                    if c[t] > L:
                        state = 2
                        recl = t
                        rec[cur, 6] = t
                    elif t - i0 >= reclaim_n:
                        rec[cur, 14] = t
                        rec[cur, 15] = 2
                        rec[cur, 2] = X
                        state = 0
                if state == 2:
                    if c[t] > LH:
                        state = 3
                        bos = t
                        HH = h[t]
                        rec[cur, 7] = t
                        rec[cur, 8] = 1.0 if g2[t] else 0.0
                        rec[cur, 9] = 1.0 if (e9[t] > e21[t] and e21[t] > e50[t]) else 0.0
                        rec[cur, 2] = X
                    elif t - i0 > bos_n:
                        rec[cur, 14] = t
                        rec[cur, 15] = 3
                        rec[cur, 2] = X
                        state = 0
        # consolidation after the reclaim (>= 4 candles whose combined range <= 1 ATR)
        if state >= 2 and recl >= 0 and t - 3 >= recl:
            hh = h[t]
            ll = l[t]
            for j in range(1, 4):
                if h[t - j] > hh:
                    hh = h[t - j]
                if l[t - j] < ll:
                    ll = l[t - j]
            if hh - ll <= atr0:
                rec[cur, 18] = 1
        # 6 BOS / HL_FORMED
        if state == 3 or state == 4:
            if c[t] < X:
                rec[cur, 14] = t
                rec[cur, 15] = 4
                state = 0
            elif t - bos > hl_n:
                rec[cur, 14] = t
                rec[cur, 15] = 5
                state = 0
            else:
                trig = False
                if state == 4:
                    if l[t] < HL:
                        state = 3
                        rec[cur, 11] += 1
                    elif c[t] > HH and t > hlconf:
                        trig = True
                if trig:
                    rec[cur, 12] = t
                    rec[cur, 13] = HL
                    rec[cur, 19] = hlconf
                    rec[cur, 14] = t
                    rec[cur, 15] = 6
                    state = 0
                else:
                    if state == 3 and not np.isnan(plv[t]) and plb[t] > bos and plv[t] > X:
                        state = 4
                        HL = plv[t]
                        hlconf = t
                        rec[cur, 21] += 1
                        rec[cur, 23] = plb[t]
                    if HH < h[t]:
                        HH = h[t]
    return rec[:nr]


def side_arrays(f: dict, side: int, g1="h1", g2="h4"):
    """Prices and states for one side; side -1 = mirrored (shorts)."""
    if side == 1:
        return dict(o=f["o"], h=f["h"], l=f["l"], c=f["c"], e9=f["e9"], e21=f["e21"], e50=f["e50"],
                    g1=f[g1 + "_bull"], g2=f[g2 + "_bull"], d1=f["d1_bull"], h1=f["h1_bull"])
    return dict(o=-f["o"], h=-f["l"], l=-f["h"], c=-f["c"], e9=-f["e9"], e21=-f["e21"], e50=-f["e50"],
                g1=f[g1 + "_bear"], g2=f[g2 + "_bear"], d1=f["d1_bear"], h1=f["h1_bear"])


def setups(f: dict, side: int, prm: dict, g1="h1", g2="h4") -> tuple:
    s = side_arrays(f, side, g1, g2)
    phv, plv, plb = pivots(s["h"], s["l"], prm["k"])
    rec = run_side(s["o"], s["h"], s["l"], s["c"], f["atr"], s["e9"], s["e21"], s["e50"], s["g1"], s["g2"],
                   f["rv6"], f["gidx"], phv, plv, plb, prm["pool_age"], prm["reclaim"], prm["bos_n"], prm["hl_n"])
    return rec, s, (phv, plv, plb)


# ── trades ─────────────────────────────────────────────────────────────────────────────────────────────────────
# exit modes
M_HOLD, M_BE15, M_HALF1, M_REVLVL, M_CHOCH, M_HLB, M_H1FLIP, M_GAVE, M_RSI40, M_STALL, M_LATE, M_SLEEP, M_T10, \
    M_H8, M_NEWS, M_REVCLOSE = range(16)


@njit(cache=True)
def sim(mode, t0, E, SL, TP, X, HL, h, l, c, last, msc, g1, rsi_s, plv, news, stall_n, tf):
    """One long trade on (possibly mirrored) prices from the candle after t0. Returns (R gross, exit bar, why,
    reached target). why: 0 stop, 1 target, 2 day end, 3 rule exit. msc = minutes from 18:00 NY to bar close."""
    R = E - SL
    n = len(c)
    stop = SL
    half = False
    gave = False
    hi = -1e18
    hib = t0
    choch = np.nan
    if last[t0]:
        return 0.0, t0, 2, False
    t = t0 + 1
    while t < n:
        if l[t] <= stop:
            px = stop
            r = (px - E) / R
            if half:
                r = 0.5 * 1.0 + 0.5 * r
            return r, t, 0, False
        if h[t] >= TP:
            r = (TP - E) / R
            if half:
                r = 0.5 + 0.5 * r
            return r, t, 1, True
        if mode == M_HALF1 and not half and h[t] >= E + R:
            half = True
        if mode == M_REVLVL and l[t] <= X + 0.25 * R:
            px = X + 0.25 * R
            return (px - E) / R, t, 3, False
        exitnow = False
        if mode == M_REVCLOSE and l[t] <= X + 0.25 * R:
            exitnow = True
        elif mode == M_CHOCH:
            if not np.isnan(choch) and c[t] < choch:
                exitnow = True
            if np.isnan(choch) and not np.isnan(plv[t]):
                choch = plv[t]
        elif mode == M_HLB and c[t] < HL:
            exitnow = True
        elif mode == M_H1FLIP and not g1[t]:
            exitnow = True
        elif mode == M_GAVE:
            if h[t] >= E + R:
                gave = True
            if gave and c[t] <= E + 0.2 * R:
                exitnow = True
        elif mode == M_RSI40 and rsi_s[t] < 40:
            exitnow = True
        elif mode == M_STALL:
            if h[t] > hi:
                hi = h[t]
                hib = t
            if t - hib >= stall_n:
                exitnow = True
        elif mode == M_LATE and msc[t] >= 1320 and (TP - c[t]) > R:
            exitnow = True
        elif mode == M_SLEEP and msc[t] >= 1080 and msc[t0] < 1080:
            exitnow = True
        elif mode == M_T10 and msc[t] >= 960 and msc[t0] < 960:
            exitnow = True
        elif mode == M_H8 and (t - t0) * tf >= 480:
            exitnow = True
        elif mode == M_NEWS and news[t]:
            exitnow = True
        if exitnow or last[t]:
            r = (c[t] - E) / R
            if half:
                r = 0.5 + 0.5 * r
            return r, t, 3 if exitnow else 2, False
        if mode == M_BE15 and h[t] >= E + 1.5 * R:
            stop = max(stop, E)
        t += 1
    return (c[n - 1] - E) / R, n - 1, 2, False


@njit(cache=True)
def sim_many(mode, t0s, Es, SLs, TPs, Xs, HLs, h, l, c, last, msc, g1, rsi_s, plv, news, stall_n, tf):
    m = len(t0s)
    r = np.empty(m)
    xb = np.empty(m, np.int64)
    why = np.empty(m, np.int64)
    tp = np.empty(m, np.bool_)
    for i in range(m):
        a, b, w, z = sim(mode, t0s[i], Es[i], SLs[i], TPs[i], Xs[i], HLs[i], h, l, c, last, msc, g1, rsi_s, plv,
                         news, stall_n, tf)
        r[i] = a
        xb[i] = b
        why[i] = w
        tp[i] = z
    return r, xb, why, tp


def one_at_a_time(t0, xb):
    """Greedy: accept an entry only if the previous accepted trade (same side, same model) exited before it."""
    order = np.argsort(t0, kind="stable")
    keep = np.zeros(len(t0), bool)
    busy = -1
    for i in order:
        if t0[i] > busy:
            keep[i] = True
            busy = xb[i]
    return keep


# ── statistics ─────────────────────────────────────────────────────────────────────────────────────────────────
def stats(r, years=None, weeks=None, stop_usd=None):
    r = np.asarray(r, float)
    n = len(r)
    if n == 0:
        return {"n": 0}
    m = r.mean()
    sd = r.std(ddof=1) if n > 1 else float("nan")
    se = sd / math.sqrt(n) if n > 1 else float("nan")
    eq = np.cumsum(r)
    dd = float((np.maximum.accumulate(np.r_[0.0, eq]) - np.r_[0.0, eq]).max())
    streak = cur = 0
    for x in r:
        cur = cur + 1 if x < 0 else 0
        streak = max(streak, cur)
    wins, losses = r[r > 0].sum(), -r[r < 0].sum()
    out = {"n": n, "win": float((r > 0).mean()), "meanR": float(m), "lo": float(m - 1.96 * se),
           "hi": float(m + 1.96 * se), "t": float(m / se) if se and se > 0 else float("nan"),
           "pf": float(wins / losses) if losses > 0 else float("inf"), "totR": float(r.sum()), "dd": dd,
           "streak": int(streak)}
    if weeks:
        out["per_week"] = n / weeks
    if stop_usd is not None and len(stop_usd):
        out["stop_med"] = float(np.median(stop_usd))
    if years is not None:
        out["eras"] = {}
        for a, b in ERAS:
            sel = (years >= a) & (years <= b)
            out["eras"][f"{a}-{b}"] = (float(r[sel].mean()) if sel.any() else float("nan"), int(sel.sum()))
        out["eras_pos"] = sum(1 for v in out["eras"].values() if v[1] > 0 and v[0] > 0)
        out["eras_n"] = sum(1 for v in out["eras"].values() if v[1] > 0)
    return out
