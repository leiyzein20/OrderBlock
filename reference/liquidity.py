"""Rulebook 4 (registry, EQ v2, DOL score) and Rulebook 5 (SWEEP v2) for non-structural levels.

side: +1 = buy-side liquidity (a high), -1 = sell-side (a low). Prices are mirrored for side -1.
"""
import math

EPS = 1e-9   # float guard for "<=" tolerance tests (the Pine code uses the same guard)

ARMED, PENDING, WATCH, BROKEN, EXPIRED = "ARMED", "PENDING", "WATCH", "BROKEN", "EXPIRED"
# outcomes of the WATCH window
CONFIRMED, UNCONFIRMED, FAILED = "CONFIRMED", "UNCONFIRMED", "FAILED"

EXTERNAL_TYPES = {"PDH", "PDL", "PWH", "PWL", "AsiaH", "AsiaL", "LonH", "LonL", "NYH", "NYL", "EQH", "EQL",
                  "Round", "RangeH", "RangeL"}


def eq_tol(atr200, eq_tol_atr=0.10, floor=0.20):
    return max(eq_tol_atr * atr200, floor)


class EqClusterer:
    """EQ v2 for one side. Pivots are dicts(lvl, bi). closes = list of closes by bar index."""

    def __init__(self, side, tol, lookback=50, min_sep=3, max_span_tol=2.0):
        self.side, self.tol, self.lb, self.sep, self.span = side, tol, lookback, min_sep, max_span_tol
        self.pivots = []
        self.clusters = []

    def _clean_between(self, q, p, closes):
        lim = max(q["lvl"], p["lvl"]) if self.side == 1 else min(q["lvl"], p["lvl"])
        for k in range(q["bi"] + 1, p["bi"]):
            if (closes[k] > lim) if self.side == 1 else (closes[k] < lim):
                return False
        return True

    def _ok(self, q, p, closes):
        return (abs(p["lvl"] - q["lvl"]) <= self.tol + EPS and abs(p["bi"] - q["bi"]) >= self.sep
                and p["bi"] - q["bi"] <= self.lb and self._clean_between(q, p, closes))

    def add(self, p, closes):
        for c in self.clusters:
            if c["state"] != ARMED:
                continue
            if not any(self._ok(q, p, closes) for q in c["members"]):
                continue
            vals = [q["lvl"] for q in c["members"]] + [p["lvl"]]
            if max(vals) - min(vals) <= self.span * self.tol + EPS:
                c["members"].append(p)
                c["level"] = max(vals) if self.side == 1 else min(vals)
                c["touches"] += 1
                p["cluster"] = c
                return c
        for q in reversed(self.pivots):
            if q.get("cluster") is None and self._ok(q, p, closes):
                vals = [q["lvl"], p["lvl"]]
                c = {"members": [q, p], "level": max(vals) if self.side == 1 else min(vals), "touches": 2,
                     "state": ARMED}
                q["cluster"] = c
                p["cluster"] = c
                self.clusters.append(c)
                self.pivots.append(p)
                return c
        p["cluster"] = None
        self.pivots.append(p)
        return None


