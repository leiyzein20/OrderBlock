"""Run setup families: simulate (one open trade per family), compare with placebo trades, split by period and regime."""
from __future__ import annotations

import numpy as np

from .families import MAX_R, SPREAD
from .sim import simulate
from .stats import boot_ci, summary, welch


def run_family(f, sigs, spread=SPREAD):
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    trades = []
    busy_until = -1
    for s in sigs:
        if s["i"] <= busy_until:
            continue
        t = simulate(o, h, l, c, s["i"], s["d"], s["sl"], s["tp_r"], s["max_bars"], spread, f["day_end"])
        t.why = s.get("why", "")
        trades.append(t)
        busy_until = t.exit_i
    return trades


def placebo(f, trades, k=20, seed=11, spread=SPREAD, pool=None):
    """For every real trade: k random entries at bars from the same pool (default: the same New York hour on OTHER
    gold days), same direction, same stop distance, target and time limit. Measures timing skill, not direction luck."""
    rng = np.random.default_rng(seed)
    o, h, l, c = f["o"], f["h"], f["l"], f["c"]
    hour = f["nym"] // 60
    out = []
    for t in trades:
        cand = np.flatnonzero((hour == hour[t.i]) & (f["gday"] != f["gday"][t.i])) if pool is None else pool
        cand = cand[cand < len(c) - 80]
        if len(cand) == 0:
            continue
        sl_dist = t.d * (c[t.i] - t.sl) if t.d == 1 else (t.sl - c[t.i] - spread)
        tp_r = abs(t.tp - t.entry) / t.risk
        for j in rng.choice(cand, size=k, replace=True):
            p = simulate(o, h, l, c, int(j), t.d, sl_dist, tp_r, 72, spread, f["day_end"])
            out.append(p.r)
    return np.array(out)


def report(f, name, trades, spread=SPREAD, holdout_year=2026):
    rs = np.array([t.r for t in trades])
    yr = np.array([f["year"][t.i] for t in trades]) if trades else np.array([])
    reg = np.array([f["reg"][t.i] for t in trades]) if trades else np.array([])
    dev = rs[yr < holdout_year]
    ho = rs[yr >= holdout_year]
    pl = placebo(f, trades, spread=spread)
    fit = np.array([t.risk <= MAX_R for t in trades]) if trades else np.array([], bool)
    res = {
        "family": name,
        "fits_159_share": float(fit.mean()) if len(fit) else float("nan"),
        "fits_159": summary(rs[fit]) if len(fit) else {"n": 0},
        "all": summary(rs),
        "dev": summary(dev),
        "holdout": summary(ho),
        "ci_all": boot_ci(rs),
        "placebo": summary(pl),
        "vs_placebo": welch(rs, pl),
        "by_year": {int(y): summary(rs[yr == y]) for y in sorted(set(yr.tolist()))},
        "regime": {
            "FAST (>1.3)": summary(rs[reg > 1.3]),
            "NORMAL": summary(rs[(reg >= 0.8) & (reg <= 1.3)]),
            "SLOW (<0.8)": summary(rs[reg < 0.8]),
        },
        "avg_risk_usd": float(np.mean([t.risk for t in trades])) if trades else float("nan"),
        "exits": {k: int(sum(1 for t in trades if t.reason == k)) for k in ("TP", "SL", "TIME", "END")},
    }
    return res
