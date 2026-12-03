"""Evidence-based candidate families C1, C2, C3, C5, C6, C8 (research report 'Intraday gold strategy evidence';
rules frozen in prereg_v4.md). Each function returns completed trades (dicts) for one cost level `s` (spread $).

Fill rules (unified v4 §11.1): bid chart; a long fills at the ask (bid + s) and exits at the bid; a short the mirror.
Stop orders: a buy-stop at level B triggers when the ask high reaches B (fill = max(B, ask open) on a gap); a sell-stop
at S when the bid low reaches S (fill = min(S, bid open)). A candle that reaches BOTH OCO levels is skipped (the order
in which they were hit is unknown). On the fill candle only the stop is checked (conservative); targets from the next
candle. Every position is flat by 16:55 New York."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import atr, ema, htf_on_m5, resample

SPREAD = 0.30


def prep(df: pd.DataFrame, f: dict) -> dict:
    """Extra arrays: minutes since epoch, per-gold-day bar indices, the H1 ATR on M5."""
    # minutes since 1970 — computed from timedeltas, so it is right whatever unit the index is stored in (the CSV
    # loader gives microseconds; an earlier version assumed nanoseconds and every timed exit fired at the wrong time)
    f["tmin"] = ((df.index - pd.Timestamp(0, tz="UTC")) // pd.Timedelta(minutes=1)).to_numpy().astype(np.int64)
    days = {}
    for k, idx in pd.Series(np.arange(len(df)), index=df["gday"].to_numpy()).groupby(level=0):
        days[k] = idx.to_numpy()
    f["days"] = days
    f["dkeys"] = sorted(days)
    h1 = resample(df, "1h")
    f["atr_h1"] = htf_on_m5(df, h1, atr(h1, 14), 60)
    f["df"] = df
    return f


def manage(f, j0, d, entry, sl, tp, exit_at, s, check_fill_bar):
    """Run a position from candle j0. exit_at = minutes-since-epoch of the planned time exit (None = none)."""
    o, h, l, c, tm, de = f["o"], f["h"], f["l"], f["c"], f["tmin"], f["day_end"]
    n = len(c)
    for j in range(j0, n):
        first = j == j0
        if first and not check_fill_bar:
            continue
        if d == 1:
            if l[j] <= sl:
                return j, (o[j] if (not first and o[j] < sl) else sl), "SL"
            if not first and tp is not None and h[j] >= tp:
                return j, tp, "TP"
        else:
            if h[j] + s >= sl:
                return j, (o[j] + s if (not first and o[j] + s > sl) else sl), "SL"
            if not first and tp is not None and l[j] + s <= tp:
                return j, tp, "TP"
        if not first and ((exit_at is not None and tm[j] >= exit_at) or de[j]):
            return j, (c[j] if d == 1 else c[j] + s), "TIME"
    return n - 1, (c[n - 1] if d == 1 else c[n - 1] + s), "END"


def _trade(f, j0, d, entry, sl, tp_r, exit_at, s, check_fill_bar, fam, why):
    risk = abs(entry - sl)
    if risk <= 0:
        return None
    tp = None if tp_r is None else entry + d * tp_r * risk
    ej, px, why_exit = manage(f, j0, d, entry, sl, tp, exit_at, s, check_fill_bar)
    usd = d * (px - entry)
    return {"fam": fam, "i": j0, "d": d, "entry": entry, "sl": sl, "risk": risk, "tp_r": tp_r,
            "exit_dur": None if exit_at is None else int(exit_at - f["tmin"][j0]), "exit_i": ej, "exit_px": px,
            "reason": why_exit, "r": usd / risk, "usd": usd, "why": why}


def _oco(f, js, buy, sell, s):
    o, h, l = f["o"], f["h"], f["l"]
    for j in js:
        b = h[j] + s >= buy
        se = l[j] <= sell
        if b and se:
            return None
        if b:
            return j, 1, max(buy, o[j] + s)
        if se:
            return j, -1, min(sell, o[j])
    return None


def _at(f, idx, lo, hi):
    """indices of a day's bars whose New York minute is in [lo, hi)."""
    m = f["nym"][idx]
    return idx[(m >= lo) & (m < hi)]


