"""Python twin of f_zoneEngine(): structure + order blocks + fair value gaps on the zone timeframe.

Emits events in the same order and with the same fields the Pine indicator writes to Pine Logs:
  (code, event bar time, a, b, t0)
code: +/-1 X_BOS, 2 X_CHOCH, 3 iBOS, 4 iCHOCH, 5 MSS, 6 RANGE_LOCKED, 7 SWEEP, 10 OB, 20 FVG
"""
from reference.bars import wilder_atr
from reference.structure import StructureEngine, X_BOS, X_CHOCH, IBOS, ICHOCH, F_GAPBREAK
from reference.ob import find_ob

EV_OB, EV_FVG = 10, 20


class ZoneEngine:
    def __init__(self, ob_fvg_min=0.25, **structure_kw):
        self.se = StructureEngine(**structure_kw)
        self.ob_fvg_min = ob_fvg_min
        self.deferred = {1: None, -1: None}
        self.bars = []

    def run(self, bars):
        """bars: list of Bar without ATR; ATR(14) is computed like ta.atr. Returns the event list."""
        atrs = wilder_atr(bars, 14)
        out = []
        for i, b in enumerate(bars):
            b.atr = atrs[i] if atrs[i] is not None else (b.h - b.l)
            out += self.step(b)
        return out

    def step(self, b):
        se = self.se
        evs = se.step(b)
        i = len(se.bars) - 1
        atr = b.atr
        out = []
        brk = {1: None, -1: None}
        for e in evs:
            out.append((e.code, b.t, e.level, e.b, e.t0))
            if e.kind in (X_BOS, X_CHOCH, IBOS, ICHOCH):
                ext = e.kind in (X_BOS, X_CHOCH)
                s_bi = self._swing_bar(e)
                cur = brk[e.dir]
                if s_bi is not None and (cur is None or (ext and not cur[1])):
                    brk[e.dir] = (s_bi, ext)
        # order blocks: last bar's deferred searches first, then this bar's breaks
        for d in (1, -1):
            df = self.deferred[d]
            if df is not None:
                z = find_ob(se.bars, i - 1, df[0], d, se.atrs[i - 1], fvg_min_atr=self.ob_fvg_min, include_next=True)
                if z is not None:
                    out.append((d * EV_OB, b.t, z["top"], z["bot"], se.bars[z["left_bi"]].t))
                self.deferred[d] = None
        for d in (1, -1):
            if brk[d] is None:
                continue
            z = find_ob(se.bars, i, brk[d][0], d, atr, fvg_min_atr=self.ob_fvg_min, include_next=False)
            if z is not None:
                out.append((d * EV_OB, b.t, z["top"], z["bot"], se.bars[z["left_bi"]].t))
            elif self._has_ob_candle(i, brk[d][0], d):
                self.deferred[d] = (brk[d][0], brk[d][1])
        # fair value gaps (candle 1 = 2 bars ago)
        if i >= 2:
            c1 = se.bars[i - 2]
            if b.l > c1.h and b.l - c1.h >= self.ob_fvg_min * atr:
                out.append((EV_FVG, b.t, b.l, c1.h, c1.t))
            elif b.h < c1.l and c1.l - b.h >= self.ob_fvg_min * atr:
                out.append((-EV_FVG, b.t, c1.l, b.h, c1.t))
        return out

    def _swing_bar(self, e):
        for k in range(len(self.se.bars) - 1, -1, -1):
            if self.se.bars[k].t == e.t0:
                return k
        return None

    def _has_ob_candle(self, b, s_bi, d):
        """Pine defers only when an opposite-colour candle exists but its gap may complete on the next bar."""
        bars = self.se.bars
        lim = min(b - s_bi, 40)
        L = b
        for k in range(b, b - lim - 1, -1):
            if (bars[k].l < bars[L].l) if d == 1 else (bars[k].h > bars[L].h):
                L = k
        down = (lambda x: x.c < x.o) if d == 1 else (lambda x: x.c > x.o)
        return down(bars[L]) or any(L - k >= 0 and down(bars[L - k]) for k in range(1, 4))
