"""Trade simulator with the unified v4 spread rule (§11.1).

Prices on the chart are BID. A long buys at the ask (bid + spread) and sells at the bid; a short sells at the bid and
buys back at the ask. R is the distance between the real entry fill and the stop fill, so the spread is paid once.
If one candle touches both the stop and the target, the STOP is assumed first (conservative). A gap through a level
fills at the open (worse for stops, never better for targets). 0.01 lot = 1 oz, so $1 of price = $1 of P&L."""
from __future__ import annotations

from dataclasses import dataclass

import numpy as np


@dataclass
class Trade:
    i: int            # bar index whose CLOSE triggered the market entry
    d: int            # +1 long, -1 short
    entry: float      # real fill (long: ask, short: bid)
    sl: float         # stop trigger level (long: bid level, short: ask level)
    tp: float         # target level (long: bid level, short: ask level)
    exit_i: int = -1
    exit_px: float = np.nan
    reason: str = ""
    r: float = np.nan        # realised R
    usd: float = np.nan      # realised $ at 0.01 lot
    risk: float = np.nan     # R in $ (= $ risk at 0.01 lot)
    mfe: float = 0.0
    mae: float = 0.0


def simulate(o, h, l, c, i, d, sl_dist, tp_r, max_bars, spread, day_end=None):
    """Market entry at the close of bar i.

    sl_dist: stop distance in $ measured in BID terms from the bid close (long stop = close - sl_dist), plus the spread
    for shorts (their stop triggers on the ask). tp_r: target in R from the real fill. max_bars: time stop in bars
    (exit at that bar's close). day_end: optional boolean array; a position is closed at the close of the first bar
    where it is True (e.g. 16:55 New York)."""
    n = len(c)
    if d == 1:
        entry = c[i] + spread
        sl = c[i] - sl_dist
    else:
        entry = c[i]
        sl = c[i] + sl_dist + spread
    risk = abs(entry - sl)
    tp = entry + d * tp_r * risk
    t = Trade(i, d, entry, sl, tp, risk=risk)
    last = min(n - 1, i + max_bars)
    for j in range(i + 1, last + 1):
        if d == 1:
            lo, hi, op = l[j], h[j], o[j]
            adv, fav = entry - lo, hi - entry
            hit_sl = lo <= sl
            hit_tp = hi >= tp
            if hit_sl:
                px = min(op, sl) if op < sl else sl
                t.exit_i, t.exit_px, t.reason = j, px, "SL"
            elif hit_tp:
                t.exit_i, t.exit_px, t.reason = j, tp, "TP"
        else:
            lo, hi, op = l[j] + spread, h[j] + spread, o[j] + spread    # ask prices
            adv, fav = hi - entry, entry - lo
            hit_sl = hi >= sl
            hit_tp = lo <= tp
            if hit_sl:
                px = max(op, sl) if op > sl else sl
                t.exit_i, t.exit_px, t.reason = j, px, "SL"
            elif hit_tp:
                t.exit_i, t.exit_px, t.reason = j, tp, "TP"
        t.mfe = max(t.mfe, fav / risk)
        t.mae = max(t.mae, adv / risk)
        if t.exit_i >= 0:
            break
        if (day_end is not None and day_end[j]) or j == last:
            t.exit_i, t.exit_px, t.reason = j, (c[j] if d == 1 else c[j] + spread), "TIME"
            break
    if t.exit_i < 0:   # ran out of data
        j = last
        t.exit_i, t.exit_px, t.reason = j, (c[j] if d == 1 else c[j] + spread), "END"
    t.usd = d * (t.exit_px - entry)
    t.r = t.usd / risk
    return t
