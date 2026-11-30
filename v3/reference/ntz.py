"""No-trade zone pieces (Section 10.4): CHOP, efficiency ratio, hysteresis, structural chop, ATR ratio."""
import math


def chop_from(sum_tr, hh_ll, n):
    """TradingView CHOP: 100 x log10(sum TR / (HH - LL)) / log10(n); a flat window is maximum chop."""
    if hh_ll <= 0:
        return 100.0
    return 100.0 * math.log10(sum_tr / hh_ll) / math.log10(n)


def chop(bars, n=14):
    """bars: list of (high, low, close). Uses the last n bars (TR of the first stored bar = high - low)."""
    tr = []
    for i, (h, l, c) in enumerate(bars):
        if i == 0:
            tr.append(h - l)
        else:
            pc = bars[i - 1][2]
            tr.append(max(h - l, abs(h - pc), abs(l - pc)))
    last = bars[-n:]
    return chop_from(sum(tr[-n:]), max(b[0] for b in last) - min(b[1] for b in last), n)


def er(closes, n=10):
    """Kaufman efficiency ratio; a flat window (0/0) counts as 0.0, not TA-Lib's 1.0."""
    den = sum(abs(closes[-1 - k] - closes[-2 - k]) for k in range(n))
    return abs(closes[-1] - closes[-1 - n]) / den if den > 0 else 0.0


def chop_hysteresis(values, hi=61.8, hyst=3.0, start=False):
    """chopOn := chopOn ? v >= hi - hyst : v >= hi, for a sequence of closed-candle CHOP values."""
    on, out = start, []
    for v in values:
        on = v >= hi - hyst if on else v >= hi
        out.append(on)
    return out


def ntz(chop_on, whip, eqx, atr_ratio=None, adx=None, er_v=None, whip_flips=3, eq_cross_max=4,
        dead=0.60, use_adx=False, adx_min=20.0, use_er=False, er_min=0.25):
    """(blocked, reason) in the Pine priority order."""
    dead_vol = atr_ratio is not None and atr_ratio < dead
    adx_low = use_adx and adx is not None and adx < adx_min
    er_low = use_er and er_v is not None and er_v < er_min
    if chop_on:
        return True, "chop"
    if whip >= whip_flips:
        return True, f"whipsaw {whip}"
    if eqx >= eq_cross_max:
        return True, f"EQ crosses {eqx}"
    if dead_vol:
        return True, f"dead volatility {atr_ratio:.2f}"
    if adx_low:
        return True, f"ADX<{adx_min:g}"
    if er_low:
        return True, "ER low"
    return False, ""
