"""Time module of XAU SMC v3 (Section 10.1-10.2): gold day, session windows, killzones, PHT display.

Mirrors the Pine helpers f_hm, f_in, f_mny, f_gd, f_at, f_kz. Times are timezone-aware datetimes or
UNIX milliseconds; every rule uses an explicit IANA zone (G15).
"""
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
PHT = ZoneInfo("Asia/Manila")
TKY = ZoneInfo("Asia/Tokyo")
LDN = ZoneInfo("Europe/London")

# default session strings (names binding, Section 15)
DEFAULTS = {
    "asiaSess": ("0900-1800", TKY),
    "lonSess": ("0800-1700", LDN),
    "nySess": ("0800-1700", NY),
    "kzAsia": ("2000-0000", NY),
    "kzLondon": ("0200-0500", NY),
    "kzNYAM": ("0700-1000", NY),
    "kzLC": ("1000-1200", NY),
    "rollBlock": ("1655-1805", NY),
}


def hm(s, off):
    """f_hm: minutes of day from 'HHMM' at offset off (0 = start, 5 = end)."""
    return int(s[off:off + 2]) * 60 + int(s[off + 2:off + 4])


def in_window(m, s, e):
    """f_in: minute-of-day m inside [s, e); overnight windows wrap (e <= s)."""
    return (s <= m < e) if s < e else (m >= s or m < e)


def minute_of_day(dt, tz):
    t = dt.astimezone(tz)
    return t.hour * 60 + t.minute


def in_session(dt, name):
    s, tz = DEFAULTS[name]
    return in_window(minute_of_day(dt, tz), hm(s, 0), hm(s, 5))


def gold_day(dt):
    """f_gd: the gold day key. 17:00 New York becomes 00:00 after a +7 h shift."""
    t = (dt + timedelta(hours=7)).astimezone(NY)
    return t.year * 10000 + t.month * 100 + t.day


def gold_day_dom(dt):
    """Prompt 10.1 form: dayofmonth(t + 7h, NY)."""
    return (dt + timedelta(hours=7)).astimezone(NY).day


def kz_id(dt, use_london_close=False):
    """f_kz: 1 London KZ, 2 NY AM KZ, 3 London Close (if enabled), 0 none."""
    if in_session(dt, "kzLondon"):
        return 1
    if in_session(dt, "kzNYAM"):
        return 2
    if use_london_close and in_session(dt, "kzLC"):
        return 3
    return 0


def at_local(dt, tz, minute):
    """f_at: the instant at minute-of-day `minute` on the local calendar date of dt in tz."""
    d = dt.astimezone(tz)
    return datetime(d.year, d.month, d.day, minute // 60, minute % 60, tzinfo=tz)


def window_pht(day_dt, name):
    """(start, end) of a session window for the local date of day_dt, formatted HH:MM in PHT."""
    s, tz = DEFAULTS[name]
    ts = at_local(day_dt, tz, hm(s, 0))
    te = at_local(day_dt, tz, hm(s, 5))
    if te <= ts:
        te = te + timedelta(days=1)
    return ts.astimezone(PHT).strftime("%H:%M"), te.astimezone(PHT).strftime("%H:%M")


def next_start_pht(now, name):
    """f_kzStart: next start of a NY-time window after `now`, in PHT."""
    s, tz = DEFAULTS[name]
    ts = at_local(now, tz, hm(s, 0))
    if ts <= now:
        ts = ts + timedelta(days=1)
    return ts.astimezone(PHT).strftime("%H:%M")


def pht(dt):
    return dt.astimezone(PHT).strftime("%H:%M")
