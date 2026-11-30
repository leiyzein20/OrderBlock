"""Compare XAU SMC v2 Pine Logs with the Python reference (Section 20 of the build prompt).

Usage (from the repository root):
    python -m reference.tools.compare_events --logs reference/logs/run.txt [--bars reference/logs/bars.txt]

--logs : everything copied from TradingView's Pine Logs panel (Debug mode on, 15m chart, same window).
--bars : the BAR;... lines ("Dump zone-TF bars" on). If omitted, BAR lines are read from --logs.
Prints the FIRST zone-TF event where Pine and Python disagree, side by side, or "MATCH".
Note: ATR needs warm-up; start the dumped window at least one day before the part you compare.
"""
import argparse
import re
import sys
from datetime import datetime
from zoneinfo import ZoneInfo

from reference.bars import Bar
from reference.zone_engine import ZoneEngine

NY = ZoneInfo("America/New_York")


def ny_ms(s):
    return int(datetime.strptime(s, "%Y-%m-%dT%H:%M").replace(tzinfo=NY).timestamp() * 1000)


def read_bars(lines):
    bars = []
    for ln in lines:
        m = re.search(r"BAR;([0-9T:\-]+);([\d.]+);([\d.]+);([\d.]+);([\d.]+)", ln)
        if m:
            t, o, h, l, c = m.groups()
            bars.append(Bar(float(o), float(h), float(l), float(c), ny_ms(t)))
    return bars


def read_pine_events(lines):
    """EVT;v2;<tf>;<code>;<t0>;<a>;<b>;<k>;<event time>[;OB|FVG]  (MSS/RANGE/SWEEP lines have their own layout)."""
    out = []
    for ln in lines:
        m = re.search(r"EVT;v2;[^;]*;(-?\d+);([0-9T:\-]+);([\d.\-]+);([\d.\-]+);(-?\d+);([0-9T:\-]+)", ln)
        if m:
            code, t0, a, b, k, te = m.groups()
            out.append((int(code), ny_ms(te), round(float(a), 2), round(float(b), 2), ny_ms(t0)))
    return out


def key(ev):
    code, te, a, b, t0 = ev
    return (te, code, round(a, 2), round(b, 2) if abs(code) in (10, 20) else None, t0)


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--logs", required=True)
    ap.add_argument("--bars")
    ap.add_argument("--intlen", type=int, default=2)
    args = ap.parse_args(argv)
    log_lines = open(args.logs, encoding="utf-8").read().splitlines()
    bar_lines = open(args.bars, encoding="utf-8").read().splitlines() if args.bars else log_lines
    bars = read_bars(bar_lines)
    if not bars:
        print("No BAR lines found: turn on 'Dump zone-TF bars' and Debug mode on the 15m chart.")
        return 2
    pine = [key(e) for e in read_pine_events(log_lines)]
    t_from = min(k[0] for k in pine) if pine else bars[0].t
    py_all = ZoneEngine(int_len=args.intlen).run(bars)
    py = [key((c, te, a, b if b is not None else 0.0, t0)) for c, te, a, b, t0 in py_all
          if abs(c) in (1, 2, 3, 4, 10, 20) and te >= t_from]
    pine = [k for k in pine if abs(k[1]) in (1, 2, 3, 4, 10, 20)]
    for i in range(max(len(pine), len(py))):
        p = pine[i] if i < len(pine) else None
        q = py[i] if i < len(py) else None
        if p != q:
            print(f"FIRST MISMATCH at event #{i + 1}")
            print("  Pine  :", p)
            print("  Python:", q)
            return 1
    print(f"MATCH: {len(pine)} events")
    return 0


if __name__ == "__main__":
    sys.exit(main())
