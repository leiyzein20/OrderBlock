#!/usr/bin/env python3
"""Merge Twelve Data XAU/USD 5min time-series dumps into one UTC CSV.

Input: JSON files saved by the Claude Code harness when a Twelve Data MCP
``get_time_series`` response was too large to return inline. Each file is
``{"result": "<csv>"}`` where the CSV is semicolon separated with header
``datetime;open;high;low;close`` (no volume), newest row first, and the
timestamps are Australia/Sydney local time.

Processing:
  1. parse every row of every file,
  2. convert the Sydney wall-clock timestamp to UTC (zoneinfo, DST aware),
  3. drop duplicates from overlapping chunks (same UTC time),
  4. sort ascending,
  5. drop bars while spot gold is closed, judged in America/New_York time:
       - Friday 17:00 to Sunday 18:00 (weekend),
       - the daily 17:00-17:59 break (Monday-Thursday).
     The timestamp is the bar open time, so a bar stamped 16:55 NY is kept
     and one stamped 17:00 NY is dropped.
  6. write time_utc,open,high,low,close (time_utc as 2026-12-01T13:05:00Z).

It then prints a verification summary (range, rows, trading days, gaps inside
trading sessions, bar-range stats) and per-chunk coverage.

Usage:
  python3 td_merge.py [-o OUT.csv] [FILE_OR_GLOB ...]
  python3 td_merge.py @chunks.txt      # one path per line
With no inputs it reads mcp-Twelve_Data-get_time_series-*.txt from the
default tool-results directory below. Prefer an explicit list: other tool
calls (other symbols or intervals) can save files with the same prefix.
"""
from __future__ import annotations

import argparse
import csv
import glob
import json
import os
import statistics
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

SYD = ZoneInfo("Australia/Sydney")
NY = ZoneInfo("America/New_York")
UTC = timezone.utc
STEP = timedelta(minutes=5)

DEFAULT_GLOB = (
    "/root/.claude/projects/-home-user-OrderBlock/"
    "af2dfee5-ddd5-505b-a56f-11a77c7df5b4/tool-results/"
    "mcp-Twelve_Data-get_time_series-*.txt"
)
HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_OUT = os.path.normpath(os.path.join(HERE, "..", "data", "xauusd_m5_utc.csv"))
HEADER = "datetime;open;high;low;close"


def expand_inputs(items: list[str]) -> list[str]:
    paths: list[str] = []
    for it in items or [DEFAULT_GLOB]:
        hits = sorted(glob.glob(it)) if any(c in it for c in "*?[") else [it]
        paths.extend(hits)
    seen, out = set(), []
    for p in paths:
        ap = os.path.abspath(p)
        if ap not in seen:
            seen.add(ap)
            out.append(ap)
    return out


def sydney_to_utc(naive: datetime, fold: int) -> datetime:
    return naive.replace(tzinfo=SYD, fold=fold).astimezone(UTC)


def read_chunk(path: str):
    """Return (rows, info). rows: list of (utc_dt, open, high, low, close) strings."""
    with open(path, encoding="utf-8") as fh:
        payload = json.load(fh)
    text = payload["result"] if isinstance(payload, dict) else payload
    lines = [ln for ln in text.strip().splitlines() if ln.strip()]
    if not lines or lines[0].strip() != HEADER:
        raise ValueError(f"unexpected content: {text[:200]!r}")
    parsed = []
    for ln in lines[1:]:
        parts = ln.strip().split(";")
        if len(parts) != 5:
            raise ValueError(f"bad row {ln!r}")
        naive = datetime.strptime(parts[0], "%Y-%m-%d %H:%M:%S")
        if naive.minute % 5 or naive.second:
            # Guards against other intervals (e.g. a 1min dump) that share
            # the tool-results directory.
            raise ValueError(f"not a 5min bar timestamp: {parts[0]}")
        parsed.append((naive, parts[1], parts[2], parts[3], parts[4]))
    # Sydney DST fall-back repeats 02:00-02:59 local. If a local time occurs
    # twice in one (newest-first) file, its first occurrence is the later,
    # standard-time instance (fold=1). Both fall on a weekend and get
    # filtered anyway, but resolve them correctly so dedup stays exact.
    counts = Counter(p[0] for p in parsed)
    seen: set[datetime] = set()
    rows = []
    for naive, o, h, l, c in parsed:
        fold = 0
        if counts[naive] > 1 and naive not in seen:
            fold = 1
        seen.add(naive)
        rows.append((sydney_to_utc(naive, fold), o, h, l, c))
    info = {
        "path": path,
        "n": len(rows),
        "first_local": min(p[0] for p in parsed) if parsed else None,
        "last_local": max(p[0] for p in parsed) if parsed else None,
        "first_utc": min(r[0] for r in rows) if rows else None,
        "last_utc": max(r[0] for r in rows) if rows else None,
    }
    return rows, info


def is_open(ts_utc: datetime) -> bool:
    ny = ts_utc.astimezone(NY)
    wd, hr = ny.weekday(), ny.hour  # Mon=0 .. Sun=6
    if wd == 5:  # Saturday
        return False
    if wd == 4 and hr >= 17:  # Friday from 17:00
        return False
    if wd == 6 and hr < 18:  # Sunday before 18:00
        return False
    if hr == 17:  # daily break Mon-Thu 17:00-17:59
        return False
    return True


def session_date(ts_utc: datetime):
    """NY trading day: a session opening at 18:00 NY belongs to the next date."""
    return (ts_utc.astimezone(NY) + timedelta(hours=6)).date()