class Level:
    """One non-structural liquidity level running the SWEEP v2 machine."""

    def __init__(self, typ, side, price, atr, pen_max_atr=1.0, accept_atr=0.5, reclaim_bars=2,
                 confirm_bars=5, disp_atr=0.5, spread=0.20, structural=False):
        self.typ, self.side, self.price = typ, side, price
        self.atr = atr
        self.pen_min = max(0.05 * atr, spread)
        self.pen_max = pen_max_atr * atr
        self.accept = accept_atr * atr            # frozen when ARMED
        self.reclaim_bars = reclaim_bars
        self.confirm_bars = confirm_bars
        self.disp = disp_atr * atr
        self.structural = structural
        self.state = ARMED
        self.swept_count = 0
        self.sweep_extreme = None
        self.sweep_bar = None
        self.outcome = None
        self.oversized = False
        self.pend_n = 0
        self.pend_ext = None
        self.watch_n = 0
        self.travel = None
        self.consec = 0
        self.prev_close_beyond = False

    def _m(self, x):
        return x if self.side == 1 else -x

    def step(self, b, bi, rev_struct=False, rev_fvg=False):
        """Feed one closed bar. rev_struct / rev_fvg: a reversal-direction CHoCH/MSS or FVG completed on this bar.
        Returns an event name or None."""
        L = self._m(self.price)
        if self.side == 1:
            hi, lo, c = b.h, b.l, b.c
        else:
            hi, lo, c = -b.l, -b.h, -b.c
        if self.state == ARMED:
            probe = hi - L >= self.pen_min or c > L
            if not probe:
                return None
            if c < L or (self.structural and c <= L):
                return self._swept(hi, bi, lo)
            if self.structural or c - L > self.accept or self.reclaim_bars <= 1:
                self.state = BROKEN
                return "BROKEN"
            self.state = PENDING
            self.pend_n = 1
            self.pend_ext = hi
            return "PENDING"
        if self.state == PENDING:
            self.pend_ext = max(self.pend_ext, hi)
            if c < L:
                return self._swept(self.pend_ext, bi, lo)
            if c - L > self.accept or c > L:          # two consecutive closes beyond
                self.state = BROKEN
                return "BROKEN"
            self.pend_n += 1
            if self.pend_n >= self.reclaim_bars:
                self.state = BROKEN
                return "BROKEN"
            return None
        if self.state == WATCH:
            self.watch_n += 1
            if c > self._m(self.sweep_extreme):
                self.state = BROKEN
                self.outcome = FAILED
                return "FAILED"
            self.travel = min(self.travel, lo)
            self.consec = self.consec + 1 if c < L else 0
            disp_ok = L - self.travel >= self.disp
            cond = rev_struct or rev_fvg or self.consec >= 2
            if disp_ok and cond:
                self.outcome = CONFIRMED
                self.state = ARMED
                return "CONFIRMED"
            if self.watch_n >= self.confirm_bars:
                self.outcome = UNCONFIRMED
                self.state = ARMED
                return "UNCONFIRMED"
        return None

    def _swept(self, ext_m, bi, lo_m):
        self.sweep_extreme = self._m(ext_m)
        self.sweep_bar = bi
        self.swept_count += 1
        self.oversized = ext_m - self._m(self.price) > self.pen_max
        self.state = WATCH
        self.watch_n = 0
        self.travel = lo_m           # lowest low (mirrored) since the reclaim bar
        self.consec = 0
        self.outcome = None
        return "SWEPT"


def tier(typ, outside_range=False):
    if typ in EXTERNAL_TYPES or typ in ("PL", "PH", "HTFPivot"):
        return "EXTERNAL"
    if typ == "ZonePivot" and outside_range:
        return "EXTERNAL"
    return "INTERNAL"


def judas(typ, in_london, in_nyam):
    return ((in_london or in_nyam) and typ in ("AsiaH", "AsiaL", "PDH", "PDL")) or \
           (in_nyam and typ in ("LonH", "LonL"))


def target_score(tier_n, touches, round_bonus, dist_r):
    """Rulebook 4: tierWeight (T1=3, T2=2, T3=1) + min(touches-1, 2) + roundBonus - 0.25*distanceInR."""
    w = {1: 3, 2: 2, 3: 1}[tier_n]
    return w + min(touches - 1, 2) + (1 if round_bonus else 0) - 0.25 * dist_r


def round_bonus(level, tol, step=10.0):
    return abs(level - round(level / step) * step) <= tol


def pocket_band(accept_buf, atr15, ltf_chart=True):
    """Prompt 10.4: sweep-pocket height."""
    return max(0.50, min(accept_buf, 0.5 * atr15)) if ltf_chart else accept_buf


def merge_display(levels, tol):
    """Display merge: same side and within tol -> one object at the outermost price, joined tag, max tier."""
    out = []
    for lv in sorted(levels, key=lambda x: (x["side"], x["price"])):
        g = out[-1] if out else None
        if g and g["side"] == lv["side"] and abs(lv["price"] - g["edge"]) <= tol + EPS:
            g["names"].append(lv["name"])
            g["price"] = max(g["price"], lv["price"]) if lv["side"] == 1 else min(g["price"], lv["price"])
            g["edge"] = lv["price"]
            g["tier"] = min(g["tier"], lv["tier"])
            g["touches"] += lv.get("touches", 1)
        else:
            out.append({"side": lv["side"], "price": lv["price"], "edge": lv["price"], "names": [lv["name"]],
                        "tier": lv["tier"], "touches": lv.get("touches", 1)})
    return out
