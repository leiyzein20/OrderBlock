"""Rulebook 10: FVG detection, states and the respect/disrespect cue.

Bearish gaps are handled by mirroring prices (x -> -x), so one bullish state machine
serves both directions. The Pine version does the same with a direction multiplier.
"""

UNTOUCHED, TAPPED, RESPECTED, CE_LOST, INVERTED, IFVG_RESPECTED, IFVG_FAILED = range(7)
NAMES = ["UNTOUCHED", "TAPPED", "RESPECTED", "CE_LOST", "INVERTED", "IFVG_RESPECTED", "IFVG_FAILED"]


def detect(b1, b3, atr, min_atr=0.25):
    """(dir, top, bot) for an FVG with candle 1 = b1 and candle 3 = b3, or None. Size must be >= min_atr*ATR."""
    if b3.l > b1.h and b3.l - b1.h >= min_atr * atr:
        return (1, b3.l, b1.h)
    if b3.h < b1.l and b1.l - b3.h >= min_atr * atr:
        return (-1, b1.l, b3.h)
    return None


class FVG:
    def __init__(self, d, top, bot, respect_bars=3):
        self.d, self.top, self.bot = d, top, bot
        self.ce = (top + bot) / 2
        self.state = UNTOUCHED
        self.rb = respect_bars
        self.n = 0
        self.reentered = False
        self.clean = True

    def update(self, b):
        """Feed one closed bar after creation. Returns the cue fired on this bar: +1, -1 or 0."""
        d = self.d
        # mirrored values: for a bearish gap every price is negated
        hi, lo, c = (b.h, b.l, b.c) if d == 1 else (-b.l, -b.h, -b.c)
        top, bot, ce = (self.top, self.bot, self.ce) if d == 1 else (-self.bot, -self.top, -self.ce)
        s = self.state
        if s in (RESPECTED, IFVG_RESPECTED, IFVG_FAILED):
            if s == RESPECTED and c < bot:
                self.state = INVERTED
                self.reentered = False
            return 0
        if s == INVERTED:
            if c > top:
                self.state = IFVG_FAILED
                return 0
            if not self.reentered and hi >= bot:
                self.reentered = True
                self.n = 0
                self.clean = True
            if self.reentered:
                if c > ce:
                    self.clean = False
                if self.clean and c < bot and self.n <= self.rb:
                    self.state = IFVG_RESPECTED
                    return -d
                self.n += 1
            return 0
        if c < bot:                                   # body close through the far edge
            self.state = INVERTED
            self.reentered = False
            return 0
        if s == UNTOUCHED:
            if lo <= top:
                self.state = TAPPED
                self.n = 0
            else:
                return 0
        if self.state == TAPPED:
            if c < ce:
                self.state = CE_LOST
            elif c > top and self.n <= self.rb:
                self.state = RESPECTED
                return d
            self.n += 1
        return 0
