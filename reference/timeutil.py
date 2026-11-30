"""Rulebook 11: New York killzones, gold-day roll, PHT display, news blackout."""
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")
PH = ZoneInfo("Asia/Manila")

KZ_ASIA = "2000-0000"
KZ_LONDON = "0200-0500"
KZ_NYAM = "0700-1000"


def ms(dt):
    return int(dt.timestamp() * 1000)


def ny(y, mo, d, h=0, mi=0):
    return datetime(y, mo, d, h, mi, tzinfo=NY)


def to_ph(t_ms):
    return datetime.fromtimestamp(t_ms / 1000, tz=timezone.utc).astimezone(PH)


def to_ny(t_ms):
    return datetime.fromtimestamp(t_ms / 1000, tz=timezone.utc).astimezone(NY)


def fmt_ph(t_ms, f="%H:%M"):
    return to_ph(t_ms).strftime(f)


def in_session(t_ms, sess):
    """Same rule as Pine's time(tf, sess, "America/New_York"): start inclusive, end exclusive; wraps midnight."""
    a, b = sess.split("-")
    s = int(a[:2]) * 60 + int(a[2:])
    e = int(b[:2]) * 60 + int(b[2:])
    d = to_ny(t_ms)
    m = d.hour * 60 + d.minute
    if s < e:
        return s <= m < e
    return m >= s or m < e


def gold_day_key(t_ms):
    """Gold trading day: a bar opening at or after 17:00 NY belongs to the next day (Pine: dayofmonth(time + 7h, NY))."""
    d = to_ny(t_ms + 7 * 3_600_000)
    return (d.year, d.month, d.day)


def gold_day_end(t_ms):
    """Next 17:00 NY at or after t."""
    d = to_ny(t_ms)
    end = d.replace(hour=17, minute=0, second=0, microsecond=0)
    if d >= end:
        end = (d + timedelta(days=1)).replace(hour=17, minute=0, second=0, microsecond=0)
    return ms(end)


def parse_news(text):
    """'21:30, 23:00' -> list of minutes after midnight PHT (invalid parts ignored)."""
    out = []
    for part in text.replace(";", ",").split(","):
        p = part.strip()
        if ":" not in p:
            continue
        h, m = p.split(":", 1)
        if h.strip().isdigit() and m.strip().isdigit():
            hh, mm = int(h), int(m)
            if 0 <= hh < 24 and 0 <= mm < 60:
                out.append(hh * 60 + mm)
    return out


def news_minutes_away(t_ms, news_min):
    """Signed minutes from now to the news time on the same PHT clock (wraps midnight to the nearest)."""
    d = to_ph(t_ms)
    now = d.hour * 60 + d.minute
    diff = news_min - now
    if diff > 720:
        diff -= 1440
    if diff < -720:
        diff += 1440
    return diff


def in_news_blackout(t_ms, news_list, buf=30):
    return any(abs(news_minutes_away(t_ms, n)) <= buf for n in news_list)


def news_before(t_ms, news_list, buf=30):
    """C6: within buf minutes BEFORE a news time (or at it)."""
    return any(0 <= news_minutes_away(t_ms, n) <= buf for n in news_list)