def _exit_time(f, idx, minute):
    """Minutes-since-1970 of the day's first candle at or after New York `minute`. The gold day starts at 18:00 New
    York, so clock minutes are compared as minutes since 18:00 (an earlier version compared raw clock minutes and
    picked the 18:00 candle for any exit time before 18:00, so timed trades closed one candle after entry)."""
    m = (f["nym"][idx] - 18 * 60) % 1440
    k = idx[m >= (minute - 18 * 60) % 1440]
    return int(f["tmin"][k[0]]) if len(k) else None


def asia_brk(f, s=SPREAD, tp_r=1.0, fade=False):
    """C1: Asian range (20:00-00:00) breakout 03:00-06:00 (OCO), or its fade twin; time exit 11:30."""
    out = []
    widths = []
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    for k in f["dkeys"]:
        idx = f["days"][k]
        a = _at(f, idx, 20 * 60, 24 * 60)
        if len(a) < 30:
            continue
        H, L = h[a].max(), l[a].min()
        W = H - L
        med = np.median(widths[-20:]) if len(widths) >= 10 else np.nan
        widths.append(W)
        if np.isnan(med) or not (0.5 * med <= W <= 2.0 * med):
            continue
        win = _at(f, idx, 3 * 60, 6 * 60)
        ex = _exit_time(f, idx, 11 * 60 + 30)
        if len(win) == 0 or ex is None:
            continue
        if not fade:
            if s / (W + 2 * s) > 0.03:
                continue
            hit = _oco(f, win, H + s, L - s, s)
            if hit is None:
                continue
            j, d, fill = hit
            sl = L if d == 1 else H
            t = _trade(f, j, d, fill, sl, tp_r, ex, s, True, "ASIA_BRK" + ("" if tp_r == 1.0 else "_2R"), "Asian range break")
        else:
            t = None
            ext_hi, ext_lo = -np.inf, np.inf
            broke = 0
            for q, j in enumerate(win[:-1]):
                ext_hi, ext_lo = max(ext_hi, h[j]), min(ext_lo, l[j])
                if h[j] > H:
                    broke = 1
                if l[j] < L:
                    broke = -1 if broke == 0 else broke
                if broke != 0 and L <= c[j] <= H:
                    jn = win[q + 1]
                    d = -broke
                    entry = o[jn] + s if d == 1 else o[jn]
                    sl = (ext_lo if d == 1 else ext_hi + s) - (s if d == 1 else 0)
                    mid = (H + L) / 2
                    tp_r_f = abs(mid - entry) / abs(entry - sl) if abs(entry - sl) > 0 else None
                    if tp_r_f is None or d * (mid - entry) <= 0:
                        break
                    t = _trade(f, jn, d, entry, sl, tp_r_f, ex, s, True, "ASIA_FADE", "Asian range break failed")
                    break
        if t is not None:
            out.append(t)
    return out


def straddle(f, s=SPREAD):
    """C2: at each M30 close 03:00-12:00, OCO at close +/- EMA5(M30 range), valid one M30 bar; stop = other level;
    1R; exit 16:55; cost gate s / 2E <= 3%."""
    df = f["df"]
    m30 = resample(df, "30min")
    e5 = ema((m30["high"] - m30["low"]).to_numpy(), 5)
    m30_close = m30.index + pd.Timedelta(minutes=30)
    m5_close = df.index + pd.Timedelta(minutes=5)
    pos = np.searchsorted(m5_close.values, m30_close.values, side="left")
    out = []
    busy = -1
    nym, c = f["nym"], f["c"]
    for q in range(5, len(m30)):
        i = pos[q]
        if i >= len(c) or m5_close[i] != m30_close[q] or i <= busy:
            continue
        if not (3 * 60 <= nym[i] < 12 * 60):
            continue
        E = e5[q - 1] if np.isfinite(e5[q - 1]) else np.nan
        if not np.isfinite(E) or s / (2 * E) > 0.03:
            continue
        js = np.arange(i + 1, min(i + 7, len(c)))
        hit = _oco(f, js, c[i] + E, c[i] - E, s)
        if hit is None:
            continue
        j, d, fill = hit
        sl = c[i] - E if d == 1 else c[i] + E + s
        t = _trade(f, j, d, fill, sl, 1.0, None, s, True, "STRADDLE", "volatility straddle")
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


