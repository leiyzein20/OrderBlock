"""Rulebook 2 (two-layer market structure) and Rulebook 3 (trading range).

Mirrors f_structure() in XAU_SMC_v2.pine step by step:
  STEP 0  custom pivots (left strictly lower, right lower-or-equal) + internal layer
  STEP 1  candidate extreme + inducement (IDM) pick while the range is unlocked
  STEP 2  major CHoCH (close through the protected level) / protected-level sweep
  STEP 3  range lock (IDM_RECENT | IDM_FIRST | PULLBACK | IDM_OR_DISCOUNT)
  STEP 4  external BOS (Close | Close+WickExceed) once locked
  STEP 6  range reset after rangeResetBars and rangeResetCrosses
Bootstrap: the first internal break sets xTrend.
The Pine v2.1 lean build uses body-close BOS and IDM_RECENT only, without the range reset; those
options stay here (reset_bars=None = off) so the course fixtures can still be checked.
"""

X_BOS, X_CHOCH, IBOS, ICHOCH, MSS, RANGE_LOCKED, SWEEP_STRUCT = 1, 2, 3, 4, 5, 6, 7
# flags (bit-packed into k on the event bus)
F_MSS, F_VALIDA, F_VIAWICK, F_GAPBREAK, F_AGAINSTX = 1, 2, 4, 8, 16
# priority (Rulebook 0, G9)
PRIORITY = {X_CHOCH: 0, X_BOS: 1, IBOS: 2, ICHOCH: 2, MSS: 3, RANGE_LOCKED: 3, SWEEP_STRUCT: 4}

NAMES = {X_BOS: "BOS", X_CHOCH: "CHoCH", IBOS: "iBOS", ICHOCH: "iCHoCH", MSS: "MSS",
         RANGE_LOCKED: "RANGE_LOCKED", SWEEP_STRUCT: "SWEEP"}


class Event:
    __slots__ = ("code", "level", "t0", "t", "flags", "b", "bi")

    def __init__(self, code, level, t0, t, flags=0, b=None, bi=None):
        self.code, self.level, self.t0, self.t, self.flags, self.b, self.bi = code, level, t0, t, flags, b, bi

    @property
    def kind(self):
        return abs(self.code)

    @property
    def dir(self):
        return 1 if self.code > 0 else -1

    def __repr__(self):
        return f"Event({NAMES.get(self.kind)}{'+' if self.code > 0 else '-'} lvl={self.level} bi={self.bi} flags={self.flags} b={self.b})"


def is_pivot_high(bars, i, n, skip_inside=False):
    """Candidate = bar i-n, confirmed on bar i. Tie rule: the FIRST of equal highs is the pivot."""
    if i < 2 * n:
        return False
    c = bars[i - n].h
    for k in range(n + 1, 2 * n + 1):          # left side: strictly lower
        if not c > bars[i - k].h:
            return False
    for k in range(0, n):                       # right side: lower or equal
        if not c >= bars[i - k].h:
            return False
    if skip_inside and i - n - 1 >= 0:
        cb, pb = bars[i - n], bars[i - n - 1]
        if cb.h <= pb.h and cb.l >= pb.l:
            return False
    return True


def is_pivot_low(bars, i, n, skip_inside=False):
    if i < 2 * n:
        return False
    c = bars[i - n].l
    for k in range(n + 1, 2 * n + 1):
        if not c < bars[i - k].l:
            return False
    for k in range(0, n):
        if not c <= bars[i - k].l:
            return False
    if skip_inside and i - n - 1 >= 0:
        cb, pb = bars[i - n], bars[i - n - 1]
        if cb.h <= pb.h and cb.l >= pb.l:
            return False
    return True


def fvg_at(bars, j, d):
    """Size of a d-direction FVG whose candle 3 is bar j (0 if none)."""
    if j < 2:
        return 0.0
    if d == 1:
        g = bars[j].l - bars[j - 2].h
    else:
        g = bars[j - 2].l - bars[j].h
    return g if g > 0 else 0.0


