#!/usr/bin/env python3
"""Merge Oanda 1-minute GBP/USD CSVs (github.com/FutureSharks/financial-data, pyfinancialdata/data/currencies/oanda/
GBP_USD/<year>/oanda-GBP_USD-<year>-<month>.csv) into 5-minute UTC candles.

Input columns: time,close,high,low,open,volume; time in UTC (checked: the week opens Sunday 22:00 UTC in the northern
winter = 17:00 New York). Processing: drop duplicate minutes, resample to 5 minutes (open first, high max, low min,
close last, volume = sum of the 1-minute tick counts, label = candle open time), drop empty 5-minute slots, drop the
weekend as a retail broker shows it (Friday 17:00 New York to Sunday 17:00 New York, judged by the candle's open time
in New York), keep --start <= time < --end.

Usage: python3 tools/oanda_merge.py --start 2005-01-01 --end 2020-03-19 -o data/gbpusd_oanda_m5_utc.csv DIR
       python3 tools/oanda_merge.py --minutes 1 --start 2009-06-01 --end 2020-05-15 -o data/gbpusd_oanda_m1_utc.csv DIR
"""
import argparse
import glob
import os
import sys

import pandas as pd


def main(argv):
    ap = argparse.ArgumentParser()
    ap.add_argument("-o", "--out", required=True)
    ap.add_argument("--start", default="2005-01-01")
    ap.add_argument("--end", default="2020-03-19")
    ap.add_argument("--minutes", type=int, default=5, help="candle size; 1 = keep the 1-minute candles")
    ap.add_argument("folder")
    a = ap.parse_args(argv)
    paths = sorted(glob.glob(os.path.join(a.folder, "*", "oanda-GBP_USD-*.csv")))
    parts = []
    for p in paths:
        d = pd.read_csv(p)
        if list(d.columns[:5]) != ["time", "close", "high", "low", "open"]:
            print("skipped (columns):", p)
            continue
        parts.append(d)
    df = pd.concat(parts, ignore_index=True)
    df["time"] = pd.to_datetime(df["time"], utc=True)
    df = df.drop_duplicates("time", keep="last").set_index("time").sort_index()
    n1 = len(df)
    r = df.resample(f"{a.minutes}min", label="left", closed="left")
    m5 = pd.DataFrame(dict(open=r["open"].first(), high=r["high"].max(), low=r["low"].min(), close=r["close"].last(),
                           volume=r["volume"].sum()))
    m5 = m5.dropna(subset=["open"])
    ny = m5.index.tz_convert("America/New_York")
    dow, hr = ny.dayofweek, ny.hour
    weekend = (dow == 5) | ((dow == 4) & (hr >= 17)) | ((dow == 6) & (hr < 17))
    m5 = m5[~weekend]
    m5 = m5[(m5.index >= pd.Timestamp(a.start, tz="UTC")) & (m5.index < pd.Timestamp(a.end, tz="UTC"))]
    out = m5.reset_index()
    out["time_utc"] = out["time"].dt.strftime("%Y-%m-%dT%H:%M:%SZ")
    out[["time_utc", "open", "high", "low", "close", "volume"]].to_csv(a.out, index=False)
    print(f"files {len(parts)}; 1-minute rows {n1:,}; {a.minutes}-minute candles {len(m5):,}; {m5.index[0]} -> {m5.index[-1]}")
    d = m5.index.to_series().diff()
    nyx = m5.index.tz_convert("America/New_York")
    big = d[(d > pd.Timedelta("30min")) & ~((nyx.dayofweek == 6) & (nyx.hour == 17))]
    print(f"weekday gaps > 30 min: {len(big)}; > 4 h: {(big > pd.Timedelta('4h')).sum()}")
    per_year = m5.groupby(m5.index.year).size()
    print("candles a year:", ", ".join(f"{y}: {n:,}" for y, n in per_year.items()))


if __name__ == "__main__":
    main(sys.argv[1:])
