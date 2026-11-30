"""Rulebook 8 (order block definition + ZoneStrength) and Rulebook 6 (major/minor, stacking, inducement).

Bullish logic shown; bearish uses the mirror (up-close candle at the leg high).
Indices are absolute bar indices into `bars` (Pine uses bars-ago offsets; same rules).
"""
from statistics import median


def _down(b, d):
    """Opposite-colour candle for a d-direction OB: down-close for bullish, up-close for bearish."""
    return b.c < b.o if d == 1 else b.c > b.o


def _fvg_size(bars, j, d):
    if j < 2:
        return 0.0
    g = bars[j].l - bars[j - 2].h if d == 1 else bars[j - 2].l - bars[j].h
    return g if g > 0 else 0.0


def find_ob(bars, b, s_bi, d, atr, ob_max_back=40, ob_merge=3, ob_step_back=3, fvg_min_atr=0.25,
            max_bcase=2, include_next=True):
    """Order block for a d-direction body-close break at bar b of the swing formed at s_bi.

    Returns dict(top, bot, left_bi, end_bi, bcase, fvg_j, defer) or None.
    defer=True means the confirming FVG completes on bar b+1 (only possible if include_next and bar b+1 exists).
    """
    lim = min(b - s_bi, ob_max_back)
    # 1. Lbar: lowest low (bullish) in [b-lim, b]; scan from the newest bar, strict compare (v1)
    L = b
    for k in range(b, b - lim - 1, -1):
        v = bars[k].l if d == 1 else bars[k].h
        best = bars[L].l if d == 1 else bars[L].h
        if (v < best) if d == 1 else (v > best):
            L = k
    # 2. OB candle(s)
    if _down(bars[L], d):
        ob_end = L
        ob_start = L
        for k in range(1, ob_merge + 1):
            if L - k >= 0 and _down(bars[L - k], d):
                ob_start = L - k
            else:
                break
    else:
        ob_end = None
        for k in range(1, ob_step_back + 1):
            if L - k >= 0 and _down(bars[L - k], d):
                ob_end = L - k
                break
        if ob_end is None:
            return None
        ob_start = ob_end
    # 3. first d-FVG >= fvg_min*ATR with candle 1 at/after the OB and candle 3 at/before b(+1)
    thr = fvg_min_atr * atr
    last_j = min(b + 1, len(bars) - 1) if include_next else b
    fvg_j = None
    for j in range(ob_end + 2, last_j + 1):
        if _fvg_size(bars, j, d) >= thr:
            fvg_j = j
            break
    if fvg_j is None:
        return None
    c1 = fvg_j - 2
    if c1 - ob_end > max_bcase:
        return None
    bcase = c1 > ob_end
    zone_end = max(ob_end, c1)
    top = max(bars[k].h for k in range(ob_start, zone_end + 1))
    bot = min(bars[k].l for k in range(ob_start, zone_end + 1))
    return {"top": top, "bot": bot, "mt": (top + bot) / 2, "left_bi": ob_start, "end_bi": zone_end,
            "bcase": bcase, "fvg_j": fvg_j, "defer": fvg_j > b}


def strength(bars, zone, b, d, atr, external, leg_ext, legs, idm_present=False, fvg_min_atr=0.25):
    """ZoneStrength (max 8) and its parts. leg_ext = highest high (bullish) from the OB to now."""
    end = zone["end_bi"]
    # inefficiency: an FVG among the first 5 bars of the leg (+1); +1 more if >= 0.5 ATR or a displacement candle
    best = 0.0
    for j in range(end + 2, min(end + 5, b + 1) + 1):
        best = max(best, _fvg_size(bars, j, d))
    ineff = 0
    if best >= fvg_min_atr * atr:
        ineff = 1
        disp = False
        for k in range(end + 1, b + 1):
            body = abs(bars[k].c - bars[k].o)
            rng = bars[k].h - bars[k].l
            if body >= 0.7 * atr and rng > 0 and body / rng >= 0.6 and ((bars[k].c > bars[k].o) == (d == 1)):
                disp = True
        if best >= 0.5 * atr or disp:
            ineff = 2
    bos = 2 if external else 1
    distal = zone["bot"] if d == 1 else zone["top"]
    leg_size = d * (leg_ext - distal)
    push_atr = leg_size / atr
    push = 2 if push_atr >= 3 else 1 if push_atr >= 2 else 0
    med = median(legs) if legs else None
    push_rel = 1 if (med and leg_size / med >= 1.5) else 0
    liq = 1 if idm_present else 0
    total = ineff + bos + push + push_rel + liq
    return {"total": total, "ineff": ineff, "bos": bos, "push": push, "push_rel": push_rel, "liq": liq,
            "leg_size": leg_size}


def is_major(external, leg_size, atr, major_leg_atr=2.0):
    return external or leg_size >= major_leg_atr * atr


def stacked(M, m, d, atr, stack_dist_atr=1.5):
    """Rulebook 6: minor zone m sits in front of major zone M (same direction) within stackDistATR x ATR."""
    if not (M["major"] and not m["major"]):
        return False
    if d == 1:
        gap = m["bot"] - M["top"]
    else:
        gap = M["bot"] - m["top"]
    return gap > 0 and gap <= stack_dist_atr * atr


def idm_swept(level, d, lows_until_tap):
    """Bait traded through (a wick suffices) before or on the tap bar. lows_until_tap: lows (bullish) / highs."""
    if d == 1:
        return any(x < level for x in lows_until_tap)
    return any(x > level for x in lows_until_tap)
