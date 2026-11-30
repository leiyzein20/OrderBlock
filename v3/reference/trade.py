"""Trade state machine (Section 10.9). Mirrors method step() in XAU_SMC_v3.pine bar by bar.

Bid chart: longs exit at bid (high / low), shorts exit at ask (high + spread / low + spread).
Pessimistic order on each bar: stop first, then TP1, TP2, TP3, then the 16:55 NY day end.
States: 0 PENDING 1 OPEN 2 TP1_HIT 3 TP2_HIT | 10 CLOSED_TP1 11 CLOSED_TP2 12 CLOSED_TP3 13 CLOSED_SL
        14 CLOSED_BE 15 CLOSED_DAYEND 16 CANCELLED 17 MISSED_AMBIGUOUS
"""
from dataclasses import dataclass, field

NAMES = {0: "PENDING", 1: "OPEN", 2: "TP1_HIT", 3: "TP2_HIT", 10: "CLOSED_TP1", 11: "CLOSED_TP2", 12: "CLOSED_TP3",
         13: "CLOSED_SL", 14: "CLOSED_BE", 15: "CLOSED_DAYEND", 16: "CANCELLED", 17: "MISSED_AMBIGUOUS"}


@dataclass
class Pos:
    dir: int
    entry: float
    sl: float
    tp1: float
    tp2: float
    tp3: float
    lots: float = 0.01
    plan: int = 2
    q1: float = 0.0
    q2: float = 0.0
    q3: float = 0.0
    is_limit: bool = False
    spread: float = 0.30
    oz: float = 100.0
    commission: float = 0.0
    be_mode: str = "ALERT_ONLY"
    max_pending: int = 12
    st: int = 1
    left: float = None
    bankR: float = 0.0
    bankUSD: float = 0.0
    be_active: bool = False
    be_pend: bool = False
    run_stop: float = 0.0
    bars_p: int = 0
    mfe: float = 0.0
    mae: float = 0.0
    retest: bool = False
    same: bool = False
    why: str = ""
    grossR: float = None
    resR: float = None
    resUSD: float = None
    events: list = field(default_factory=list)

    def __post_init__(self):
        if self.left is None:
            self.left = self.lots
        if self.is_limit:
            self.st = 0

    @property
    def R(self):
        return self.dir * (self.entry - self.sl)

    def _bank(self, q, px):
        qq = min(q, self.left)
        self.bankR += qq / self.lots * self.dir * (px - self.entry) / self.R
        self.bankUSD += qq * self.oz * self.dir * (px - self.entry)
        self.left -= qq

    def step(self, high, low, close, cancel="", day_end=False):
        d = self.dir
        fav = high if d == 1 else low + self.spread
        adv = low if d == 1 else high + self.spread
        xc, xp = 0, None
        if self.st == 0:
            self.bars_p += 1
            fill = low <= self.entry - self.spread if d == 1 else high >= self.entry
            tgt = d * (fav - self.tp2) >= 0
            stp = d * (adv - self.sl) <= 0
            c2 = cancel or ("C5 MAX_BARS" if self.bars_p > self.max_pending else "")
            if not c2 and not fill and tgt:
                c2 = "C1 TARGET_FIRST"
            if c2:
                self.st, self.why, self.resR, self.resUSD, self.grossR = 16, c2, 0.0, 0.0, 0.0
                self.events.append("CANCEL " + c2)
            elif fill:
                if stp:
                    self.same, xc, xp = True, 13, self.sl
                elif tgt:
                    self.st, self.same, self.resR, self.resUSD, self.grossR = 17, True, 0.0, 0.0, 0.0
                    self.events.append("MISSED_AMBIGUOUS")
                else:
                    self.st = 1
                    self.events.append("FILLED")
        elif self.st <= 3:
            if self.be_pend:
                self.be_active, self.be_pend = True, False
            cs = self.entry if self.be_active else self.run_stop if self.run_stop else self.sl
            self.mfe = max(self.mfe, d * (fav - self.entry) / self.R)
            self.mae = max(self.mae, d * (self.entry - adv) / self.R)
            if d * (adv - cs) <= 0:
                xc, xp = (14 if self.be_active else 13), cs
                self.same = d * (fav - self.tp1) >= 0
            else:
                if self.st == 1 and d * (fav - self.tp1) >= 0:
                    self.st = 2
                    self.events.append("TP1_HIT")
                    if self.plan in (4, 5):
                        self._bank(self.q1, self.tp1)
                    if self.plan == 1:
                        xc, xp = 10, self.tp1
                    if self.be_mode == "AUTO_AT_TP1":
                        self.be_pend = True
                if xc == 0 and self.st == 2 and d * (fav - self.tp2) >= 0:
                    self.st = 3
                    self.events.append("TP2_HIT")
                    if self.plan in (2, 4):
                        xc, xp = 11, self.tp2
                    if self.plan == 5:
                        self._bank(self.q2, self.tp2)
                if xc == 0 and self.st == 3 and d * (fav - self.tp3) >= 0:
                    xc, xp = 12, self.tp3
                if xc == 0 and day_end:
                    xc, xp = 15, close
                if self.st >= 2 and d * (adv - self.entry) <= 0:
                    self.retest = True
        if xc:
            self._bank(self.left, xp)
            self.st = xc
            self.grossR = self.bankR
            self.resR = self.bankR - self.spread / self.R
            self.resUSD = self.bankUSD - self.lots * self.oz * self.spread - self.lots * self.commission
            self.events.append(NAMES[xc])
        return self.st

    @property
    def closed(self):
        return self.st >= 10
