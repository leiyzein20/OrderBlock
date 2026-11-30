"""News list parser (Section 10.6). Mirrors the Pine parser that runs once on the first bar.

Format, one event per line, New York time:  YYYY-MM-DD HH:MM NAME TIER [?]
TIER = 1, 2 or F (FOMC). '?' marks an unconfirmed date. Lines starting with # are comments.
"""
from dataclasses import dataclass
from datetime import datetime, timedelta

from .timeutil import NY

BUFFERS = {"newsPre1": 30, "newsPost1": 30, "fomcPre": 30, "fomcPost": 60, "newsPre2": 15, "newsPost2": 15}


@dataclass
class NewsEvent:
    t: datetime
    tier: int          # 1, 2 or 3 (= FOMC)
    name: str
    unconfirmed: bool
    block_from: datetime
    block_to: datetime


def buffers(tier, b=BUFFERS):
    if tier == 1:
        return b["newsPre1"], b["newsPost1"]
    if tier == 3:
        return b["fomcPre"], b["fomcPost"]
    return b["newsPre2"], b["newsPost2"]


def parse_line(raw):
    """Returns (dt_ny, name, tier, unconfirmed) or None when the line is invalid. Comments/blank -> 'skip'."""
    tk = [w for w in raw.split(" ") if w]
    if not tk or tk[0].startswith("#"):
        return "skip"
    if not (len(tk) == 4 or (len(tk) == 5 and tk[4] == "?")):
        return None
    ds, hs, name, ts = tk[0], tk[1], tk[2], tk[3]
    tier = {"1": 1, "2": 2, "F": 3}.get(ts, 0)
    if tier == 0 or len(ds) != 10 or len(hs) != 5 or ds[4] != "-" or ds[7] != "-" or hs[2] != ":":
        return None
    try:
        y, mo, d = int(ds[0:4]), int(ds[5:7]), int(ds[8:10])
        hh, mi = int(hs[0:2]), int(hs[3:5])
    except ValueError:
        return None
    if not (1 <= mo <= 12 and 1 <= d <= 31 and 0 <= hh <= 23 and 0 <= mi <= 59):
        return None
    try:
        dt = datetime(y, mo, d, hh, mi, tzinfo=NY)
    except ValueError:          # e.g. 30 February (Pine: day-of-month round trip check)
        return None
    return dt, name, tier, len(tk) == 5


def parse(text, adhoc=(), b=BUFFERS, cap=200):
    """Returns (events sorted by time, bad line count)."""
    events, bad = [], 0
    for raw in text.split("\n"):
        r = parse_line(raw)
        if r == "skip":
            continue
        if r is None:
            bad += 1
            continue
        dt, name, tier, q = r
        pre, post = buffers(tier, b)
        events.append(NewsEvent(dt, tier, name, q, dt - timedelta(minutes=pre), dt + timedelta(minutes=post)))
    for k, dt in enumerate(adhoc, 1):
        if dt is not None:
            pre, post = buffers(1, b)
            events.append(NewsEvent(dt, 1, f"AD-HOC {k}", False, dt - timedelta(minutes=pre), dt + timedelta(minutes=post)))
    events.sort(key=lambda e: e.t)
    return events[:cap], bad


def state_at(events, now, warn_min=60):
    """(block event or None, next event within the warning window or None, stale flag)."""
    block = next((e for e in events if e.block_from <= now < e.block_to), None)
    nxt = next((e for e in events if e.block_from > now), None)
    soon = nxt if nxt is not None and (nxt.block_from - now) <= timedelta(minutes=warn_min) else None
    upcoming = [e for e in events if e.block_to > now]
    stale = not upcoming or upcoming[0].t > now + timedelta(days=7)
    return block, soon, stale


def valid_through(events):
    return events[-1].t.strftime("%d %b %Y") if events else "—"
