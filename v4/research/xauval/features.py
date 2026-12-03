"""Shared features for every setup family: sessions, levels, swings, trend, volatility regime.

Everything here is computed WITHOUT look-ahead: a value at bar i uses bars <= i only (swing points are known only
after their right-hand bars have closed; higher-timeframe values only after the HTF candle closed)."""
from __future__ import annotations

import numpy as np
import pandas as pd

from .data import atr, ema, htf_on_m5, in_window, resample

# New York minutes of the windows (unified v4 §3, TIME-)
ASIA = (20 * 60, 24 * 60)          # Asian range 20:00-00:00 NY
LDN_KZ = (2 * 60, 5 * 60)          # London killzone 02:00-05:00 NY
NY_KZ = (7 * 60, 10 * 60)          # NY AM killzone 07:00-10:00 NY
DAY_END = 16 * 60 + 55             # positions closed at 16:55 NY


def pivots(h: np.ndarray, l: np.ndarray, n: int = 2):
    """Swing highs / lows with n bars each side. Returns arrays with the swing price stored at the CONFIRMATION bar
    (pivot bar + n), NaN elsewhere — so a swing is only visible once it is known."""
    m = len(h)
    sh = np.full(m, np.nan)
    sl = np.full(m, np.nan)
    for i in range(2 * n, m):
        k = i - n
        win_h = h[k - n:k + n + 1]
        win_l = l[k - n:k + n + 1]
        if h[k] == win_h.max() and (win_h[:n] < h[k]).all():
            sh[i] = h[k]
        if l[k] == win_l.min() and (win_l[:n] > l[k]).all():
            sl[i] = l[k]
    return sh, sl


def structure_trend(h, l, c, n: int = 2) -> np.ndarray:
    """+1 / -1 / 0: direction of the last body-close break of the most recent confirmed swing (BOS / CHoCH proxy)."""
    sh, sl = pivots(h, l, n)
    tr = np.zeros(len(c))
    last_h = last_l = np.nan
    cur = 0
    for i in range(len(c)):
        if not np.isnan(sh[i]):
            last_h = sh[i]
        if not np.isnan(sl[i]):
            last_l = sl[i]
        if not np.isnan(last_h) and c[i] > last_h:
            cur = 1
            last_h = np.nan
        elif not np.isnan(last_l) and c[i] < last_l:
            cur = -1
            last_l = np.nan
        tr[i] = cur
    return tr


def regime(df: pd.DataFrame, a14: np.ndarray, days: int = 20) -> np.ndarray:
    """ATR(14) on M5 divided by the median ATR at the same New York hour over the previous `days` gold days.
    > 1.3 = FAST (scalp), < 0.8 = SLOW (day trade). The baseline uses earlier days only."""
    hour = (df["ny_min"].to_numpy() // 60)
    key = pd.DataFrame({"gday": df["gday"].to_numpy(), "hour": hour, "atr": a14})
    piv = key.groupby(["gday", "hour"])["atr"].mean().unstack("hour")
    base = piv.rolling(days, min_periods=5).median().shift(1)
    lookup = base.stack()
    idx = pd.MultiIndex.from_arrays([key["gday"], key["hour"]])
    b = lookup.reindex(idx).to_numpy()
    return a14 / b


def build(df: pd.DataFrame) -> dict:
    o, h, l, c = (df[k].to_numpy() for k in ("open", "high", "low", "close"))
    nym = df["ny_min"].to_numpy()
    gday = df["gday"].to_numpy()
    f = {"o": o, "h": h, "l": l, "c": c, "nym": nym, "gday": gday, "year": df["year"].to_numpy()}
    f["atr"] = atr(df, 14)
    f["reg"] = regime(df, f["atr"])
    f["ldn"] = in_window(nym, *LDN_KZ)
    f["nyk"] = in_window(nym, *NY_KZ)
    f["kz"] = f["ldn"] | f["nyk"]
    # 16:55-17:00 New York only. The gold day starts at 18:00, so 18:00-23:59 are its FIRST hours, not its end (an
    # earlier version used nym >= 16:55, which also flagged every evening candle and closed evening trades one
    # candle after entry)
    f["day_end"] = (nym >= DAY_END) & (nym < 18 * 60)
    # higher-timeframe trend (structure proxy) on H1 and H4, seen only after the HTF candle closed
    for rule, mins, name in (("1h", 60, "h1"), ("4h", 240, "h4")):
        x = resample(df, rule)
        t = structure_trend(x["high"].to_numpy(), x["low"].to_numpy(), x["close"].to_numpy())
        f["tr_" + name] = np.nan_to_num(htf_on_m5(df, x, t, mins))
        e = ema(x["close"].to_numpy(), 50)
        f["ema50_" + name] = htf_on_m5(df, x, e, mins)
    f["bias"] = np.where((f["tr_h1"] == f["tr_h4"]) & (f["tr_h1"] != 0), f["tr_h1"], 0)
    # M5 swings (confirmation bar), M15 bars for sweeps
    f["sh5"], f["sl5"] = pivots(h, l, 2)
    # Asian range (20:00-00:00 NY) of the current gold day, armed after 00:00 NY; previous gold day high / low
    asia_hi = np.full(len(c), np.nan)
    asia_lo = np.full(len(c), np.nan)
    pdh = np.full(len(c), np.nan)
    pdl = np.full(len(c), np.nan)
    in_asia = in_window(nym, *ASIA)
    cur_d = None
    a_hi = a_lo = np.nan
    d_hi = d_lo = np.nan
    prev_hi = prev_lo = np.nan
    for i in range(len(c)):
        if gday[i] != cur_d:
            prev_hi, prev_lo = d_hi, d_lo
            d_hi, d_lo = h[i], l[i]
            a_hi = a_lo = np.nan
            cur_d = gday[i]
        else:
            d_hi, d_lo = max(d_hi, h[i]), min(d_lo, l[i])
        if in_asia[i]:
            a_hi = h[i] if np.isnan(a_hi) else max(a_hi, h[i])
            a_lo = l[i] if np.isnan(a_lo) else min(a_lo, l[i])
        elif not np.isnan(a_hi) and nym[i] < 17 * 60:
            asia_hi[i], asia_lo[i] = a_hi, a_lo
        pdh[i], pdl[i] = prev_hi, prev_lo
    f.update(asia_hi=asia_hi, asia_lo=asia_lo, pdh=pdh, pdl=pdl)
    return f