class StructureEngine:
    def __init__(self, int_len=2, bos_mode="Close", lock_rule="IDM_RECENT", disc_level=0.50,
                 require_valid_a=False, mss_fvg_atr=0.25, spread=0.20, min_swing_atr=0.0,
                 skip_inside=False, reset_bars=None, reset_crosses=4, max_piv=50, cap=300):
        self.n = int_len
        self.bos_mode = bos_mode
        self.lock_rule = lock_rule
        self.disc = disc_level
        self.require_valid_a = require_valid_a
        self.mss_fvg_atr = mss_fvg_atr
        self.spread = spread
        self.min_swing_atr = min_swing_atr
        self.skip_inside = skip_inside
        self.reset_bars = reset_bars
        self.reset_crosses = reset_crosses
        self.max_piv = max_piv
        self.cap = cap
        self.bars = []
        self.atrs = []
        self.hi = []      # internal pivot highs: dict(lvl, t, bi, cbi, broken)
        self.lo = []
        self.i_trend = 0
        self.x = 0
        self.prot = None  # dict(lvl, t, bi)
        self.cand = None
        self.idm = None
        self.locked = False
        self.maj = None
        self.pend = None  # dict(wick, bi)
        self.last_x_bi = 0
        self.crosses = 0
        self.rng_reset = None
        self.valid_a = False
        self.pend_mss = []
        self.legs = []
        self.last_piv = None
        self.new_ph = None
        self.new_pl = None
        self.events = []

    # ---------- helpers ----------
    def _atr(self, i):
        return self.atrs[i]

    def _ext(self, b, d):
        return b.h if d == 1 else b.l

    def _ctr(self, b, d):
        return b.l if d == 1 else b.h

    def extreme(self, d, from_bi, to_bi):
        """d = +1: highest high, -1: lowest low over bars [from_bi, to_bi]; earliest on ties."""
        from_bi = max(from_bi, to_bi - self.cap, 0)
        best = None
        for k in range(from_bi, to_bi + 1):
            v = self._ext(self.bars[k], d)
            if best is None or d * (v - best["lvl"]) > 0:
                best = {"lvl": v, "t": self.bars[k].t, "bi": k}
        return best

    def _mss_now(self, d_break, leg_start_bi, b_bi):
        thr = self.mss_fvg_atr * self._atr(b_bi)
        lo = max(leg_start_bi + 2, 2, b_bi - 40)
        for j in range(lo, b_bi + 1):
            if fvg_at(self.bars, j, d_break) >= thr:
                return True
        return False

    def _tmid(self, s_bi, i):
        return self.bars[(s_bi + i) // 2].t

    # ---------- main ----------
    def step(self, bar):
        self.bars.append(bar)
        i = len(self.bars) - 1
        atr = bar.atr if bar.atr is not None else 0.0
        self.atrs.append(atr)
        pen_min = max(0.05 * atr, self.spread)
        ev = []
        self.new_ph = None
        self.new_pl = None

        # deferred MSS (b+1): the FVG may complete on the bar after the break
        still = []
        for pm in self.pend_mss:
            if pm["bi"] == i - 1:
                if fvg_at(self.bars, i, pm["d"]) >= pm["thr"]:
                    ev.append(Event(MSS * pm["d"], pm["level"], pm["t0"], bar.t, 0, b=pm["t"], bi=i))
        self.pend_mss = still

        # STEP 0: pivots
        n = self.n
        if is_pivot_high(self.bars, i, n, self.skip_inside):
            p = {"lvl": self.bars[i - n].h, "t": self.bars[i - n].t, "bi": i - n, "cbi": i, "broken": False}
            opp = self.lo[-1]["lvl"] if self.lo else None
            if self.min_swing_atr <= 0 or opp is None or abs(p["lvl"] - opp) >= self.min_swing_atr * atr:
                self.hi.append(p)
                if len(self.hi) > self.max_piv:
                    self.hi.pop(0)
                if opp is not None:
                    self.legs = (self.legs + [abs(p["lvl"] - opp)])[-5:]
                self.new_ph = p
        if is_pivot_low(self.bars, i, n, self.skip_inside):
            p = {"lvl": self.bars[i - n].l, "t": self.bars[i - n].t, "bi": i - n, "cbi": i, "broken": False}
            opp = self.hi[-1]["lvl"] if self.hi else None
            if self.min_swing_atr <= 0 or opp is None or abs(p["lvl"] - opp) >= self.min_swing_atr * atr:
                self.lo.append(p)
                if len(self.lo) > self.max_piv:
                    self.lo.pop(0)
                if opp is not None:
                    self.legs = (self.legs + [abs(p["lvl"] - opp)])[-5:]
                self.new_pl = p

        # internal layer (Pine v1 logic, iTrend)
        up_break = None
        dn_break = None
        ref = next((p for p in reversed(self.hi) if not p["broken"]), None)
        if ref is not None and bar.c > ref["lvl"]:
            code = IBOS if self.i_trend == 1 else ICHOCH
            self.i_trend = 1
            for p in self.hi:              # one break per level; retire older highs the close also cleared
                if not p["broken"] and p["lvl"] < bar.c:
                    p["broken"] = True
            e = Event(code, ref["lvl"], ref["t"], bar.t, 0, b=self._tmid(ref["bi"], i), bi=i)
            if code == ICHOCH:
                leg = self.extreme(-1, ref["bi"], i)
                if self._mss_now(1, leg["bi"], i):
                    e.flags |= F_MSS
                else:
                    self.pend_mss.append({"bi": i, "d": 1, "thr": self.mss_fvg_atr * atr, "level": ref["lvl"], "t0": ref["t"], "t": bar.t})
            ev.append(e)
            up_break = ref
        ref = next((p for p in reversed(self.lo) if not p["broken"]), None)
        if ref is not None and bar.c < ref["lvl"]:
            code = IBOS if self.i_trend == -1 else ICHOCH
            self.i_trend = -1
            for p in self.lo:
                if not p["broken"] and p["lvl"] > bar.c:
                    p["broken"] = True
            e = Event(-code, ref["lvl"], ref["t"], bar.t, 0, b=self._tmid(ref["bi"], i), bi=i)
            if code == ICHOCH:
                leg = self.extreme(1, ref["bi"], i)
                if self._mss_now(-1, leg["bi"], i):
                    e.flags |= F_MSS
                else:
                    self.pend_mss.append({"bi": i, "d": -1, "thr": self.mss_fvg_atr * atr, "level": ref["lvl"], "t0": ref["t"], "t": bar.t})
            ev.append(e)
            dn_break = ref

        # external layer
        d = self.x
        if d != 0:
            self._external(bar, i, d, atr, pen_min, ev)
        else:
            self._flat(bar, i, up_break, dn_break, ev)

        # range-reset bookkeeping (STEP 6)
        if self.x != 0 and self.prot is not None:
            top = self.maj if self.locked else self.cand
            eq = (self.prot["lvl"] + top["lvl"]) / 2
            if i > 0 and (bar.c - eq) * (self.bars[i - 1].c - eq) < 0:
                self.crosses += 1
            if self.reset_bars and i - self.last_x_bi >= self.reset_bars and self.crosses >= self.reset_crosses:
                lo_p = self.prot if self.x == 1 else top
                hi_p = top if self.x == 1 else self.prot
                self.rng_reset = {"lo": lo_p["lvl"], "lo_t": lo_p["t"], "lo_bi": lo_p["bi"],
                                  "hi": hi_p["lvl"], "hi_t": hi_p["t"], "hi_bi": hi_p["bi"]}
                self.x = 0
                self.locked = False

        # flag internal CHoCHs that go against the external trend
        for e in ev:
            if e.kind == ICHOCH and self.x != 0 and e.dir != self.x:
                e.flags |= F_AGAINSTX
        ev.sort(key=lambda e: PRIORITY[e.kind])
        self.events.extend(ev)
        return ev

    def _set_x_event(self, i):
        self.last_x_bi = i
        self.crosses = 0

    def _external(self, bar, i, d, atr, pen_min, ev):
        ext = self._ext(bar, d)
        ctr = self._ctr(bar, d)
        counter = self.lo if d == 1 else self.hi       # internal pullback pivots
        # STEP 1: candidate extreme and IDM
        if not self.locked and d * (ext - self.cand["lvl"]) > 0:
            self.cand = {"lvl": ext, "t": bar.t, "bi": i}
        if not self.locked:
            if self.lock_rule in ("IDM_RECENT", "IDM_OR_DISCOUNT"):
                self.idm = next((p for p in reversed(counter)
                                 if self.prot["t"] < p["t"] < self.cand["t"]), None)
            elif self.lock_rule == "IDM_FIRST" and self.idm is None:
                self.idm = next((p for p in counter if p["cbi"] > self.last_x_bi), None)
        # STEP 2: major CHoCH (priority 1)
        if d * (bar.c - self.prot["lvl"]) < 0:
            new_prot = self.extreme(d, self.prot["bi"], i)
            e = Event(X_CHOCH * -d, self.prot["lvl"], self.prot["t"], bar.t, 0,
                      b=self._tmid(self.prot["bi"], i), bi=i)
            if self._mss_now(-d, new_prot["bi"], i):
                e.flags |= F_MSS
            else:
                self.pend_mss.append({"bi": i, "d": -d, "thr": self.mss_fvg_atr * atr,
                                      "level": self.prot["lvl"], "t0": self.prot["t"], "t": bar.t})
            ev.append(e)
            self.x = -d
            self.prot = new_prot
            self.cand = {"lvl": ctr, "t": bar.t, "bi": i}
            self.locked = False
            self.idm = None
            self.pend = None
            self.valid_a = False
            self._set_x_event(i)
            return
        elif d * (self.prot["lvl"] - ctr) >= pen_min:
            ev.append(Event(SWEEP_STRUCT * -d, self.prot["lvl"], self.prot["t"], bar.t, 1, b=ctr, bi=i))
        # STEP 3: range lock
        if not self.locked:
            lock = False
            idm_taken = self.idm is not None and d * (self.idm["lvl"] - ctr) > 0
            if self.lock_rule in ("IDM_RECENT", "IDM_FIRST"):
                lock = idm_taken
            elif self.lock_rule == "PULLBACK":
                np_ = self.new_pl if d == 1 else self.new_ph
                lock = np_ is not None and np_["t"] > self.cand["t"]
            elif self.lock_rule == "IDM_OR_DISCOUNT":
                lvl = self.prot["lvl"] + self.disc * (self.cand["lvl"] - self.prot["lvl"])
                lock = idm_taken or d * (ctr - lvl) <= 0
            if lock:
                self.locked = True
                self.maj = dict(self.cand)
                lo, hi = (self.prot["lvl"], self.maj["lvl"]) if d == 1 else (self.maj["lvl"], self.prot["lvl"])
                ev.append(Event(RANGE_LOCKED * d, lo, self.prot["t"], bar.t, 0, b=hi, bi=i))
        # STEP 4: external BOS
        if self.locked:
            had_pend = self.bos_mode == "WICK" and self.pend is not None and self.pend["bi"] == i - 1
            is_bos = False
            via_wick = False
            if d * (bar.c - self.maj["lvl"]) > 0:
                is_bos = True
            elif had_pend and d * (ext - self.pend["wick"]) > 0:
                is_bos = True
                via_wick = True
            if not is_bos:
                if had_pend:
                    ev.append(Event(SWEEP_STRUCT * d, self.maj["lvl"], self.maj["t"], bar.t, 2, b=self.pend["wick"], bi=i))
                    self.pend = None
                if d * (ext - self.maj["lvl"]) >= pen_min:
                    if self.bos_mode != "WICK":
                        ev.append(Event(SWEEP_STRUCT * d, self.maj["lvl"], self.maj["t"], bar.t, 2, b=ext, bi=i))
                    elif not had_pend:
                        self.pend = {"wick": ext, "bi": i}
            else:
                new_prot = self.extreme(-d, self.maj["bi"], i)
                lvl = self.prot["lvl"] + self.disc * (self.maj["lvl"] - self.prot["lvl"])
                valid_a = d * (new_prot["lvl"] - lvl) <= 0
                if self.require_valid_a and not valid_a:
                    self.cand = {"lvl": ext, "t": bar.t, "bi": i}
                    self.locked = False
                else:
                    flags = (F_VALIDA if valid_a else 0) | (F_VIAWICK if via_wick else 0) | \
                            (F_GAPBREAK if d * (bar.o - self.maj["lvl"]) > 0 else 0)
                    ev.append(Event(X_BOS * d, self.maj["lvl"], self.maj["t"], bar.t, flags,
                                    b=self._tmid(self.maj["bi"], i), bi=i))
                    self.prot = new_prot
                    self.cand = {"lvl": ext, "t": bar.t, "bi": i}
                    self.locked = False
                    self.idm = None
                    self.pend = None
                    self.valid_a = valid_a
                    self._set_x_event(i)

    def _flat(self, bar, i, up_break, dn_break, ev):
        """xTrend == 0: bootstrap from the first internal break, or BOS out of a reset range."""
        r = self.rng_reset
        if r is not None:
            if bar.c > r["hi"]:
                ev.append(Event(X_BOS, r["hi"], r["hi_t"], bar.t, 0, b=self._tmid(r["hi_bi"], i), bi=i))
                self.x = 1
                self.prot = self.extreme(-1, r["hi_bi"], i)
                self.cand = {"lvl": bar.h, "t": bar.t, "bi": i}
            elif bar.c < r["lo"]:
                ev.append(Event(-X_BOS, r["lo"], r["lo_t"], bar.t, 0, b=self._tmid(r["lo_bi"], i), bi=i))
                self.x = -1
                self.prot = self.extreme(1, r["lo_bi"], i)
                self.cand = {"lvl": bar.l, "t": bar.t, "bi": i}
            if self.x != 0:
                self.rng_reset = None
                self.locked = False
                self.idm = None
                self.pend = None
                self._set_x_event(i)
            return
        if up_break is not None:
            self.x = 1
            self.prot = self.extreme(-1, up_break["bi"], i)
            self.cand = {"lvl": bar.h, "t": bar.t, "bi": i}
        elif dn_break is not None:
            self.x = -1
            self.prot = self.extreme(1, dn_break["bi"], i)
            self.cand = {"lvl": bar.l, "t": bar.t, "bi": i}
        if self.x != 0:
            self.locked = False
            self.idm = None
            self._set_x_event(i)

    # ---------- Rulebook 3 outputs ----------
    def range(self):
        """(lo, hi, locked, valid_a, start_t) or None."""
        if self.x == 0:
            r = self.rng_reset
            return None if r is None else (r["lo"], r["hi"], True, False, min(r["lo_t"], r["hi_t"]))
        top = self.maj if self.locked else self.cand
        if self.x == 1:
            return (self.prot["lvl"], top["lvl"], self.locked, self.valid_a, self.prot["t"])
        return (top["lvl"], self.prot["lvl"], self.locked, self.valid_a, self.prot["t"])


def range_pos(price, lo, hi):
    return (price - lo) / (hi - lo)


def location_tags(mt, lo, hi, ote_lo=0.62, ote_hi=0.79):
    """Rulebook 3 zone tags from the zone's 50% line (MT)."""
    p = range_pos(mt, lo, hi)
    return {
        "discount": p <= 0.50,
        "premium": p >= 0.50,
        "ote_long": (1 - ote_hi) <= p <= (1 - ote_lo),
        "ote_short": ote_lo <= p <= ote_hi,
    }