def fmt_ny(ts_utc: datetime) -> str:
    return ts_utc.astimezone(NY).strftime("%a %Y-%m-%d %H:%M %Z")


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter,
                                 fromfile_prefix_chars="@")
    ap.add_argument("inputs", nargs="*", help="files or glob patterns (default: tool-results glob)")
    ap.add_argument("-o", "--out", default=DEFAULT_OUT, help=f"output CSV (default {DEFAULT_OUT})")
    ap.add_argument("--gap-min", type=int, default=30, help="report in-session gaps longer than this many minutes")
    args = ap.parse_args(argv)

    paths = expand_inputs(args.inputs)
    if not paths:
        print("no input files", file=sys.stderr)
        return 1

    merged: dict[datetime, tuple] = {}
    infos, failed = [], []
    raw_rows = conflicts = 0
    max_conflict = 0.0
    for p in paths:
        try:
            rows, info = read_chunk(p)
        except Exception as exc:  # noqa: BLE001 - report and continue
            failed.append((p, str(exc)))
            continue
        infos.append(info)
        raw_rows += len(rows)
        for r in rows:
            prev = merged.get(r[0])
            if prev is None:
                merged[r[0]] = r
            elif prev[1:] != r[1:]:
                conflicts += 1
                diff = max(abs(float(a) - float(b)) for a, b in zip(prev[1:], r[1:]))
                max_conflict = max(max_conflict, diff)

    all_sorted = sorted(merged.values(), key=lambda r: r[0])
    bars = [r for r in all_sorted if is_open(r[0])]

    os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
    with open(args.out, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh, lineterminator="\n")
        w.writerow(["time_utc", "open", "high", "low", "close"])
        for ts, o, h, l, c in bars:
            w.writerow([ts.strftime("%Y-%m-%dT%H:%M:%SZ"), o, h, l, c])

    # ---- chunk coverage -------------------------------------------------
    print(f"input files: {len(paths)}  parsed: {len(infos)}  failed: {len(failed)}")
    for p, err in failed:
        print(f"  FAILED {os.path.basename(p)}: {err}")
    infos.sort(key=lambda i: i["first_utc"])
    holes = []
    cover_end = None
    for i in infos:
        if cover_end is not None and i["first_utc"] > cover_end + STEP:
            holes.append((cover_end, i["first_utc"]))
        cover_end = i["last_utc"] if cover_end is None else max(cover_end, i["last_utc"])
    print("chunk coverage holes (UTC):", "none" if not holes else "")
    for a, b in holes:
        print(f"  {a:%Y-%m-%d %H:%M} -> {b:%Y-%m-%d %H:%M}")
    print(f"raw rows: {raw_rows}  unique: {len(merged)}  duplicates removed: {raw_rows - len(merged)}"
          f"  value conflicts on duplicates: {conflicts} (max abs diff {max_conflict:.5f})")
    print(f"closed-hours bars dropped: {len(all_sorted) - len(bars)}  kept: {len(bars)}")
    print(f"output: {args.out}")

    if not bars:
        return 1

    # ---- verification ---------------------------------------------------
    first, last = bars[0][0], bars[-1][0]
    days = {session_date(r[0]) for r in bars}
    print(f"first bar: {first:%Y-%m-%dT%H:%M:%SZ} ({fmt_ny(first)})")
    print(f"last bar:  {last:%Y-%m-%dT%H:%M:%SZ} ({fmt_ny(last)})")
    print(f"rows: {len(bars)}  trading days (NY session dates): {len(days)}")

    # In-session gaps: open-market 5min slots missing between consecutive bars.
    gaps = []
    for (a, *_), (b, *_) in zip(bars, bars[1:]):
        if b - a <= STEP:
            continue
        missing = 0
        t = a + STEP
        while t < b:
            if is_open(t):
                missing += 1
            t += STEP
        if missing == 0:
            continue
        open_span = (missing + 1) * 5  # minutes between the two bars, excluding closed time
        if open_span > args.gap_min:
            gaps.append((open_span, missing, a, b))
    gaps.sort(key=lambda g: (-g[0], g[2]))
    print(f"in-session gaps > {args.gap_min} min (bar-to-bar, closed hours excluded): {len(gaps)}")
    for span, missing, a, b in gaps[:10]:
        print(f"  {span:6d} min ({missing} bars missing)  after {fmt_ny(a)}  next bar {fmt_ny(b)}")

    ranges = [float(h) - float(l) for _, _, h, l, _ in bars]
    zero = sum(1 for _, _, h, l, _ in bars if float(h) == float(l))
    print(f"median bar range (high-low): {statistics.median(ranges):.4f}")
    print(f"zero-range bars: {zero} ({100.0 * zero / len(bars):.2f}%)")

    # Session days that are mostly flat (likely holidays / feed fill).
    per_day = Counter(session_date(r[0]) for r in bars)
    flat_day = Counter(session_date(r[0]) for r in bars if float(r[2]) == float(r[3]))
    flat_days = sorted(d for d, n in per_day.items() if flat_day[d] / n > 0.5)
    print(f"session days with >50% zero-range bars: {len(flat_days)}"
          + (": " + ", ".join(d.isoformat() for d in flat_days) if flat_days else ""))
    short_days = sorted((d, n) for d, n in per_day.items() if n < 200)
    print(f"session days with <200 bars (full day = 276): {len(short_days)}"
          + (": " + ", ".join(f"{d.isoformat()}({n})" for d, n in short_days) if short_days else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