def volfade(f, s=SPREAD):
    """C3 (M5 variant): when HH5-LL5 >= 1.25 x its 480-bar median, limits at the Bollinger(20,2) bands valid 3 bars;
    stop 1 x ATR14 (min 3 x spread); 1R; 24-bar time stop."""
    o, h, l, c, tm = f["o"], f["h"], f["l"], f["c"], f["tmin"]
    hs, ls_, cs = pd.Series(h), pd.Series(l), pd.Series(c)
    X = (hs.rolling(5).max() - ls_.rolling(5).min()).to_numpy()
    med = pd.Series(X).rolling(480, min_periods=200).median().to_numpy()
    mid = cs.rolling(20).mean().to_numpy()
    sd = cs.rolling(20).std(ddof=0).to_numpy()
    up, dn = mid + 2 * sd, mid - 2 * sd
    out = []
    busy = -1
    for i in range(500, len(c) - 4):
        if i <= busy or not np.isfinite(med[i]) or X[i] < 1.25 * med[i] or f["day_end"][i]:
            continue
        if not (18 * 60 + 5 <= f["nym"][i] or f["nym"][i] < 16 * 60):
            continue
        a = max(f["atr"][i], 3 * s) if np.isfinite(f["atr"][i]) else None
        if a is None:
            continue
        for j in range(i + 1, i + 4):
            sell = h[j] >= up[i]
            buy = l[j] + s <= dn[i]
            if sell and buy:
                break
            if sell or buy:
                d = -1 if sell else 1
                fill = max(up[i], o[j]) if sell else min(dn[i], o[j] + s)
                sl = fill + a if d == -1 else fill - a
                t = _trade(f, j, d, fill, sl, 1.0, int(tm[j] + 24 * 5), s, True, "VOLFADE", "fade a volatility burst at the band")
                if t:
                    out.append(t)
                    busy = t["exit_i"]
                break
    return out


def fhlh(f, s=SPREAD, late=False):
    """C5: sign of the return from the previous 16:55 close to 08:50; enter at 13:00 (or 16:25), exit 30 minutes later;
    stop 1.5 x ATR14."""
    c = f["c"]
    out = []
    prev_close = np.nan
    for k in f["dkeys"]:
        idx = f["days"][k]
        p850 = _at(f, idx, 8 * 60 + 45, 8 * 60 + 50)
        ent = _at(f, idx, (16 * 60 + 20) if late else (12 * 60 + 55), (16 * 60 + 25) if late else (13 * 60))
        last = _at(f, idx, 16 * 60 + 50, 16 * 60 + 55)
        if len(p850) and len(ent) and np.isfinite(prev_close):
            r1 = c[p850[0]] - prev_close
            i = ent[0]
            if r1 != 0 and np.isfinite(f["atr"][i]):
                d = 1 if r1 > 0 else -1
                entry = c[i] + s if d == 1 else c[i]
                stop = 1.5 * f["atr"][i]
                sl = c[i] - stop if d == 1 else c[i] + stop + s
                t = _trade(f, i, d, entry, sl, None, int(f["tmin"][i] + 30), s, False, "FHLH_LATE" if late else "FHLH", "first-hour momentum")
                if t:
                    out.append(t)
        if len(last):
            prev_close = c[last[0]]
    return out


def asia_long(f, s=SPREAD):
    """C6: long at the 18:05 open, exit 03:00; disaster stop 3 x ATR14(H1)."""
    o = f["o"]
    out = []
    for k in f["dkeys"]:
        idx = f["days"][k]
        st = _at(f, idx, 18 * 60 + 5, 18 * 60 + 10)
        if not len(st):
            continue
        j = st[0]
        a = f["atr_h1"][j]
        ex = _exit_time(f, idx, 3 * 60) if len(_at(f, idx, 3 * 60, 3 * 60 + 5)) else None
        if not np.isfinite(a) or ex is None:
            continue
        entry = o[j] + s
        t = _trade(f, j, 1, entry, o[j] - 3 * a, None, ex, s, True, "ASIA_LONG", "Asian-hours drift")
        if t:
            out.append(t)
    return out


