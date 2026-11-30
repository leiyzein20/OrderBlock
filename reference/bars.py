"""Bar container and small helpers shared by every engine."""
from dataclasses import dataclass, field
from typing import Optional


@dataclass
class Bar:
    o: float
    h: float
    l: float
    c: float
    t: int = 0            # open time, ms since epoch (or a synthetic counter in tests)
    atr: Optional[float] = None   # injected ATR(14) for fixtures; None = compute
    atr200: Optional[float] = None


def wilder_atr(bars, length=14):
    """ATR as Pine's ta.atr: RMA of true range. Returns a list aligned with bars."""
    out = []
    prev_close = None
    rma = None
    trs = []
    for i, b in enumerate(bars):
        tr = b.h - b.l if prev_close is None else max(b.h - b.l, abs(b.h - prev_close), abs(b.l - prev_close))
        trs.append(tr)
        if i + 1 < length:
            out.append(None)
        elif i + 1 == length:
            rma = sum(trs) / length
            out.append(rma)
        else:
            rma = (rma * (length - 1) + tr) / length
            out.append(rma)
        prev_close = b.c
    return out


def make_bars(rows, t0=0, step=900_000, atr=None):
    """rows: iterable of (o, h, l, c). Times are t0 + i*step."""
    return [Bar(o, h, l, c, t0 + i * step, atr) for i, (o, h, l, c) in enumerate(rows)]
