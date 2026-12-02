"""Setup families. Each generator returns candidate entries as dicts:
    {"i": bar index of the trigger close, "d": +1/-1, "sl": stop distance in $ from the bid close (bid terms),
     "tp_r": target in R, "max_bars": time stop in bars, "why": short text}
Rules are FROZEN here before any outcome statistics are computed (see research/prereg_v4.md).

Common rules for every family (unified v4 RISK-, §11.1):
  * minimum bid stop $1.50; a trade whose 0.01-lot risk exceeds 3% of $159.34 ($4.78 R incl. spread) is skipped;
  * no entries in the rollover block 16:55-18:05 NY or on the last hour before the Friday close;
  * one open trade per family at a time; positions close at 16:55 NY at the latest."""
from __future__ import annotations

import numpy as np

SPREAD = 0.30
MIN_STOP = 1.50
MAX_R = 159.34 * 0.03          # $4.78 at 0.01 lot
SL_BUF = 0.40


def _ok_time(f, i):
    m = f["nym"][i]
    return not (16 * 60 + 55 <= m < 18 * 60 + 5)


def _sized(d, c, stop_level, extra=0.0):
    """bid stop distance from the close, floored at MIN_STOP. Edge is measured in R for every setup; whether a setup
    FITS a $159.34 account at 0.01 lot (R incl. spread <= 3% = $4.78) is reported separately (see runner.fits)."""
    dist = d * (c - stop_level) + extra
    return max(dist, MIN_STOP)


def sweep(f, need_sweep=True, kz_only=True, window=12, tp_r=2.0):
    """SET-SWEEP (v3/v4 core, simplified: no order-block tap). In a killzone, with H4 and H1 structure agreeing,
    an external level (Asian low / previous-day low for longs) is swept: an M5 candle wicks through it and closes back
    inside. Within `window` M5 candles a market-structure shift follows: an M5 close beyond the latest confirmed M5
    swing high. Entry at that close; stop beyond the lowest low since the sweep minus $0.40; target 2R.
    need_sweep=False gives the B4 'no-sweep' ablation (same trigger without the sweep)."""
    h, l, c = f["h"], f["l"], f["c"]
    out = []
    n = len(c)
    armed_i = {1: -10 ** 9, -1: -10 ** 9}
    ext = {1: np.nan, -1: np.nan}
    last_sh = last_sl = np.nan
    for i in range(1, n):
        if not np.isnan(f["sh5"][i - 1]):
            last_sh = f["sh5"][i - 1]
        if not np.isnan(f["sl5"][i - 1]):
            last_sl = f["sl5"][i - 1]
        b = f["bias"][i]
        inkz = f["kz"][i] if kz_only else True
        if b == 0 or not inkz or not _ok_time(f, i):
            continue
        for d in (1, -1):
            if b != d:
                continue
            if need_sweep:
                lv = [f["asia_lo"][i], f["pdl"][i]] if d == 1 else [f["asia_hi"][i], f["pdh"][i]]
                for x in lv:
                    if np.isnan(x):
                        continue
                    if (d == 1 and l[i] < x < c[i]) or (d == -1 and h[i] > x > c[i]):
                        armed_i[d] = i
                        ext[d] = l[i] if d == 1 else h[i]
                if i - armed_i[d] <= window:
                    ext[d] = min(ext[d], l[i]) if d == 1 else max(ext[d], h[i])
            ref = last_sh if d == 1 else last_sl
            fresh = (i - armed_i[d] <= window and i > armed_i[d]) if need_sweep else True
            if fresh and not np.isnan(ref) and d * (c[i] - ref) > 0 and d * (c[i - 1] - ref) <= 0:
                if need_sweep:
                    stop_level = ext[d] - SL_BUF if d == 1 else ext[d] + SL_BUF
                else:
                    k0 = max(0, i - window)
                    stop_level = (l[k0:i + 1].min() - SL_BUF) if d == 1 else (h[k0:i + 1].max() + SL_BUF)
                dist = _sized(d, c[i], stop_level)
                if dist is not None:
                    out.append({"i": i, "d": d, "sl": dist, "tp_r": tp_r, "max_bars": 72,
                                "why": ("sweep of " if need_sweep else "no sweep; ") + "M5 shift in H4+H1 trend"})
                armed_i[d] = -10 ** 9
    return out


FAMILIES = {
    "SWEEP": lambda f: sweep(f),
    "SWEEP_NOSWEEP_B4": lambda f: sweep(f, need_sweep=False),
}
