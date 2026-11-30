"""Gates, score, grades and shadow statistics (Section 10.5). Mirrors the candidate block in the Pine file."""

GATES = ["TREND", "STRUCT", "LIQ", "POI", "TRIG", "CHOP", "RR", "TIME", "SIZE"]
SKIP_BASE = ["BIAS", "STRUCT", "LIQ", "POI", "TRIG", "CHOP"]
SCORE_ITEMS = ["ALIGN15", "KEYSWEEP", "JUDAS", "DISCOUNT", "LOWCHOP", "RR3"]
KEY_TYPES = {"PDH", "PDL", "PWH", "PWL", "Asia H", "Asia L", "LDN H", "LDN L", "NY H", "NY L"}


def first_fail(results, rr_code="RR", time_code="KZ", size_code="SIZE"):
    """results: 9 booleans in gate order. Returns (bits, firstFail code or '', index or -1)."""
    codes = SKIP_BASE + [rr_code, time_code, size_code]
    bits = "".join("1" if g else "0" for g in results)
    for i, g in enumerate(results):
        if not g:
            return bits, codes[i], i
    return bits, "", -1


def score(x15, d, sweep_type, sweep_kz, kz_now, ob_top, ob_bot, eq, chop, near_r, chop_lo=38.2):
    """Equal-weight 6-item score. Returns (score, bits)."""
    items = [
        x15 == d,
        sweep_type in KEY_TYPES,
        sweep_kz > 0 and sweep_kz == kz_now,
        eq is not None and (ob_top <= eq if d == 1 else ob_bot >= eq),
        chop is not None and chop <= chop_lo,
        near_r >= 3.0,
    ]
    return sum(items), "".join("1" if i else "0" for i in items)


def grade(score_v, allowed):
    if not allowed:
        return "-"
    return "A" if score_v >= 5 else "B" if score_v >= 3 else "C"


def grade7(score_v, liq_pass):
    s = score_v + (1 if liq_pass else 0)
    return "A" if s >= 6 else "B" if s >= 4 else "C"


def shadow_stats(rows):
    """rows: iterable of (allowed: bool, resultR: float). Returns dict with n / mean for allowed and blocked."""
    a = [r for ok, r in rows if ok]
    b = [r for ok, r in rows if not ok]
    mean = lambda x: sum(x) / len(x) if x else 0.0
    return {"allowed_n": len(a), "allowed_mean": mean(a), "blocked_n": len(b), "blocked_mean": mean(b)}
