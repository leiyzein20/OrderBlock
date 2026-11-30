"""Rulebook 7 KeyLevelScore, computed incrementally (the Pine version runs this inside request.security
on 4H, 1D and 1W data). Bars are fed one at a time; zones keep their own touch / cross / broken state.
"""
import math

from reference.structure import is_pivot_high, is_pivot_low

EPS = 1e-9


def kl_score(has_hi, has_lo, retest_after_cross, touches, exc, turning, age, tau):
    s = 0
    if (has_hi and has_lo) or retest_after_cross:
        s += 2                                            # criterion 1: support AND resistance
    s += 2 if touches >= 5 else 1 if touches >= 3 else 0  # criterion 3: rejections
    s += 2 if exc >= 3.5 else 1 if exc >= 2.0 else 0      # criterion 2: drastic move away
    s += 1 if turning else 0                              # criterion 4: turning point
    s += 1 if math.exp(-age / tau) >= 0.5 else 0          # criterion 5: recency
    return s


def kl_grade(score):
    return "Strong" if score >= 5 else "Medium" if score >= 3 else None


class KeyLevelEngine:
    def __init__(self, piv_len=5, lookback=250, tau=40, tol_atr=0.25, pad_atr=0.10, max_w_atr=0.60,
                 touch_sep=3, move_bars=10, broken_bars=20, max_zones=30):
        self.n, self.lb, self.tau = piv_len, lookback, tau
        self.tol_atr, self.pad_atr, self.max_w_atr = tol_atr, pad_atr, max_w_atr
        self.sep, self.move, self.broken_bars, self.max_zones = touch_sep, move_bars, broken_bars, max_zones
        self.bars, self.pivots, self.zones, self.launches = [], [], [], []

    # ----- zone bookkeeping -----
    def _bounds(self, z, atr):
        lo = min(m["lvl"] for m in z["members"])
        hi = max(m["lvl"] for m in z["members"])
        pad = self.pad_atr * atr
        return hi + pad, lo - pad

    def _reset(self, z):
        z.update(touches=0, last_touch=-10 ** 9, crossed=False, cross_dir=0, cross_bi=None,
                 retested=False, role_rev=False, broken=False, side=0)

    def _update(self, z, k):
        b = self.bars[k]
        top, bot = z["top"], z["bot"]
        prev = z["side"]
        now = 1 if b.c > top else -1 if b.c < bot else 0
        touch = (prev == 1 and b.l <= top and b.c > top) or (prev == -1 and b.h >= bot and b.c < bot)
        if touch and k - z["last_touch"] >= self.sep:
            z["touches"] += 1
            z["last_touch"] = k
            if z["crossed"] and prev == z["cross_dir"]:
                z["retested"] = True
                z["role_rev"] = True
                z["broken"] = False
        if now != 0 and prev != 0 and now != prev:
            z["crossed"] = True
            z["cross_dir"] = now
            z["cross_bi"] = k
            z["retested"] = False
        if z["crossed"] and not z["retested"] and k - z["cross_bi"] > self.broken_bars:
            z["broken"] = True
        if now != 0:
            z["side"] = now

    def _replay(self, z, i):
        self._reset(z)
        start = max(min(m["bi"] for m in z["members"]), i - self.lb, 0)
        b0 = self.bars[start]
        z["side"] = 1 if b0.c > z["top"] else -1 if b0.c < z["bot"] else 0
        for k in range(start + 1, i + 1):
            self._update(z, k)

    def _add_pivot(self, p, i, atr):
        tol = self.tol_atr * atr
        for z in self.zones:
            if any(abs(p["lvl"] - m["lvl"]) <= tol + EPS for m in z["members"]):
                trial = {"members": z["members"] + [p]}
                top, bot = self._bounds(trial, atr)
                if top - bot <= self.max_w_atr * atr:
                    z["members"].append(p)
                    p["zone"] = z
                    z["top"], z["bot"] = top, bot
                    self._replay(z, i)
                    return
        for q in reversed(self.pivots):
            if q is not p and q.get("zone") is None and abs(q["lvl"] - p["lvl"]) <= tol + EPS:
                z = {"members": [q, p]}
                z["top"], z["bot"] = self._bounds(z, atr)
                if z["top"] - z["bot"] <= self.max_w_atr * atr:
                    q["zone"] = z
                    p["zone"] = z
                    self.zones.append(z)
                    self._replay(z, i)
                    if len(self.zones) > self.max_zones:
                        old = self.zones.pop(0)
                        for m in old["members"]:
                            m["zone"] = None
                    break

    def step(self, bar, choch=None):
        """choch: (dir, bi) of the protected extreme that launched an X_CHOCH on this TF this bar."""
        self.bars.append(bar)
        i = len(self.bars) - 1
        atr = bar.atr
        for p in self.pivots:
            if 0 < i - p["bi"] <= self.move:
                p["exc"] = max(p["exc"], (p["lvl"] - bar.l) if p["typ"] == 1 else (bar.h - p["lvl"]))
        if choch is not None:
            self.launches.append(choch)
            self.launches = self.launches[-10:]
        for typ, fn in ((1, is_pivot_high), (-1, is_pivot_low)):
            if fn(self.bars, i, self.n):
                bi = i - self.n
                lvl = self.bars[bi].h if typ == 1 else self.bars[bi].l
                exc = 0.0
                for k in range(bi + 1, i + 1):
                    exc = max(exc, (lvl - self.bars[k].l) if typ == 1 else (self.bars[k].h - lvl))
                p = {"lvl": lvl, "bi": bi, "t": self.bars[bi].t, "typ": typ, "atr": atr, "exc": exc,
                     "turning": False, "zone": None}
                self.pivots.append(p)
                self._add_pivot(p, i, atr)
        for p in self.pivots:
            for d, lbi in self.launches:
                if p["typ"] == -d and abs(p["bi"] - lbi) <= self.n:
                    p["turning"] = True
        # prune old pivots
        old = [p for p in self.pivots if p["bi"] < i - self.lb]
        if old:
            self.pivots = [p for p in self.pivots if p["bi"] >= i - self.lb]
            for z in list(self.zones):
                z["members"] = [m for m in z["members"] if m["bi"] >= i - self.lb]
                if len(z["members"]) < 2:
                    for m in z["members"]:
                        m["zone"] = None
                    self.zones.remove(z)
        for z in self.zones:
            self._update(z, i) if z.get("side") is not None else None

    def score(self, z):
        i = len(self.bars) - 1
        has_hi = any(m["typ"] == 1 for m in z["members"])
        has_lo = any(m["typ"] == -1 for m in z["members"])
        exc = max(m["exc"] / m["atr"] for m in z["members"])
        turning = any(m["turning"] for m in z["members"])
        last = max([z["last_touch"]] + [m["bi"] for m in z["members"]])
        return kl_score(has_hi, has_lo, z["role_rev"], z["touches"], exc, turning, i - last, self.tau)

    def nearest(self, n=2, min_score=3):
        """The n nearest unbroken zones with score >= min_score below and above the last close."""
        c = self.bars[-1].c
        sup, res = [], []
        for z in self.zones:
            if z["broken"]:
                continue
            s = self.score(z)
            if s < min_score:
                continue
            mid = (z["top"] + z["bot"]) / 2
            if mid <= c:
                sup.append((max(0.0, c - z["top"]), z, s))
            else:
                res.append((max(0.0, z["bot"] - c), z, s))
        sup.sort(key=lambda x: x[0])
        res.sort(key=lambda x: x[0])
        return sup[:n], res[:n]
