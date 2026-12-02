"""Summary statistics and placebo comparison (the 'is it better than luck' test)."""
from __future__ import annotations

import math

import numpy as np


def summary(rs: np.ndarray) -> dict:
    rs = np.asarray([x for x in rs if np.isfinite(x)], dtype=float)
    n = len(rs)
    if n == 0:
        return {"n": 0}
    m = rs.mean()
    sd = rs.std(ddof=1) if n > 1 else float("nan")
    wins = rs[rs > 0].sum()
    losses = -rs[rs < 0].sum()
    eq = np.cumsum(rs)
    dd = float((np.maximum.accumulate(np.r_[0.0, eq]) - np.r_[0.0, eq]).max())
    streak = cur = 0
    for x in rs:
        cur = cur + 1 if x < 0 else 0
        streak = max(streak, cur)
    return {
        "n": n,
        "win": float((rs > 0).mean()),
        "meanR": float(m),
        "sdR": float(sd),
        "t": float(m / (sd / math.sqrt(n))) if n > 1 and sd > 0 else float("nan"),
        "pf": float(wins / losses) if losses > 0 else float("inf"),
        "totR": float(rs.sum()),
        "maxDD_R": dd,
        "maxLossStreak": int(streak),
    }


def welch(a: np.ndarray, b: np.ndarray) -> dict:
    """Difference in mean R between real trades (a) and placebo trades (b), with Welch's t."""
    a = np.asarray(a, float)
    b = np.asarray(b, float)
    if len(a) < 2 or len(b) < 2:
        return {"diff": float("nan"), "t": float("nan")}
    d = a.mean() - b.mean()
    se = math.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return {"diff": float(d), "t": float(d / se) if se > 0 else float("nan")}


def boot_ci(rs: np.ndarray, reps: int = 2000, seed: int = 7) -> tuple:
    rs = np.asarray(rs, float)
    if len(rs) < 5:
        return (float("nan"), float("nan"))
    rng = np.random.default_rng(seed)
    ms = rng.choice(rs, size=(reps, len(rs)), replace=True).mean(axis=1)
    return (float(np.percentile(ms, 2.5)), float(np.percentile(ms, 97.5)))
