"""Bar builders for fixtures."""
from reference.bars import Bar

STEP15 = 900_000


def path(start_bi, closes, start_open, wick=0.4, atr=6.0, step=STEP15):
    """Bars whose open = previous close; h/l = body +/- wick."""
    out = []
    o = start_open
    for k, c in enumerate(closes):
        out.append(Bar(o, max(o, c) + wick, min(o, c) - wick, c, (start_bi + k) * step, atr))
        o = c
    return out


def bar(bi, o, h, l, c, atr=6.0, step=STEP15):
    return Bar(o, h, l, c, bi * step, atr)


def seed(engine, bars):
    """Put history bars into an engine without stepping (state is injected afterwards)."""
    engine.bars = list(bars)
    engine.atrs = [b.atr for b in bars]


def piv(bars, bi, kind, cbi=None):
    lvl = bars[bi].l if kind == "lo" else bars[bi].h
    return {"lvl": lvl, "t": bars[bi].t, "bi": bi, "cbi": cbi if cbi is not None else bi + 2, "broken": False}


def node(bars, bi, kind):
    lvl = bars[bi].l if kind == "lo" else bars[bi].h
    return {"lvl": lvl, "t": bars[bi].t, "bi": bi}
