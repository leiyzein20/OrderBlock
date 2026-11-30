"""Validate a news list (the indicator's 'News list' setting) and print it in Philippine time.

Usage:  python -m v3.reference.tools.news_check [FILE]     (default: the list built into XAU_SMC_v3.pine)
Checks: format, real calendar dates, weekdays, duplicates; prints NY time, PHT time and the PHT blackout.
"""
import pathlib
import re
import sys

from v3.reference import news as N
from v3.reference.timeutil import PHT


def builtin_list():
    src = (pathlib.Path(__file__).resolve().parents[2] / "XAU_SMC_v3_Signals.pine").read_text()
    parts = re.findall(r'^const string N\d = "(.*)"$', src, re.M)
    return "".join(parts).encode().decode("unicode_escape").encode("latin-1").decode("utf-8")


def main(text):
    ev, bad = N.parse(text)
    problems = bad
    seen = set()
    for e in ev:
        key = (e.t, e.name)
        flag = []
        if e.t.weekday() >= 5:
            flag.append("WEEKEND")
        if key in seen:
            flag.append("DUPLICATE")
        seen.add(key)
        problems += len(flag)
        tier = "F" if e.tier == 3 else str(e.tier)
        print(f"{e.t:%a %d %b %Y %H:%M} NY | {e.t.astimezone(PHT):%a %d %b %H:%M} PHT | block "
              f"{e.block_from.astimezone(PHT):%H:%M}-{e.block_to.astimezone(PHT):%H:%M} | {e.name:10s} tier {tier}"
              f"{' (unconfirmed)' if e.unconfirmed else ''} {' '.join(flag)}")
    print(f"\n{len(ev)} events, {bad} unreadable lines, valid through {N.valid_through(ev)}, problems: {problems}")
    return problems


if __name__ == "__main__":
    txt = open(sys.argv[1]).read() if len(sys.argv) > 1 else builtin_list()
    sys.exit(1 if main(txt) else 0)
