"""Robustness of VP_BRK (the only volume-profile family that passed the Addendum A checks): the same rule with one
setting changed at a time. Exploratory — these variants were NOT pre-registered, so none of them may be picked as
"the better rule"; they only show how fragile the frozen rule is. Writes reports/vp_brk_robustness.md.

    python3 -m v4.research.run_vp_brk_robustness
"""
from __future__ import annotations

import os

import numpy as np

from .run_backtest import DATA, drop_filler_days
from .xauval import families_vp as V
from .xauval.data import load_bars
from .xauval.families2 import _trade
from .xauval.features import build
from .xauval.families2 import prep
from .xauval.stats import boot_ci, summary

OUT = os.path.join(os.path.dirname(__file__), "reports", "vp_brk_robustness.md")


def profiles(f, rows):
    out, prev = {}, None
    for k in f["dkeys"]:
        idx = f["days"][k]
        if prev is not None and len(prev) >= 150:
            poc, vah, val = V.profile(f["h"], f["l"], f["c"], prev, rows=rows)
            cl = f["c"][prev[-1]]
            out[k] = (poc, vah, val, 1 if cl > vah else -1 if cl < val else 0)
        prev = idx
    return out


def brk(f, P, s=0.30, need_bias=True, tp=2.0, window=None, buf=0.40):
    """VP_BRK with one setting changed (families_vp.vp_brk is the frozen rule)."""
    h, l, c, kz, bias, nym = f["h"], f["l"], f["c"], f["kz"], f["bias"], f["nym"]
    out = []
    for k, (poc, vah, val, _) in P.items():
        for j in f["days"][k][1:]:
            if not (kz[j] if window is None else window[0] <= nym[j] < window[1]):
                continue
            d = 1 if (c[j] > vah >= c[j - 1]) else -1 if (c[j] < val <= c[j - 1]) else 0
            if d:
                if not need_bias or bias[j] == d:
                    ext = l[j] if d == 1 else h[j]
                    entry = c[j] + s if d == 1 else c[j]
                    sl = min(ext - buf, c[j] - V.MIN_STOP) if d == 1 else max(ext + buf + s, c[j] + s + V.MIN_STOP)
                    t = _trade(f, j, d, entry, sl, tp, None, s, False, "VP_BRK", "")
                    if t:
                        out.append(t)
                break
    return out


def row(name, tr, mask=None):
    rs = np.array([t["r"] for t in tr])
    if mask is not None:
        rs = rs[mask]
    sm = summary(rs)
    lo, hi = boot_ci(rs) if len(rs) else (float("nan"), float("nan"))
    return f"| {name} | {sm.get('n', 0)} | {sm.get('win', float('nan')):.2f} | {sm.get('meanR', float('nan')):+.3f} | {lo:+.2f} … {hi:+.2f} |"


def main():
    df = load_bars(DATA)
    df, _ = drop_filler_days(df)
    f = prep(df, build(df))
    P = profiles(f, 60)
    base = brk(f, P)
    risk = np.array([t["risk"] for t in base])
    d = np.array([t["d"] for t in base])
    hold = np.median([f["tmin"][t["exit_i"]] - f["tmin"][t["i"]] for t in base])
    lines = [
        "# VP_BRK robustness (exploratory, not pre-registered)",
        "",
        "Frozen rule: prereg_v4.md Addendum A (first killzone close across the prior day's VAH / VAL, H4 + H1 trend "
        "agrees, stop beyond the candle + $0.40 and ≥ $1.50, target 2R, exit 16:55 New York). Net of a $0.30 spread "
        "unless stated. One setting changed per row. CI = 95% bootstrap range of the mean.",
        "",
        "| Variant | n | win | mean R | 95% CI |",
        "|---|---|---|---|---|",
        row("**frozen rule**", base),
        row("no H4 + H1 trend filter", brk(f, P, need_bias=False)),
        row("target 1.5R", brk(f, P, tp=1.5)),
        row("target 3R", brk(f, P, tp=3.0)),
        row("London killzone only", brk(f, P, window=(120, 300))),
        row("New York killzone only", brk(f, P, window=(420, 600))),
        row("any time 03:00–12:00", brk(f, P, window=(180, 720))),
        row("spread $0.50", brk(f, P, s=0.50)),
        row("stop buffer $0.80", brk(f, P, buf=0.80)),
        row("30 profile rows", brk(f, profiles(f, 30))),
        row("100 profile rows", brk(f, profiles(f, 100))),
        row("only stops ≤ $4.78 (fit $159 at 3%, 0.01 lot)", base, risk <= 4.78),
        row("longs only", base, d == 1),
        row("shorts only", base, d == -1),
        "",
        f"Median time in trade: {hold:.0f} minutes.",
        "",
        "Reading: the frozen rule's +0.19R rests on the trend filter (+0.01R without it), on 60 rows (+0.02R with "
        "30) and on 2025–26 (2024 lost). The trades a $159 account can take at 0.01 lot averaged +0.06R. Treat it "
        "as a practice setup, not an edge.",
    ]
    with open(OUT, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    print("\n".join(lines))


if __name__ == "__main__":
    main()
