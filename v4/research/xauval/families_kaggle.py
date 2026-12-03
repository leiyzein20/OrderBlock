"""Addendum N (prereg_v4.md): the Scalper defaults on 2010-2023 (Kaggle XAUUSD, never used before) and Addendum L's
volume rows with broker tick volume instead of GLD volume."""
from __future__ import annotations

import os

import numpy as np
import pandas as pd

from .families2 import SPREAD
from .families_mtf import combo
from .families_vol import bar_rows, k_rows, sys_row, vp_row

HERE = os.path.dirname(os.path.abspath(__file__))
K5 = os.path.normpath(os.path.join(HERE, "..", "data", "kaggle_m5_utc.csv"))
K1 = os.path.normpath(os.path.join(HERE, "..", "data", "kaggle_m1_utc.csv"))
K5_RECENT = os.path.normpath(os.path.join(HERE, "..", "data", "kaggle_m5_recent_utc.csv"))
EPOCH = pd.Timestamp(0, tz="UTC")
FIRST_YEAR = 2010


def tick_features(f, m1_path=K1):
    """Fill f['gv'] (tick volume), f['rvt'] (same New York slot, previous 20 gold days, at least 10), f['dr'] (delta
    ratio from the 1-minute tick volume) and f['gsess'] (gold day number) so families_vol's rows run on tick volume."""
    df = f["df"]
    n = len(f["c"])
    v = df["volume"].to_numpy(float)
    g = pd.DataFrame({"slot": f["nym"], "v": v})
    base = g.groupby("slot")["v"].transform(lambda s: s.shift(1).rolling(20, min_periods=10).mean()).to_numpy()
    rvt = np.where(base > 0, v / np.where(base > 0, base, 1.0), np.nan)
    gs = np.asarray(f["gday"]).astype("datetime64[D]").astype(np.int64)
    dr = np.full(n, np.nan)
    if os.path.exists(m1_path):
        q = pd.read_csv(m1_path)
        o, c, w1 = q["open"].to_numpy(float), q["close"].to_numpy(float), q["volume"].to_numpy(float)
        prev = np.r_[np.nan, c[:-1]]
        up = np.where(c > o, 1.0, np.where(c < o, 0.0, np.where(c > prev, 1.0, np.where(c < prev, 0.0, 0.5))))
        t1 = ((pd.to_datetime(q["time_utc"], utc=True) - EPOCH) // pd.Timedelta(minutes=1)).to_numpy().astype(np.int64)
        b = pd.DataFrame({"k": t1 - t1 % 5, "up": w1 * up, "dn": w1 * (1 - up), "one": 1})
        a = b.groupby("k").sum()
        a = a[(a["one"] == 5) & (a["up"] + a["dn"] > 0)]
        pos = pd.Series(np.arange(n), index=f["tmin"])
        jd = pos.reindex(a.index.to_numpy()).to_numpy()
        ok = ~np.isnan(jd)
        dr[jd[ok].astype(int)] = ((a["up"] - a["dn"]) / (a["up"] + a["dn"])).to_numpy()[ok]
    f.update(gv=v, rvt=rvt, dr=dr, gsess=gs)
    return f


def _y(gen):
    """Count only trades whose entry candle is in FIRST_YEAR or later (earlier bars are warm-up)."""
    return lambda f, s=SPREAD: [t for t in gen(f, s) if f["year"][t["i"]] >= FIRST_YEAR]


def families_kaggle():
    H, H4 = ("H1", "H1"), ("H1", "H4")
    rows = {
        "N_SYS": lambda f, s: combo(f, s, 2, "N_SYS", H),
        "N_SYS_H4": lambda f, s: combo(f, s, 2, "N_SYS_H4", H4),
        "N_SWEEP": lambda f, s: combo(f, s, 2, "N_SWEEP", H, bases=("SWEEP",)),
        "N_BRK": lambda f, s: combo(f, s, 2, "N_BRK", H, bases=("BRK",)),
        "N_PULL": lambda f, s: combo(f, s, 2, "N_PULL", H, bases=("PULL",)),
        "N_K_BASE": lambda f, s: k_rows(f, s, "RTH", "N_K_BASE"),
        "N_K_VHI": lambda f, s: k_rows(f, s, "VHI", "N_K_VHI"),
        "N_K_VLO": lambda f, s: k_rows(f, s, "VLO", "N_K_VLO"),
        "N_K_DLT": lambda f, s: k_rows(f, s, "DLT", "N_K_DLT"),
        "N_CLX": lambda f, s: bar_rows(f, s, "CLX", "N_CLX"),
        "N_CLX_H1": lambda f, s: bar_rows(f, s, "CLX", "N_CLX_H1", True),
        "N_ABS": lambda f, s: bar_rows(f, s, "ABS", "N_ABS"),
        "N_DLT_SW": lambda f, s: bar_rows(f, s, "DLT", "N_DLT_SW"),
        "N_BRK_V0": lambda f, s: bar_rows(f, s, "BRK", "N_BRK_V0"),
        "N_VBRK": lambda f, s: bar_rows(f, s, "VBRK", "N_VBRK"),
        "N_VP": lambda f, s: vp_row(f, s, "N_VP"),
        "N_VP_H1": lambda f, s: vp_row(f, s, "N_VP_H1", True),
        "N_SYS_VHI": lambda f, s: sys_row(f, s, "VHI", "N_SYS_VHI"),
        "N_SYS_VLO": lambda f, s: sys_row(f, s, "VLO", "N_SYS_VLO"),
    }
    return {k: _y(g) for k, g in rows.items()}
