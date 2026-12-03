#!/usr/bin/env python3
"""Build a US high-impact news calendar (UTC) for 2023-2026 from official sources.

* FRED release calendar pages (fred.stlouisfed.org/releases/calendar?rid=..&y=..): date and time of each release,
  shown in US Central time (FRED is in St. Louis); converted to UTC with zoneinfo.
  FRED's calendar starts in January 2025; for 2023-2024 the release dates come from ALFRED
  (alfred.stlouisfed.org/release/downloaddates?rid=..&ff=txt, dates only), stamped at the standard 08:30 New York
  release time of these reports. ALFRED also lists a few extra data vintages (revisions, corrections); their count is
  printed by comparing ALFRED with FRED over 2025.
* Federal Reserve FOMC calendar page (www.federalreserve.gov/monetarypolicy/fomccalendars.htm and the historical
  pages): the second day of each meeting; the statement is released at 14:00 New York time.

Writes data/news_utc.csv: time_utc,event. Polite: one request a second, curl with its default settings.
Usage: python3 news_calendar.py [-o OUT]
"""
from __future__ import annotations

import argparse
import html
import os
import re
import subprocess
import time
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

CT, NY = ZoneInfo("America/Chicago"), ZoneInfo("America/New_York")
RELEASES = {50: "NFP", 10: "CPI", 46: "PPI", 53: "GDP", 54: "PCE", 9: "RETAIL"}
YEARS = (2023, 2024, 2025, 2026)
MON = "January|February|March|April|May|June|July|August|September|October|November|December"
HERE = os.path.dirname(os.path.abspath(__file__))


def get(url):
    """curl with its default settings (Python's urllib connection was dropped by the site)."""
    time.sleep(1.0)
    r = subprocess.run(["curl", "-sS", "--fail", "--max-time", "60", url], capture_output=True, check=True)
    return r.stdout.decode("utf-8", "replace")


def fred(rid, y, name):
    t = re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", get(
        f"https://fred.stlouisfed.org/releases/calendar?rid={rid}&y={y}"))))
    out = []
    for d, tm in re.findall(rf"((?:{MON}) \d{{1,2}}, {y}) Updated (\d{{1,2}}:\d{{2}} [ap]m)", t):
        dt = datetime.strptime(d + " " + tm, "%B %d, %Y %I:%M %p").replace(tzinfo=CT)
        out.append((dt.astimezone(timezone.utc), name))
    return out


def alfred(rid, name):
    t = get(f"https://alfred.stlouisfed.org/release/downloaddates?rid={rid}&ff=txt")
    return [(datetime.strptime(d + " 08:30", "%Y-%m-%d %H:%M").replace(tzinfo=NY).astimezone(timezone.utc), name)
            for d in re.findall(r"^(20\d\d-\d\d-\d\d)\s*$", t, re.M)]


def fomc():
    out = []
    pages = ["https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"] + [
        f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm" for y in (2023,)]
    for url in pages:
        try:
            s = get(url)
        except Exception as e:                      # historical page may not exist yet for a recent year
            print("skip", url, e)
            continue
        for block in re.split(r'<div class="panel panel-default">', s)[1:]:
            ym = re.search(r"(\d{4}) FOMC Meetings", block)
            if not ym:
                continue
            y = int(ym.group(1))
            for mon, days in re.findall(r'fomc-meeting__month[^>]*>\s*<strong>([A-Za-z/]+)</strong>.*?'
                                        r'fomc-meeting__date[^>]*>([^<]+)<', block, re.S):
                days = days.strip()
                if "notation" in days.lower() or "unscheduled" in days.lower():
                    continue
                m2 = mon.split("/")[-1]
                d2 = re.findall(r"\d{1,2}", days)
                if not d2:
                    continue
                dt = datetime.strptime(f"{m2[:3]} {d2[-1]} {y} 14:00", "%b %d %Y %H:%M").replace(tzinfo=NY)
                out.append((dt.astimezone(timezone.utc), "FOMC"))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", default=os.path.normpath(os.path.join(HERE, "..", "data", "news_utc.csv")))
    a = ap.parse_args()
    ev = []
    for rid, name in RELEASES.items():
        fr = [e for y in (2025, 2026) for e in fred(rid, y, name)]
        al = alfred(rid, name)
        fd = {t.date() for t, _ in fr}
        a25 = {t.date() for t, _ in al if t.year == 2025}
        old = [e for e in al if e[0].year in (2023, 2024)]
        print(f"{name}: FRED 2025-26 {len(fr)}, ALFRED 2023-24 {len(old)}; 2025 check: ALFRED {len(a25)} dates, "
              f"{len(a25 - fd)} not in FRED, {len({d for d in fd if d.year == 2025} - a25)} FRED-only")
        ev += fr + old
    f = fomc()
    print("FOMC", len(f))
    ev = sorted(set(ev + f))
    with open(a.o, "w") as fh:
        fh.write("time_utc,event\n")
        for t, n in ev:
            fh.write(t.strftime("%Y-%m-%dT%H:%M:%SZ") + "," + n + "\n")
    print("events", len(ev), "->", a.o)


if __name__ == "__main__":
    main()
