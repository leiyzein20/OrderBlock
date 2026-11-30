"""Rulebook 9 (stops, targets, sizing, pending lifecycle) and Rulebook 12 (fills, statistics)."""
import math

PENDING, OPEN, CLOSED_TP, CLOSED_SL, CANCELLED, MISSED_AMBIGUOUS, CLOSED_DAY = (
    "PENDING", "OPEN", "TP", "SL", "CANCELLED", "MISSED_AMBIGUOUS", "DAY_END")


def lots_for(equity, risk_pct, stop_dist, oz_per_lot=100.0):
    """Never round up. risk_pct in percent (0.5 = 0.5%)."""
    risk = equity * risk_pct / 100.0
    raw = risk / (stop_dist * oz_per_lot)
    return math.floor(raw / 0.01 + 1e-9) * 0.01


def max_affordable_stop(equity, risk_pct, oz_per_lot=100.0):
    return equity * risk_pct / 100.0 / (0.01 * oz_per_lot)


def stop_price(d, anchor, sl_buffer=0.40, spread=0.20):
    """anchor = tapLow (long) / tapHigh (short) or the chosen slMode anchor."""
    return anchor - sl_buffer if d == 1 else anchor + sl_buffer + spread


def apply_min_stop(d, entry, sl, min_stop=1.50):
    if abs(entry - sl) < min_stop or d * (entry - sl) <= 0:
        sl = entry - d * min_stop
    return sl, abs(entry - sl)


def nearest_opposing(d, entry, levels):
    above = [x for x in levels if d * (x - entry) > 0]
    if not above:
        return None
    return min(above) if d == 1 else max(above)


def rr_gate(d, entry, stop_dist, levels, min_rr=2.0, tp_buffer=0.20):
    """The NEAREST opposing T1/T2 level must give RR >= minRR (computed from the limit price)."""
    n = nearest_opposing(d, entry, levels)
    if n is None:
        return None, None, True
    tp = n - d * tp_buffer
    rr = d * (tp - entry) / stop_dist
    return n, rr, rr >= min_rr - 1e-9


def fixed_tp(d, entry, stop_dist, rr=2.0):
    return entry + d * rr * stop_dist


def room_ok(d, entry, stop_dist, zones, room_min_r=2.0):
    """Rulebook 1: nearest opposing D/W zone (top, bot) must be >= roomMinR x stop away; entry inside one = veto."""
    for top, bot in zones:
        if bot <= entry <= top:
            return False
    opp = [bot - entry for top, bot in zones if d == 1 and bot > entry] + \
          [entry - top for top, bot in zones if d == -1 and top < entry]
    return not opp or min(opp) >= room_min_r * stop_dist


# ----- bid-chart fill rules (Rulebook 9 table) -----
def long_limit_fill(limit, b, spread=0.20):
    if b.o <= limit - spread:
        return b.o
    if b.l <= limit - spread:
        return limit
    return None


def short_limit_fill(limit, b):
    if b.o >= limit:
        return b.o
    if b.h >= limit:
        return limit
    return None


def stop_hit(d, sl, b, spread=0.20):
    return b.l <= sl if d == 1 else b.h + spread >= sl


def tp_hit(d, tp, b, spread=0.20):
    return b.h >= tp if d == 1 else b.l + spread <= tp


class Order:
    def __init__(self, d, entry, sl, tp, is_limit=True, spread=0.20, max_pending=12):
        self.d, self.entry, self.sl, self.tp = d, entry, sl, tp
        self.stop = abs(entry - sl)
        self.is_limit, self.spread, self.max_pending = is_limit, spread, max_pending
        self.state = PENDING if is_limit else OPEN
        self.fill = None if is_limit else entry
        self.n = 0
        self.reason = ""
        self.result_r = 0.0
        self.missed_winner = False
        self.ambiguous = False

    def step(self, b, cancel=None):
        """cancel: an external cancel code checked after fills (C3, C4, C6, C7, C8, C9, C10)."""
        d = self.d
        if self.state == PENDING:
            self.n += 1
            fill = long_limit_fill(self.entry, b, self.spread) if d == 1 else short_limit_fill(self.entry, b)
            tp_t = tp_hit(d, self.tp, b, self.spread)
            if fill is not None:
                self.fill = fill
                if stop_hit(d, self.sl, b, self.spread):
                    return self._close(CLOSED_SL, -1.0, "fill and stop on one bar")
                if tp_t:
                    self.state = MISSED_AMBIGUOUS
                    self.reason = "fill and target on one bar"
                    return self.state
                self.state = OPEN
                return "FILLED"
            if tp_t:
                self.missed_winner = True
                return self._cancel("C1 TARGET_FIRST")
            if d * (b.c - self.sl) < 0:
                return self._cancel("C2 STRUCTURE")
            if cancel:
                return self._cancel(cancel)
            if self.n >= self.max_pending:
                return self._cancel("C5 MAX_BARS")
            return None
        if self.state == OPEN:
            s = stop_hit(d, self.sl, b, self.spread)
            t = tp_hit(d, self.tp, b, self.spread)
            if s:
                self.ambiguous = t
                return self._close(CLOSED_SL, -1.0, "same-bar" if t else "")
            if t:
                return self._close(CLOSED_TP, d * (self.tp - self.fill) / self.stop, "")
            if cancel == "C7 DAY_END":
                return self._close(CLOSED_DAY, d * (b.c - self.fill) / self.stop, "")
        return None

    def _cancel(self, code):
        self.state = CANCELLED
        self.reason = code
        return code

    def _close(self, st, r, why):
        self.state = st
        self.result_r = r
        self.reason = why
        return st


def expectancy(outcomes):
    """outcomes: list of (kind, R) with kind in {'filled', 'missed', 'skip'}.
    Per setup = sum R / (setups - skipped), missed counted as 0R. Per fill = sum R / filled."""
    counted = [r for k, r in outcomes if k != "skip"]
    filled = [r for k, r in outcomes if k == "filled"]
    per_setup = sum(counted) / len(counted) if counted else 0.0
    per_fill = sum(filled) / len(filled) if filled else 0.0
    return per_setup, per_fill


def net_r(r, stop_dist, lots, spread=0.20, commission_per_lot=6.00, oz_per_lot=100.0):
    """Rulebook 12: subtract (spread + commission) expressed in R from a closed trade."""
    cost_usd = spread * lots * oz_per_lot + commission_per_lot * lots
    return r - cost_usd / (stop_dist * lots * oz_per_lot)