def ny60(f, s=SPREAD):
    """C8: range 08:20-09:20; OCO live 09:20-11:30; stop opposite side; 1R; exit 13:30; cost gate 3%."""
    h, l = f["h"], f["l"]
    out = []
    for k in f["dkeys"]:
        idx = f["days"][k]
        r = _at(f, idx, 8 * 60 + 20, 9 * 60 + 20)
        win = _at(f, idx, 9 * 60 + 20, 11 * 60 + 30)
        ex = _exit_time(f, idx, 13 * 60 + 30)
        if len(r) < 10 or not len(win) or ex is None:
            continue
        H, L = h[r].max(), l[r].min()
        if s / (H - L + 2 * s) > 0.03:
            continue
        hit = _oco(f, win, H + s, L - s, s)
        if hit is None:
            continue
        j, d, fill = hit
        t = _trade(f, j, d, fill, L if d == 1 else H, 1.0, ex, s, True, "NY60_BRK", "New York 60-minute range break")
        if t:
            out.append(t)
    return out


FAMILIES2 = {
    "ASIA_BRK": lambda f, s: asia_brk(f, s, 1.0),
    "ASIA_BRK_2R": lambda f, s: asia_brk(f, s, 2.0),
    "ASIA_FADE": lambda f, s: asia_brk(f, s, fade=True),
    "STRADDLE": straddle,
    "VOLFADE": volfade,
    "FHLH": fhlh,
    "FHLH_LATE": lambda f, s: fhlh(f, s, late=True),
    "ASIA_LONG": asia_long,
    "NY60_BRK": ny60,
}


def placebo(f, trades, s=SPREAD, k=20, seed=5, near_days=None):
    """Matched random entries: same clock minute on k other gold days, same side, same R, same target (in R) and the
    same planned holding time; market entry at that candle's close. near_days (Addendum N): draw only from the gold
    days within that many gold days before / after the trade's day."""
    rng = np.random.default_rng(seed)
    c = f["c"]
    by_min = {}
    nym = f["nym"]
    for i in range(len(c) - 300):
        by_min.setdefault(int(nym[i]), []).append(i)
    if near_days is not None:
        dk = np.array([np.datetime64(pd.Timestamp(k_), "ns") for k_ in f["dkeys"]])
        dn = np.searchsorted(dk, np.asarray(f["gday"]).astype("datetime64[ns]"))   # gold-day number of each bar
    rs = []
    for t in trades:
        pool = by_min.get(int(nym[t["i"]]), [])
        if near_days is not None and len(pool):
            pa = np.asarray(pool)
            dp = dn[pa]                                  # non-decreasing: pool is in bar order
            me = dn[t["i"]]
            pool = pa[np.searchsorted(dp, me - near_days, "left"):np.searchsorted(dp, me + near_days, "right")]
        if len(pool) < 5:
            continue
        for j in rng.choice(pool, size=k):
            if f["gday"][j] == f["gday"][t["i"]]:
                continue
            d = t["d"]
            entry = c[j] + s if d == 1 else c[j]
            sl = entry - d * t["risk"]
            tp = None if t["tp_r"] is None else entry + d * t["tp_r"] * t["risk"]
            ex = None if t["exit_dur"] is None else int(f["tmin"][j] + t["exit_dur"])
            ej, px, _ = manage(f, j, d, entry, sl, tp, ex, s, False)
            rs.append(d * (px - entry) / t["risk"])
    return np.array(rs)


def mirror(f, trades, s=SPREAD):
    """The same entries traded the other way (market at the entry candle's close, same R, target and time)."""
    c = f["c"]
    rs = []
    for t in trades:
        j, d = t["i"], -t["d"]
        entry = c[j] + s if d == 1 else c[j]
        sl = entry - d * t["risk"]
        tp = None if t["tp_r"] is None else entry + d * t["tp_r"] * t["risk"]
        ex = None if t["exit_dur"] is None else int(f["tmin"][j] + t["exit_dur"])
        ej, px, _ = manage(f, j, d, entry, sl, tp, ex, s, False)
        rs.append(d * (px - entry) / t["risk"])
    return np.array(rs)
