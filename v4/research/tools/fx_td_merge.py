#!/usr/bin/env python3
"""Merge Twelve Data forex 5min time-series dumps (e.g. GBP/USD) into one UTC CSV.

Input: JSON files saved by the Claude Code harness when a Twelve Data MCP ``get_time_series`` response was too large
to return inline: ``{"result": "<csv>"}``, semicolon separated, header ``datetime;open;high;low;close``, newest row
first, timestamps in Australia/Sydney local time (the account's time zone; checked against the Friday close and the
Sunday open, see data/README.md).

Processing:
  1. keep files whose prices lie inside --lo / --hi (GBP/USD: 0.9 to 1.8; other symbols' dumps share the prefix),
  2. convert Sydney wall-clock time to UTC (DST aware), drop duplicate timestamps (overlapping chunks),
  3. drop the weekend as a retail broker shows it: Friday 17:00 New York to Sunday 17:00 New York (Twelve Data has
     thin weekend quotes in recent years), judged by the bar's open time in New York,
  4. write time_utc,open,high,low,close sorted ascending, and print coverage, chunk sizes, capped chunks (5000 rows =
     the request was cut short, so part of its window is missing) and gaps longer than 30 minutes on weekdays.

Usage: python3 fx_td_merge.py -o data/gbpusd_m5_utc.csv FILE [FILE ...]
"""
import argparse
import glob
import json
import sys

import pandas as pd


def read_dump(path):
    raw = json.load(open(path))["result"].strip().split("\n")
    if not raw or raw[0].strip() != "datetime;open;high;low;close":     # other symbols carry a volume column
        return None
    rows = [x.split(";") for x in raw[1:] if x]
    df = pd.DataFrame(rows, columns=["t", "open", "high", "low", "close"])
    for c in ("open", "high", "low", "close"):
        df[c] = df[c].astype(float)
    return df


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--lo", type=float, default=0.9)
    ap.add_argument("--hi", type=float, default=1.8)
    ap.add_argument("files", nargs="+")
    a = ap.parse_args(argv)
    paths = sorted({p for f in a.files for p in glob.glob(f)})
    parts, info = [], []
    for p in paths:
        df = read_dump(p)
        if df is None or df.empty:
            continue
        if df["close"].min() < a.lo or df["close"].max() > a.hi:
            continue
        info.append((p.rsplit("-", 1)[-1], len(df), df["t"].iloc[-1], df["t"].iloc[0]))
        parts.append(df)
    df = pd.concat(parts, ignore_index=True)
    df["t"] = pd.to_datetime(df["t"]).dt.tz_localize("Australia/Sydney", ambiguous="NaT", nonexistent="NaT")
    df = df.dropna(subset=["t"])
    df["t"] = df["t"].dt.tz_convert("UTC")
    df = df.drop_duplicates("t", keep="last").sort_values("t").reset_index(drop=True)
    ny = df["t"].dt.tz_convert("America/New_York")
    dow, hr = ny.dt.dayofweek, ny.dt.hour
    weekend = (dow == 5) | ((dow == 4) & (hr >= 17)) | ((dow == 6) & (hr < 17))
    n0 = len(df)
    df = df[~weekend].reset_index(drop=True)
    out = df.assign(time_utc=df["t"].dt.strftime("%Y-%m-%dT%H:%M:%SZ"))[["time_utc", "open", "high", "low", "close"]]
    out.to_csv(a.out, index=False)
    print(f"files used {len(parts)}; rows {n0:,} -> {len(df):,} after the weekend cut; "
          f"{df['t'].iloc[0]} -> {df['t'].iloc[-1]}")
    capped = [i for i in info if i[1] >= 5000]
    print("capped chunks:", capped or "none")
    d = df["t"].diff()
    ny = df["t"].dt.tz_convert("America/New_York")
    gaps = df[(d > pd.Timedelta("30min")) & ~((ny.dt.dayofweek == 6) & (ny.dt.hour == 17))]
    print(f"gaps > 30 min (not the Sunday open): {len(gaps)}")
    for t, g in zip(gaps["t"].head(40), d[gaps.index].head(40)):
        print("  ", t, g)


if __name__ == "__main__":
    main(sys.argv[1:])
