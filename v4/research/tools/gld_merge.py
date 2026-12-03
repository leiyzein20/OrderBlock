#!/usr/bin/env python3
"""Merge Twelve Data GLD (SPDR Gold Shares ETF) intraday dumps into one UTC CSV with volume.

Input: JSON files saved by the Claude Code harness when a Twelve Data MCP ``get_time_series`` response was too large to
return inline. Each file is ``{"result": "<csv>"}``, semicolon separated, header ``datetime;open;high;low;close;volume``,
newest row first. GLD timestamps are America/New_York wall-clock time (the exchange's time zone); regular hours only
(09:30-15:55 bar opens, ``prepost`` off).

Processing: parse, convert New York time to UTC (zoneinfo, DST aware), drop duplicate UTC times (overlapping chunks),
sort ascending, write time_utc,open,high,low,close,volume. Files are recognised by the header (volume column) and by
GLD's price level (< $1,000, so XAU/USD dumps are never mixed in) and by the bar spacing (``--minutes``).

Usage: python3 gld_merge.py --minutes 5 -o ../data/gld_m5_utc.csv FILE ...
"""
from __future__ import annotations

import argparse
import json
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

NY = ZoneInfo("America/New_York")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--minutes", type=int, required=True)
    ap.add_argument("-o", required=True)
    ap.add_argument("files", nargs="+")
    a = ap.parse_args()
    rows, used = {}, 0
    for p in a.files:
        txt = json.load(open(p, encoding="utf-8"))["result"].strip().split("\n")
        if txt[0] != "datetime;open;high;low;close;volume" or len(txt) < 3:
            continue
        first = txt[1].split(";")
        if float(first[4]) > 1000:
            continue
        t0 = datetime.strptime(txt[1][:19], "%Y-%m-%d %H:%M:%S")
        t1 = datetime.strptime(txt[2][:19], "%Y-%m-%d %H:%M:%S")
        if (t0 - t1).total_seconds() % (a.minutes * 60) or (t0 - t1).total_seconds() > a.minutes * 60 * 2:
            continue
        used += 1
        for line in txt[1:]:
            d, o, h, l, c, v = line.split(";")
            u = datetime.strptime(d[:19], "%Y-%m-%d %H:%M:%S").replace(tzinfo=NY).astimezone(timezone.utc)
            rows[u] = (o, h, l, c, v)
    with open(a.o, "w") as fh:
        fh.write("time_utc,open,high,low,close,volume\n")
        for u in sorted(rows):
            fh.write(u.strftime("%Y-%m-%dT%H:%M:%SZ") + "," + ",".join(rows[u]) + "\n")
    ks = sorted(rows)
    print(f"files used {used}, rows {len(rows)}, {ks[0]} -> {ks[-1]}")


if __name__ == "__main__":
    main()
