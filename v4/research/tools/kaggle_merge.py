#!/usr/bin/env python3
"""Convert the Kaggle XAUUSD history (novandraanugrah/xauusd-gold-price-historical-data-2004-2024, version 11) to a UTC
CSV with volume.

Input: ``XAU_5m_data.csv`` or ``XAU_1m_data.csv`` from that dataset: semicolon separated, header
``Date;Open;High;Low;Close;Volume``, ``Date`` like ``2023.12.11 16:55``. The timestamps are broker server time,
which is New York wall-clock time + 7 hours all year (UTC+2 in the northern winter, UTC+3 in summer; checked by
matching closes to the Twelve Data XAU/USD M5 history, see data/README.md). Volume is broker tick volume.

Processing: New York time = server time - 7 h, then New York -> UTC with zoneinfo (US daylight saving changes fall
on Sunday 02:00 New York, when gold is closed). Bars are dropped from Friday 17:00 to Sunday 18:00 New York and in
the daily 17:00-17:59 break, as in td_merge.py. Duplicate UTC times keep the last row. Only bars whose UTC time is in
[--start, --end) are written. Output columns: time_utc,open,high,low,close,volume.

Usage: python3 kaggle_merge.py --start 2009-11-01 --end 2023-12-12 -o ../data/kaggle_m5_utc.csv XAU_5m_data.csv
"""
from __future__ import annotations

import argparse
import csv
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def closed(ny: datetime) -> bool:
    m = ny.hour * 60 + ny.minute
    wd = ny.weekday()                      # Monday 0 ... Sunday 6
    if 17 * 60 <= m < 18 * 60:
        return True
    if wd == 5 or (wd == 4 and m >= 17 * 60) or (wd == 6 and m < 18 * 60):
        return True
    return False


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--start", required=True)
    ap.add_argument("--end", required=True)
    ap.add_argument("-o", required=True)
    ap.add_argument("src")
    a = ap.parse_args()
    t0 = datetime.fromisoformat(a.start).replace(tzinfo=timezone.utc)
    t1 = datetime.fromisoformat(a.end).replace(tzinfo=timezone.utc)
    rows, dropped = {}, 0
    with open(a.src, encoding="utf-8") as fh:
        head = fh.readline().strip()
        if head != "Date;Open;High;Low;Close;Volume":
            raise SystemExit("unexpected header: " + head)
        for line in fh:
            p = line.strip().split(";")
            if len(p) != 6:
                continue
            ny = (datetime.strptime(p[0], "%Y.%m.%d %H:%M") - timedelta(hours=7)).replace(tzinfo=NY)
            ut = ny.astimezone(timezone.utc)
            if not (t0 <= ut < t1):
                continue
            if closed(ny):
                dropped += 1
                continue
            rows[ut] = p[1:]
    with open(a.o, "w", newline="", encoding="utf-8") as out:
        w = csv.writer(out)
        w.writerow(["time_utc", "open", "high", "low", "close", "volume"])
        for ut in sorted(rows):
            w.writerow([ut.strftime("%Y-%m-%dT%H:%M:%SZ")] + rows[ut])
    print(f"{a.o}: {len(rows):,} bars written, {dropped:,} closed-hours bars dropped")


if __name__ == "__main__":
    main()
