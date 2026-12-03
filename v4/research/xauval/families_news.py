"""Addendum M (prereg_v4.md): US news times and intraday momentum on XAU/USD M5."""
from __future__ import annotations

import bisect
import os

import numpy as np
import pandas as pd

from .families2 import SPREAD, _trade
from .families_mtf import combo
from .families_scalp3 import _ok_time
from .families_vp import _stops

HERE = os.path.dirname(os.path.abspath(__file__))
NEWS = os.path.normpath(os.path.join(HERE, "..", "data", "news_utc.csv"))
EPOCH = pd.Timestamp(0, tz="UTC")


def events(f):
    """Sorted unique event minutes (minutes since epoch) and the candle index of each (or -1)."""
    if "_ev" in f:
        return f["_ev"]
    e = pd.read_csv(NEWS)
    m = np.unique(((pd.to_datetime(e["time_utc"], utc=True) - EPOCH) // pd.Timedelta(minutes=1)).to_numpy())
    pos = pd.Series(np.arange(len(f["c"])), index=f["tmin"])
    j = pos.reindex(m).fillna(-1).astype(int).to_numpy()
    f["_ev"] = (m, j)
    return f["_ev"]


def _near_news(f, j, before=30, after=60):
    m, _ = events(f)
    t = f["tmin"][j]
    k = bisect.bisect_left(m, t - after)
    return k < len(m) and m[k] <= t + before


def sys_rows(f, s, kind, fam):
    out = []
    for t in combo(f, s, 2, fam, ("H1", "H1")):
        nn = _near_news(f, t["i"])
        if kind == "ALL" or (kind == "NONEWS" and not nn) or (kind == "NEWS" and nn):
            out.append(t)
    return out


def news_mom(f, s, fam, span):
    o, h, l, c, A14 = f["o"], f["h"], f["l"], f["c"], f["atr"]
    n = len(c)
    _, js = events(f)
    out, busy = [], -1
    for j in js:
        if j < 1 or j + span >= n - 1:
            continue
        k = j + span - 1                      # decision candle (span 1: the event candle; span 3: j+2)
        if k <= busy or not _ok_time(f, k):
            continue
        A = A14[j - 1]
        if np.isnan(A) or A <= 0:
            continue
        if f["tmin"][k] - f["tmin"][j] != 5 * (span - 1):   # candles must be consecutive
            continue
        move = c[k] - o[j]
        if span == 1:
            if h[j] - l[j] < 1.5 * A or move == 0:
                continue
        elif abs(move) < 1.5 * A:
            continue
        d = 1 if move > 0 else -1
        ref = l[j:k + 1].min() if d == 1 else h[j:k + 1].max()
        entry, sl = _stops(f, k, d, ref, s)
        t = _trade(f, k, d, entry, sl, 2.0, int(f["tmin"][k] + 60), s, False, fam, "news momentum")
        if t:
            out.append(t)
            busy = t["exit_i"]
    return out


def imom(f, s, fam, start):
    """start = New York minute of the candle whose close ends the measuring window (12:55 or 08:45)."""
    c, A14, nym, gd = f["c"], f["atr"], f["nym"], f["gday"]
    E, X = 12 * 60 + 55, 13 * 60 + 25
    by = {}
    for j in np.flatnonzero((nym == E) | (nym == X) | (nym == start)):
        by.setdefault(gd[j], {})[int(nym[j])] = j
    days = sorted(by)
    out = []
    for a in range(1, len(days)):
        prev, cur = by[days[a - 1]], by[days[a]]
        if X not in prev or E not in cur or start not in cur:
            continue
        j0, je = prev[X], cur[E]
        if cur[start] > je:
            continue
        r = c[cur[start]] / c[j0] - 1
        A = A14[je - 1]
        if r == 0 or np.isnan(A) or A <= 0:
            continue
        d = 1 if r > 0 else -1
        entry = c[je] + s if d == 1 else c[je]
        sl = entry - A if d == 1 else c[je] + s + A
        t = _trade(f, je, d, entry, sl, None, int(f["tmin"][je] + 30), s, False, fam, "intraday momentum")
        if t:
            out.append(t)
    return out


def families_news():
    S = SPREAD
    return {
        "M_SYS_ALL": lambda f, s=S: sys_rows(f, s, "ALL", "M_SYS_ALL"),
        "M_SYS_NONEWS": lambda f, s=S: sys_rows(f, s, "NONEWS", "M_SYS_NONEWS"),
        "M_SYS_NEWS": lambda f, s=S: sys_rows(f, s, "NEWS", "M_SYS_NEWS"),
        "M_NEWS_MOM": lambda f, s=S: news_mom(f, s, "M_NEWS_MOM", 1),
        "M_NEWS_MOM15": lambda f, s=S: news_mom(f, s, "M_NEWS_MOM15", 3),
        "M_IMOM_ROD": lambda f, s=S: imom(f, s, "M_IMOM_ROD", 12 * 60 + 55),
        "M_IMOM_FH": lambda f, s=S: imom(f, s, "M_IMOM_FH", 8 * 60 + 45),
    }
