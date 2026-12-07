"""Addenda O and P (prereg_v4.md): independent re-test of the SP2 sniper rulebook and the user's wider study.

Usage (from the repository root):  python3 -m v4.research.run_sp2 [DIR]   (part_*.json go to DIR; can take a while)
Needs data/kaggle_full_m{15,5,1}_utc.csv (tools/kaggle_merge.py) and data/xauusd_m5_utc_latest.csv.
Outputs: v4/research/reports/sp2_retest.json / .md (written by report_sp2.py)."""
from __future__ import annotations

import json
import os
import sys
import time

import numpy as np
import pandas as pd

from .xauval import sp2 as S

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "data")
OUT = os.path.join(HERE, "reports")
K = {15: "kaggle_full_m15_utc.csv", 5: "kaggle_full_m5_utc.csv", 1: "kaggle_full_m1_utc.csv"}
TD5 = "xauusd_m5_utc_latest.csv"
COST_USD = 0.30
TODAY = ("2026-11-05", "2026-12-05")
RNG_SEED = 20261207


def log(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


# ── frames ─────────────────────────────────────────────────────────────────────────────────────────────────────
_CACHE = {}


def frame(tf, src="K"):
    key = (tf, src)
    if key in _CACHE:
        return _CACHE[key]
    if src == "K":
        f = S.load(os.path.join(DATA, K[tf]), tf)
        base = None if tf != 1 else frame(5, "K")
    else:  # Twelve Data, no volume
        df = pd.read_csv(os.path.join(DATA, TD5))
        df.index = pd.to_datetime(df.pop("time_utc"), utc=True)
        df = df[~df.index.duplicated(keep="last")].sort_index()
        if tf == 15:
            df = S.resample_m5_to_m15(df)
        f = S.frame_from_df(df, tf)
        base = None
    S.prepare(f, base)
    f["msc"] = f["msince"] + tf
    f["weeks_by_year"] = pd.Series(pd.DatetimeIndex(f["gday"]).to_period("W")).groupby(f["year"]).nunique().to_dict()
    news = pd.DatetimeIndex(pd.to_datetime(pd.read_csv(os.path.join(DATA, "news_utc.csv"))["time_utc"], utc=True)).as_unit("ns").asi8
    ce = f["t"] + tf * 60_000_000_000
    fl = np.zeros(len(ce), bool)
    j = np.searchsorted(ce, news - 15 * 60_000_000_000, side="right") - 1
    fl[j[(j >= 0)]] = True
    f["news"] = fl
    _CACHE[key] = f
    log("frame", tf, src, len(f["c"]), "bars")
    return f


_SET = {}


def get_setups(tf, src="K", g1="h1", g2="h4", prm=None, tag=""):
    key = (tf, src, g1, g2, tag)
    if key in _SET:
        return _SET[key]
    f = frame(tf, src)
    prm = prm or S.PROFILES[tf]
    out = {}
    for side in (1, -1):
        rec, s, piv = S.setups(f, side, prm, g1, g2)
        out[side] = (rec, s, piv)
    _SET[key] = out
    log("setups", tf, src, g1, g2, tag, {k: len(v[0]) for k, v in out.items()})
    return out


# ── candidate entries -> trades ────────────────────────────────────────────────────────────────────────────────
def candidates(tf, src, entry, sets, prm):
    """One row per possible entry of the given type, both sides, with every gate / feature needed."""
    f = frame(tf, src)
    rows = []
    for side in (1, -1):
        rec, s, piv = sets[side]
        if entry == "E3":
            ok = rec[:, S.C_TRIG] >= 0
            t0 = rec[ok, S.C_TRIG].astype(np.int64)
            sl = rec[ok, S.C_X] - 0.25 * rec[ok, S.C_ATR]
        elif entry == "E1":
            ok = rec[:, S.C_BOS] >= 0
            t0 = rec[ok, S.C_BOS].astype(np.int64)
            sl = rec[ok, S.C_X] - 0.25 * rec[ok, S.C_ATR]
        else:
            ok = rec[:, S.C_E0] >= 0
            t0 = rec[ok, S.C_E0].astype(np.int64)
            sl = rec[ok, S.C_E0STOP]
        r = rec[ok]
        E = s["c"][t0]
        d = pd.DataFrame({"t0": t0, "side": side, "E": E, "SL": sl, "X": r[:, S.C_X], "HL": r[:, S.C_HL],
                          "i0": r[:, S.C_I0].astype(np.int64), "bos": r[:, S.C_BOS].astype(np.int64),
                          "atr0": r[:, S.C_ATR], "rv6": r[:, S.C_RV], "g2bos": r[:, S.C_G2] == 1,
                          "g4bos": r[:, S.C_G4] == 1, "second": r[:, S.C_SEC] == 1, "resets": r[:, S.C_RES],
                          "consol": r[:, S.C_CONS] == 1, "poolpb": r[:, S.C_POOLPB], "L": r[:, S.C_L],
                          "why": r[:, S.C_WHY], "trig": r[:, S.C_TRIG], "rec_i": np.nonzero(ok)[0]})
        d["g2now"] = s["g2"][t0]
        d["g4now"] = (s["e9"][t0] > s["e21"][t0]) & (s["e21"][t0] > s["e50"][t0])
        rows.append(d)
    d = pd.concat(rows, ignore_index=True)
    d = d[(d["E"] - d["SL"]) > 0]
    d = d[~f["last"][d["t0"].to_numpy()]]
    d["year"] = f["year"][d["t0"].to_numpy()]
    d["win6"] = f["msince"][d["t0"].to_numpy()] < 840          # trigger candle opens 18:00-08:00 New York
    d["sess"] = pd.cut(f["msince"][d["t0"].to_numpy()], [-1, 479, 839, 1079, 1440],
                       labels=["Asia 18-02", "London 02-08", "NY 08-12", "NY 12-17"]).astype(str)
    d["stop_usd"] = d["E"] - d["SL"]
    d["stop_atr"] = d["stop_usd"] / f["atr"][d["t0"].to_numpy()]
    return d.reset_index(drop=True)


def run_trades(tf, src, d, tgt=3.0, mode=S.M_HOLD, cost="usd", cost_usd=COST_USD, keep_all=False):
    """Simulate every candidate, then one trade at a time per side. Returns the accepted trades with r (net)."""
    f = frame(tf, src)
    prm = S.PROFILES[tf]
    out = []
    for side in (1, -1):
        q = d[d["side"] == side]
        if len(q) == 0:
            continue
        sa = S.side_arrays(f, side)
        rsi_s = f.get("rsi", np.full(len(f["c"]), 50.0))
        rsi_s = rsi_s if side == 1 else 100 - rsi_s
        piv = S.pivots(sa["h"], sa["l"], prm["k"])
        R = (q["E"] - q["SL"]).to_numpy()
        tp = q["E"].to_numpy() + (tgt if tgt else 1e9) * R
        r, xb, why, hit = S.sim_many(mode, q["t0"].to_numpy(), q["E"].to_numpy(), q["SL"].to_numpy(), tp,
                                     q["X"].to_numpy(), np.nan_to_num(q["HL"].to_numpy(), nan=-1e18), sa["h"], sa["l"],
                                     sa["c"], f["last"], f["msc"], sa["h1"], rsi_s, piv[1], f["news"], prm["stall"], tf)
        q = q.copy()
        q["r_gross"], q["xb"], q["exit"], q["hit"] = r, xb, why, hit
        c = 1e-4 * np.abs(q["E"].to_numpy()) if cost == "bp" else np.full(len(q), cost_usd)
        q["r"] = r - c / R
        if not keep_all:
            q = q[S.one_at_a_time(q["t0"].to_numpy(), xb)]
        out.append(q)
    if not out:
        return d.iloc[0:0].assign(r=pd.Series(dtype=float), r_gross=pd.Series(dtype=float), xb=pd.Series(dtype=int),
                                  exit=pd.Series(dtype=int), hit=pd.Series(dtype=bool))
    t = pd.concat(out).sort_values("t0").reset_index(drop=True)
    return t


def gate(d, gates):
    m = np.ones(len(d), bool)
    if "G2" in gates:
        m &= d["g2bos"].to_numpy()
    if "G2now" in gates:
        m &= d["g2now"].to_numpy()
    if "G3" in gates:
        m &= (d["rv6"] >= 0.7).to_numpy()
    if "G4" in gates:
        m &= d["g4bos"].to_numpy()
    if "G4now" in gates:
        m &= d["g4now"].to_numpy()
    if "G6" in gates:
        m &= d["win6"].to_numpy()
    return d[m]


def summarize(tf, src, t, period=None):
    f = frame(tf, src)
    if period:
        t = t[(t["year"] >= period[0]) & (t["year"] <= period[1])]
        wk = sum(v for y, v in f["weeks_by_year"].items() if period[0] <= y <= period[1])
    else:
        wk = sum(f["weeks_by_year"].values())
    st = S.stats(t["r"].to_numpy(), t["year"].to_numpy(), wk, t["stop_usd"].to_numpy())
    st["exits"] = {k: int(v) for k, v in t["exit"].map({0: "stop", 1: "target", 2: "day end", 3: "rule"})
                   .value_counts().items()} if len(t) else {}
    st["long"] = S.stats(t.loc[t.side == 1, "r"].to_numpy()).get("meanR") if len(t) else None
    st["short"] = S.stats(t.loc[t.side == -1, "r"].to_numpy()).get("meanR") if len(t) else None
    st["n_long"], st["n_short"] = int((t.side == 1).sum()), int((t.side == -1).sum())
    st["stop_by_year"] = {int(y): float(v) for y, v in t.groupby("year")["stop_usd"].median().items()}
    st["stop_atr_med"] = float(t["stop_atr"].median()) if len(t) else float("nan")
    return st


def split(tf, src, t):
    return {"design": S.stats(t[(t.year >= 2008) & (t.year <= 2016)]["r"].to_numpy()),
            "check": S.stats(t[(t.year >= 2017)]["r"].to_numpy())}


# ── random baselines (O_RAND) ──────────────────────────────────────────────────────────────────────────────────
def random_baseline(tf, src, t, strict, tgt=3.0, cost="usd", n_per=20):
    f = frame(tf, src)
    rng = np.random.default_rng(RNG_SEED + tf + (1 if strict else 0))
    out = []
    for side in (1, -1):
        sa = S.side_arrays(f, side)
        ok = sa["h1"] & ~f["last"]
        if strict:
            ok &= sa["g2"] & (sa["e9"] > sa["e21"]) & (sa["e21"] > sa["e50"]) & (f["rv6"] >= 0.7) & (f["msince"] < 840)
        pool_by_year = {y: np.nonzero(ok & (f["year"] == y))[0] for y in np.unique(f["year"])}
        q = t[t.side == side]
        T0, M = [], []
        for _, row in q.iterrows():
            p = pool_by_year.get(row["year"], np.array([], int))
            if len(p) == 0:
                continue
            pick = rng.choice(p, size=n_per, replace=True)
            T0.append(pick)
            M.append(np.full(n_per, row["stop_atr"]))
        if not T0:
            continue
        t0 = np.concatenate(T0)
        m = np.concatenate(M)
        E = sa["c"][t0]
        SL = E - m * f["atr"][t0]
        R = E - SL
        r, xb, why, hit = S.sim_many(S.M_HOLD, t0, E, SL, E + tgt * R, SL, SL, sa["h"], sa["l"], sa["c"], f["last"],
                                     f["msc"], sa["h1"], np.full(len(f["c"]), 50.0), np.full(len(f["c"]), np.nan),
                                     f["news"], 8, tf)
        c = 1e-4 * np.abs(E) if cost == "bp" else np.full(len(E), COST_USD)
        out.append(r - c / R)
    return np.concatenate(out) if out else np.array([])


def welch(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    if len(a) < 2 or len(b) < 2:
        return {"diff": float("nan"), "t": float("nan")}
    d = a.mean() - b.mean()
    se = np.sqrt(a.var(ddof=1) / len(a) + b.var(ddof=1) / len(b))
    return {"diff": float(d), "t": float(d / se), "rand_mean": float(b.mean()), "rand_n": int(len(b))}


A_GATES = ("G2", "G3", "G4", "G6")


# ── Addendum O ─────────────────────────────────────────────────────────────────────────────────────────────────
def scaled(prm, x):
    q = dict(prm)
    for k_ in ("pool_age", "bos_n", "hl_n", "pb_look"):
        q[k_] = max(1, int(round(prm[k_] * x)))
    return q


def part_o():
    res = {}
    for tf in (15, 5, 1):
        sets = get_setups(tf)
        d3 = candidates(tf, "K", "E3", sets, S.PROFILES[tf])
        row = {}
        for cost in ("bp", "usd"):
            t = run_trades(tf, "K", gate(d3, A_GATES), cost=cost)
            row["A_" + cost] = summarize(tf, "K", t)
            row["A_" + cost]["split"] = split(tf, "K", t)
        tA = run_trades(tf, "K", gate(d3, A_GATES), cost="bp")
        # O_BUILD (all timeframes, SP2 used 15 m), bp
        build = {}
        for nm, g in (("E3 all setups", ()), ("+ H4 agrees", ("G2",)), ("+ not a dead market", ("G2", "G3")),
                      ("+ EMA 9>21>50 at BOS", ("G2", "G3", "G4")), ("+ time window = A", A_GATES)):
            build[nm] = summarize(tf, "K", run_trades(tf, "K", gate(d3, g), cost="bp"))
        row["build"] = build
        # O_E: E0 / E1 / E3 all setups, 2R
        ee = {}
        for e in ("E0", "E1", "E3"):
            de = candidates(tf, "K", e, sets, S.PROFILES[tf])
            ee[e] = summarize(tf, "K", run_trades(tf, "K", de, tgt=2.0, cost="bp"))
        row["E_2R"] = ee
        # O_SESS on the H4 + RV + EMA model
        tg = run_trades(tf, "K", gate(d3, ("G2", "G3", "G4")), cost="bp")
        row["sess"] = {s_: S.stats(tg.loc[tg.sess == s_, "r"].to_numpy()) for s_ in
                       ("Asia 18-02", "London 02-08", "NY 08-12", "NY 12-17")}
        # O_TGT
        row["tgt"] = {str(x): summarize(tf, "K", run_trades(tf, "K", gate(d3, A_GATES), tgt=x, cost="bp"))
                      for x in (2.0, 3.0, 4.0, 0)}
        # O_MGMT
        mg = {}
        for nm, md in (("hold", S.M_HOLD), ("breakeven after +1.5R", S.M_BE15), ("half at 1R", S.M_HALF1),
                       ("exit at liquidity revisit (X + 0.25R)", S.M_REVLVL),
                       ("exit on opposite CHoCH", S.M_CHOCH), ("exit at 12:00 NY", S.M_SLEEP),
                       ("exit at 10:00 NY", S.M_T10), ("exit after 8 hours", S.M_H8)):
            mg[nm] = summarize(tf, "K", run_trades(tf, "K", gate(d3, A_GATES), mode=md, cost="bp"))
        row["mgmt"] = mg
        # O_RAND
        b1 = random_baseline(tf, "K", tA, False, cost="bp")
        b2 = random_baseline(tf, "K", tA, True, cost="bp")
        row["rand"] = {"B1_same_H1": welch(tA["r"], b1), "B2_same_filters_hours": welch(tA["r"], b2)}
        # O_ROB (15 m and 5 m)
        if tf in (15, 5):
            rob = {}
            prm = S.PROFILES[tf]
            for nm, q in (("k = 3" if tf == 15 else "k = 4", dict(prm, k=prm["k"] + 1)),
                          ("windows x 1.5", scaled(prm, 1.5)), ("windows x 0.67", scaled(prm, 0.67)),
                          ("reclaim + 1", dict(prm, reclaim=prm["reclaim"] + 1))):
                st = get_setups(tf, "K", prm=q, tag=nm)
                dq = candidates(tf, "K", "E3", st, q)
                old = S.PROFILES[tf]
                S.PROFILES[tf] = q
                try:
                    rob[nm] = summarize(tf, "K", run_trades(tf, "K", gate(dq, A_GATES), cost="bp"))
                finally:
                    S.PROFILES[tf] = old
            row["rob"] = rob
        res[tf] = row
        log("O done", tf, {k: (v["n"], round(v["meanR"], 3)) for k, v in row.items() if k.startswith("A_")})
    # O_TD: Twelve Data, no volume (G3 off)
    td = {}
    g_nv = ("G2", "G4", "G6")
    for tf in (15, 5):
        sets = get_setups(tf, "TD")
        d3 = candidates(tf, "TD", "E3", sets, S.PROFILES[tf])
        t = run_trades(tf, "TD", gate(d3, g_nv), cost="usd")
        tt = t.copy()
        tt["date"] = pd.to_datetime(frame(tf, "TD")["gday"][tt["t0"].to_numpy()])
        new = tt[tt["date"] >= "2026-02-02"]
        old = tt[tt["date"] <= "2026-01-30"]
        dk = candidates(tf, "K", "E3", get_setups(tf), S.PROFILES[tf])
        tk = run_trades(tf, "K", gate(dk, g_nv), cost="usd")
        tk["date"] = pd.to_datetime(frame(tf, "K")["gday"][tk["t0"].to_numpy()])
        tk = tk[tk["date"] >= "2023-12-12"]
        td[tf] = {"TD_new": S.stats(new["r"].to_numpy()), "TD_new_trades": [
            {"date": str(r_.date.date()), "side": int(r_.side), "r": round(float(r_.r), 3),
             "stop_usd": round(float(r_.stop_usd), 2)} for r_ in new.itertuples()],
                  "TD_2023_12_to_2026_01": S.stats(old["r"].to_numpy()), "K_same_dates": S.stats(tk["r"].to_numpy())}
        log("TD", tf, td[tf]["TD_new"].get("n"), td[tf]["TD_new"].get("meanR"))
    res["TD"] = td
    # today's ATR (Twelve Data) for stop sizes in today's terms
    atr_now = {}
    for tf in (15, 5):
        f = frame(tf, "TD")
        sel = (f["gday"] >= np.datetime64(TODAY[0])) & (f["gday"] < np.datetime64(TODAY[1]))
        atr_now[tf] = float(np.median(f["atr"][sel]))
    fm1 = frame(5, "TD")
    res["atr_now"] = atr_now
    return res


# ── Addendum P ─────────────────────────────────────────────────────────────────────────────────────────────────
def per(t, a, b):
    return t[(t["year"] >= a) & (t["year"] <= b)]


def dc(t):
    """design / check mean R and n."""
    out = {}
    for nm, (a, b) in (("design", S.DESIGN), ("check", S.CHECK)):
        st = S.stats(per(t, a, b)["r"].to_numpy())
        out[nm] = {k: st.get(k) for k in ("n", "meanR", "lo", "hi", "win")}
    return out


def side_ind(f, side):
    """Indicator arrays seen from one side (mirrored for shorts)."""
    if side == 1:
        return dict(rsi=f["rsi"], hist=f["macd_hist"], bb_lo=f["bb_lo"], bb_up=f["bb_up"], vwap=f["vwap"],
                    poc=f["poc"], val=f["val"], pdl=f["pdl"], asia=f["asia_lo"], e21=f["e21"], e50=f["e50"],
                    d1=f["d1_bull"])
    return dict(rsi=100 - f["rsi"], hist=-f["macd_hist"], bb_lo=-f["bb_up"], bb_up=-f["bb_lo"], vwap=-f["vwap"],
                poc=-f["poc"], val=-f["vah"], pdl=-f["pdh"], asia=-f["asia_hi"], e21=-f["e21"], e50=-f["e50"],
                d1=f["d1_bear"])


def pb_features(tf, src, d, prm):
    """Pullback measures at the sweep (P1) and the confluence features (P5) for every candidate row."""
    f = frame(tf, src)
    cols = {k: np.full(len(d), np.nan) for k in ("depth", "speed", "overlap")}
    feats = {k: np.zeros(len(d), bool) for k in [f"F{i}" for i in range(1, 22)]}
    have_extra = "rsi" in f
    for side in (1, -1):
        sa = S.side_arrays(f, side)
        si = side_ind(f, side) if have_extra else None
        h, l, c = sa["h"], sa["l"], sa["c"]
        idx = np.nonzero((d["side"] == side).to_numpy())[0]
        for j in idx:
            i0 = int(d["i0"].iat[j])
            lb = max(0, i0 - prm["pb_look"])
            if i0 - lb < 1:
                continue
            seg = h[lb:i0]
            p0 = lb + int(np.argmax(seg))
            P0 = h[p0]
            a0 = d["atr0"].iat[j]
            X = d["X"].iat[j]
            cols["depth"][j] = (P0 - X) / a0
            cols["speed"][j] = (P0 - l[i0]) / a0 / max(1, i0 - p0)
            hh, ll = h[p0 + 1:i0 + 1], l[p0 + 1:i0 + 1]
            hp, lp = h[p0:i0], l[p0:i0]
            rng = hh - ll
            ov = np.maximum(0, np.minimum(hh, hp) - np.maximum(ll, lp)) / np.where(rng > 0, rng, np.nan)
            cols["overlap"][j] = np.nanmean(ov) if len(ov) and np.isfinite(ov).any() else np.nan
            if si is None:
                continue
            t0, bos = int(d["t0"].iat[j]), int(d["bos"].iat[j])
            feats["F1"][j] = bool((c[p0:i0 + 1] >= si["e21"][p0:i0 + 1]).all())
            feats["F2"][j] = bool((c[p0:i0 + 1] >= si["e50"][p0:i0 + 1]).all())
            feats["F3"][j] = bool(d["g4now"].iat[j])
            feats["F4"][j] = si["rsi"][i0] < 30
            pb = int(d["poolpb"].iat[j])
            feats["F5"][j] = pb >= 0 and si["rsi"][i0] > si["rsi"][pb]
            feats["F6"][j] = si["rsi"][t0] >= 50
            feats["F7"][j] = si["hist"][t0] > 0
            feats["F8"][j] = l[i0] < si["bb_lo"][i0]
            feats["F9"][j] = bos >= 0 and bool(f["bb_sq"][bos])
            feats["F10"][j] = f["vma20"][i0] > 0 and f["v"][i0] >= 1.5 * f["vma20"][i0]
            feats["F11"][j] = f["rv"][t0] >= 1.0
            feats["F12"][j] = np.isfinite(si["val"][i0]) and X <= si["val"][i0]
            feats["F13"][j] = np.isfinite(si["poc"][t0]) and c[t0] > si["poc"][t0]
            feats["F14"][j] = np.isfinite(si["vwap"][i0]) and c[i0] > si["vwap"][i0]
            feats["F15"][j] = np.isfinite(si["vwap"][t0]) and c[t0] > si["vwap"][t0]
            feats["F16"][j] = f["adx"][i0] >= 20
            feats["F17"][j] = f["chop"][i0] <= 61.8
            feats["F19"][j] = bool(si["d1"][t0])
            L = d["L"].iat[j]
            near = 0.15 * a0
            asia_prev = si["asia"][i0 - 1] if f["gidx"][i0 - 1] == f["gidx"][i0] else np.nan
            ext = (np.isfinite(si["pdl"][i0]) and abs(L - si["pdl"][i0]) <= near) or \
                  (np.isfinite(asia_prev) and abs(L - asia_prev) <= near) or abs(L - 10 * round(L / 10)) <= near
            feats["F20"][j] = bool(ext)
            feats["F21"][j] = not bool(d["second"].iat[j])
    d = d.copy()
    for k, v in cols.items():
        d[k] = v
    for k, v in feats.items():
        d[k] = v
    return d


def tercile_cuts(tf):
    """Speed and overlap terciles of all design-period setups that reached SWEPT (computed once, then frozen)."""
    sets = get_setups(tf)
    f = frame(tf)
    prm = S.PROFILES[tf]
    rows = []
    for side in (1, -1):
        rec = sets[side][0]
        rows.append(pd.DataFrame({"i0": rec[:, S.C_I0].astype(np.int64), "side": side, "atr0": rec[:, S.C_ATR],
                                  "X": rec[:, S.C_X], "t0": rec[:, S.C_I0].astype(np.int64),
                                  "bos": rec[:, S.C_BOS].astype(np.int64), "g4now": False, "poolpb": -1, "L": 0.0,
                                  "second": False}))
    a = pd.concat(rows, ignore_index=True)
    a["year"] = f["year"][a["i0"].to_numpy()]
    a = a[(a.year >= S.DESIGN[0]) & (a.year <= S.DESIGN[1])]
    extra = f.pop("rsi", None)
    try:
        a = pb_features(tf, "K", a.reset_index(drop=True), prm)
    finally:
        if extra is not None:
            f["rsi"] = extra
    q = {"speed_lo": float(a["speed"].quantile(1 / 3)), "speed_hi": float(a["speed"].quantile(2 / 3)),
         "overlap_hi": float(a["overlap"].quantile(2 / 3)), "n": int(len(a))}
    return q


def entries_all(tf, sets, extra=True):
    out = {}
    for e in ("E0", "E1", "E3"):
        d = candidates(tf, "K", e, sets, S.PROFILES[tf])
        out[e] = pb_features(tf, "K", d, S.PROFILES[tf]) if extra else d
    return out


def ptype(d, cuts):
    t = np.where(d["speed"] >= cuts["speed_hi"], "fast", np.where(d["speed"] <= cuts["speed_lo"], "slow", "medium"))
    return t


def later_target(tf, t, rr=2.0):
    """Stopped trades whose rr target was reached later the same gold day."""
    f = frame(tf)
    res = []
    for row in t[t["exit"] == 0].itertuples():
        sa_h = f["h"] if row.side == 1 else -f["l"]
        R = row.E - row.SL
        tgt = row.E + rr * R
        j = int(row.xb) + 1
        g = f["gidx"][int(row.xb)]
        e = j
        while e < len(f["c"]) and f["gidx"][e] == g:
            e += 1
        res.append(e > j and sa_h[j:e].max() >= tgt)
    return float(np.mean(res)) if res else float("nan"), len(res)


def part_p():
    res = {"cuts": {}, "P1": {}, "P2": {}, "P3": {}, "P4": {}, "P5_alone": {}, "P5_inside": {}, "bias": {}}
    for tf in (15, 5, 1):
        if tf in (15, 5):
            S.prepare_extra(frame(tf))
        cuts = tercile_cuts(tf)
        res["cuts"][tf] = cuts
        sets = get_setups(tf)
        E = entries_all(tf, sets, extra=True)
        # P1 pullback types: E0 / E1 / E3, G1 only, 3R, by type and period
        p1 = {}
        for e, d in E.items():
            d = d.copy()
            d["ptype"] = ptype(d, cuts)
            d["choppy"] = d["overlap"] >= cuts["overlap_hi"]
            t = run_trades(tf, "K", d, cost="usd")
            p1[e] = {}
            for ty in ("fast", "medium", "slow"):
                p1[e][ty] = dc(t[t.ptype == ty])
            p1[e]["choppy"] = dc(t[t.choppy])
            p1[e]["all"] = dc(t)
        # breakdowns
        allrec = []
        f = frame(tf)
        bd_cont, bd_n = 0, 0
        for side in (1, -1):
            rec, sa, _ = sets[side]
            for r_ in rec[rec[:, S.C_WHY] == 1]:
                e_ = int(r_[S.C_END])
                g = f["gidx"][e_]
                L, a0 = r_[S.C_L], r_[S.C_ATR]
                j = e_ + 1
                cont = False
                while j < len(f["c"]) and f["gidx"][j] == g:
                    if sa["c"][j] > L:
                        break
                    if sa["l"][j] <= L - 2 * a0:
                        cont = True
                        break
                    j += 1
                bd_cont += cont
                bd_n += 1
        d0 = E["E0"]
        bd_rows = []
        for side in (1, -1):
            rec = sets[side][0]
            bdi = set(np.nonzero(rec[:, S.C_WHY] == 1)[0].tolist())
            bd_rows.append(d0[(d0.side == side) & d0["rec_i"].isin(bdi)])
        tb = run_trades(tf, "K", pd.concat(bd_rows), cost="usd")
        p1["breakdowns"] = {"n": bd_n, "continued_2atr": bd_cont / max(1, bd_n),
                            "E0_on_breakdown_setups": S.stats(tb["r"].to_numpy())}
        res["P1"][tf] = p1
        # P2 traps
        n_recl = n_sec = n_cons = n_res = n_bos = 0
        for side in (1, -1):
            rec = sets[side][0]
            rc = rec[:, S.C_RECL] >= 0
            n_recl += int(rc.sum())
            n_sec += int((rc & (rec[:, S.C_SEC] == 1)).sum())
            bo = rec[:, S.C_BOS] >= 0
            n_bos += int(bo.sum())
            n_cons += int((rc & (rec[:, S.C_CONS] == 1)).sum())
            n_res += int((bo & (rec[:, S.C_RES] > 0)).sum())
        p2 = {"reclaimed": n_recl, "second_sweep_share": n_sec / max(1, n_recl), "bos": n_bos,
              "consolidation_share": n_cons / max(1, n_recl), "hl_reset_share_of_bos": n_res / max(1, n_bos)}
        tE = {e: run_trades(tf, "K", E[e], cost="usd") for e in E}
        p2["stopped_then_2R_same_day"] = {e: later_target(tf, tE[e]) for e in tE}
        t3 = tE["E3"]
        p2["E3_core_second"] = {"with": dc(t3[t3.second]), "without": dc(t3[~t3.second])}
        tA = run_trades(tf, "K", gate(E["E3"], A_GATES), cost="usd")
        p2["E3_A_second"] = {"with": dc(tA[tA.second]), "without": dc(tA[~tA.second])}
        t1 = tE["E1"]
        p2["trapB"] = {"E1_with_consol": dc(t1[t1.consol]), "E3_with_consol": dc(t3[t3.consol]),
                       "E1_with_reset": dc(t1[t1.resets > 0]), "E3_with_reset": dc(t3[t3.resets > 0])}
        # E1 trades on reset / consolidation setups stopped before the setup's trigger
        x = t1[(t1.resets > 0) | t1.consol]
        x = x[x["trig"] >= 0]
        p2["trapB"]["E1_stopped_before_E3_trigger"] = {
            "n": int(len(x)), "share": float(((x["exit"] == 0) & (x["xb"] < x["trig"])).mean()) if len(x) else None}
        res["P2"][tf] = p2
        # P3 entries with the A gates
        p3 = {}
        p3["E0"] = summarize(tf, "K", run_trades(tf, "K", gate(E["E0"], ("G2now", "G3", "G4now", "G6")), cost="usd"))
        p3["E1"] = summarize(tf, "K", run_trades(tf, "K", gate(E["E1"], A_GATES), cost="usd"))
        p3["E3"] = summarize(tf, "K", tA)
        for k_ in p3:
            p3[k_]["dc"] = dc(run_trades(tf, "K", gate(E[k_], ("G2now", "G3", "G4now", "G6") if k_ == "E0"
                                                      else A_GATES), cost="usd"))
        res["P3"][tf] = p3
        if tf == 1:
            log("P done", tf)
            continue
        # P4 exits on A15 / B5 and CORE
        p4 = {}
        modes = (("hold", S.M_HOLD), ("X1 opposite CHoCH", S.M_CHOCH), ("X2 close below HL", S.M_HLB),
                 ("X3 liquidity revisit (close)", S.M_REVCLOSE), ("X4 H1 trend flips", S.M_H1FLIP),
                 ("X5 gave back after +1R", S.M_GAVE), ("X6 RSI < 40", S.M_RSI40), ("X7 stall", S.M_STALL),
                 ("X8 time running out", S.M_LATE), ("X9 12:00 NY sleep close", S.M_SLEEP),
                 ("X10 news", S.M_NEWS))
        for model, dd in (("A", gate(E["E3"], A_GATES)), ("CORE", E["E3"])):
            hold = run_trades(tf, "K", dd, cost="usd")
            p4[model] = {}
            for nm, md in modes:
                t = run_trades(tf, "K", dd, mode=md, cost="usd")
                row = {"all": S.stats(t["r"].to_numpy()).get("meanR"), "n": int(len(t)), **dc(t)}
                if md != S.M_HOLD:
                    # warnings on the fixed hold trades: did the target still come after the rule fired?
                    w = run_trades(tf, "K", hold[[c_ for c_ in dd.columns if c_ in hold.columns]], mode=md,
                                   cost="usd", keep_all=True)
                    w = w.set_index("t0")
                    hh = hold.set_index("t0")
                    fired = w.index[w["exit"] == 3]
                    hf = hh.loc[hh.index.intersection(fired)]
                    row["fired_share"] = float(len(hf) / max(1, len(hh)))
                    row["tp_after_fire"] = float(hf["hit"].mean()) if len(hf) else None
                    row["hold_R_after_fire"] = float(hf["r"].mean()) if len(hf) else None
                    row["n_fired"] = int(len(hf))
                    if md == S.M_NEWS:
                        ny = per(t, 2023, 2026)
                        hy = per(hold, 2023, 2026)
                        row["news_2023_2026"] = {"exit": S.stats(ny["r"].to_numpy()).get("meanR"),
                                                 "hold": S.stats(hy["r"].to_numpy()).get("meanR"), "n": int(len(hy))}
                p4[model][nm] = row
            # TP probability table on the CORE hold trades
            if model == "CORE":
                f = frame(tf)
                cells = {}
                for row_ in hold.itertuples():
                    sa = S.side_arrays(f, row_.side)
                    R = row_.E - row_.SL
                    tp = row_.E + 3 * R
                    seen = set()
                    per_ = "design" if S.DESIGN[0] <= row_.year <= S.DESIGN[1] else (
                        "check" if row_.year >= S.CHECK[0] else None)
                    if per_ is None:
                        continue
                    for j in range(int(row_.t0), int(row_.xb)):
                        togo = (tp - sa["c"][j]) / R
                        hl_ = (1380 - f["msc"][j]) / 60
                        a_ = "<=1R" if togo <= 1 else ("1-2R" if togo <= 2 else ">2R")
                        b_ = "<=1h" if hl_ <= 1 else ("1-3h" if hl_ <= 3 else ("3-6h" if hl_ <= 6 else ">6h"))
                        key = (a_, b_)
                        if key in seen:
                            continue
                        seen.add(key)
                        cells.setdefault(f"{a_} | {b_}", {"design": [], "check": []})[per_].append(bool(row_.hit))
                p4["tp_table"] = {k: {p: (float(np.mean(v)) if v else None, len(v)) for p, v in c_.items()}
                                  for k, c_ in cells.items()}
        res["P4"][tf] = p4
        # P5 standalone modules
        res["P5_alone"][tf] = standalone(tf)
        # P5 inside filters + removal of SP2's own gates
        inside = {}
        base_A = gate(E["E3"], A_GATES)
        tA0 = run_trades(tf, "K", base_A, cost="usd")
        tC0 = run_trades(tf, "K", E["E3"], cost="usd")
        cuts_ov = cuts["overlap_hi"]
        E3 = E["E3"].copy()
        E3["F18"] = E3["overlap"] < cuts_ov
        base_A = gate(E3, A_GATES)
        inside["_base"] = {"A": dc(tA0), "CORE": dc(tC0)}
        for i in range(1, 22):
            k_ = f"F{i}"
            ta = run_trades(tf, "K", base_A[base_A[k_]], cost="usd")
            tc = run_trades(tf, "K", E3[E3[k_]], cost="usd")
            inside[k_] = {"A": dc(ta), "CORE": dc(tc), "keep_A": len(ta) / max(1, len(tA0))}
        for g_ in A_GATES:
            rest = tuple(x for x in A_GATES if x != g_)
            t_ = run_trades(tf, "K", gate(E["E3"], rest), cost="usd")
            inside["without " + g_] = {"A": dc(t_), "keep_A": len(t_) / max(1, len(tA0))}
        # G2 on D1 instead of H4 (measured at the BOS)
        E3d = E["E3"].copy()
        f = frame(tf)
        E3d["g2bos"] = [bool((f["d1_bull"] if s_ == 1 else f["d1_bear"])[b_]) for s_, b_ in zip(E3d.side, E3d.bos)]
        inside["G2 on D1"] = {"A": dc(run_trades(tf, "K", gate(E3d, A_GATES), cost="usd"))}
        res["P5_inside"][tf] = inside
        # bias variants: G1 on H2 / H3 (15 m only)
        if tf == 15:
            for g1 in ("h2", "h3"):
                st = get_setups(tf, "K", g1=g1)
                dq = candidates(tf, "K", "E3", st, S.PROFILES[tf])
                res["bias"]["G1 on " + g1.upper()] = {"A": dc(run_trades(tf, "K", gate(dq, A_GATES), cost="usd")),
                                                      "CORE": dc(run_trades(tf, "K", dq, cost="usd"))}
        log("P done", tf)
    return res


def standalone(tf):
    f = frame(tf)
    n = len(f["c"])
    out = {}
    sig_all = {k: [] for k in ("S1 EMA9/21 cross", "S2 real cross", "S3a RSI up 30", "S3b RSI up 40",
                               "S3c RSI above 70", "S4 MACD hist > 0", "S5 BB wick re-entry", "S6 squeeze breakout",
                               "S7 volume spike", "S8 VWAP bounce")}
    whip = {"raw": [], "real": []}
    follow = {"raw": [], "real": []}
    for side in (1, -1):
        sa = S.side_arrays(f, side)
        si = side_ind(f, side)
        o, h, l, c = sa["o"], sa["h"], sa["l"], sa["c"]
        e9, e21, e50 = sa["e9"], sa["e21"], sa["e50"]
        at = f["atr"]
        tr = sa["h1"]
        prev = lambda x: np.r_[x[0], x[:-1]]
        cross = (e9 > e21) & (prev(e9) <= prev(e21))
        real = np.zeros(n, bool)
        idx = np.nonzero(cross & (c > e9) & (c > e21))[0]
        for i in idx:
            for j in range(i + 1, min(n, i + 4)):
                if f["gidx"][j] != f["gidx"][i]:
                    break
                if e9[j] - e21[j] >= 0.15 * at[j] and c[j] > e9[j] and e21[j] > e50[j]:
                    real[j] = True
                    break
        # whipsaw and follow-through
        back = (e9 < e21) & (prev(e9) >= prev(e21))
        for nm, arr in (("raw", np.nonzero(cross & tr)[0]), ("real", np.nonzero(real & tr)[0])):
            for i in arr:
                j1 = min(n, i + 11)
                whip[nm].append(bool(back[i + 1:j1].any()))
                up, dn = c[i] + at[i], c[i] - at[i]
                res_ = None
                j = i + 1
                while j < n and f["gidx"][j] == f["gidx"][i]:
                    if l[j] <= dn:
                        res_ = False
                        break
                    if h[j] >= up:
                        res_ = True
                        break
                    j += 1
                if res_ is not None:
                    follow[nm].append(res_)
        r_ = si["rsi"]
        hist = si["hist"]
        sq = f["bb_sq"]
        v, vma = f["v"], f["vma20"]
        sigs = {"S1 EMA9/21 cross": cross, "S2 real cross": real,
                "S3a RSI up 30": (r_ > 30) & (prev(r_) <= 30), "S3b RSI up 40": (r_ > 40) & (prev(r_) <= 40),
                "S3c RSI above 70": (r_ > 70) & (prev(r_) <= 70), "S4 MACD hist > 0": (hist > 0) & (prev(hist) <= 0),
                "S5 BB wick re-entry": (l < si["bb_lo"]) & (c > si["bb_lo"]),
                "S6 squeeze breakout": prev(sq) & (c > si["bb_up"]),
                "S7 volume spike": (vma > 0) & (v >= 2 * vma) & (c > o),
                "S8 VWAP bounce": np.isfinite(si["vwap"]) & (l <= si["vwap"]) & (si["vwap"] < c) & (c > o)}
        for k_, m in sigs.items():
            ii = np.nonzero(m & tr & ~f["last"])[0]
            E_ = c[ii]
            SL = E_ - 1.5 * at[ii]
            sig_all[k_].append(pd.DataFrame({"t0": ii, "side": side, "E": E_, "SL": SL, "X": SL, "HL": np.nan,
                                             "year": f["year"][ii], "stop_usd": E_ - SL, "stop_atr": 1.5}))
    for k_, parts in sig_all.items():
        d = pd.concat(parts, ignore_index=True)
        t = run_trades(tf, "K", d, tgt=2.0, cost="usd")
        rnd = random_baseline(tf, "K", t, False, tgt=2.0, cost="usd", n_per=5)
        st = S.stats(t["r"].to_numpy(), t["year"].to_numpy())
        out[k_] = {"n": st["n"], "meanR": st["meanR"], "lo": st["lo"], "hi": st["hi"], "eras_pos": st["eras_pos"],
                   **dc(t), "vs_random": welch(t["r"], rnd)}
    out["_ema_cross"] = {"whipsaw_raw": float(np.mean(whip["raw"])), "whipsaw_real": float(np.mean(whip["real"])),
                         "follow_raw": float(np.mean(follow["raw"])), "follow_real": float(np.mean(follow["real"])),
                         "n_raw": len(whip["raw"]), "n_real": len(whip["real"])}
    return out


# ── P6: the final model the frozen rules leave (E3 + G1 + G6), reported in full ───────────────────────────────
FINAL = ("G6",)


def warnings_table(tf, src, d):
    hold = run_trades(tf, src, d, cost="usd")
    out = {}
    for nm, md in (("X1 opposite CHoCH", S.M_CHOCH), ("X2 close below HL", S.M_HLB),
                   ("X3 liquidity revisit", S.M_REVCLOSE), ("X4 H1 trend flips", S.M_H1FLIP),
                   ("X5 gave back after +1R", S.M_GAVE), ("X6 RSI < 40", S.M_RSI40), ("X7 stall", S.M_STALL),
                   ("X8 time running out", S.M_LATE), ("X9 12:00 NY", S.M_SLEEP)):
        w = run_trades(tf, src, hold[d.columns.intersection(hold.columns)], mode=md, cost="usd", keep_all=True)
        w = w.set_index("t0")
        hh = hold.set_index("t0")
        fired = w.index[w["exit"] == 3]
        both = hh.index.intersection(fired)
        out[nm] = {"fired_share": len(both) / max(1, len(hh)),
                   "tp_after": float(hh.loc[both, "hit"].mean()) if len(both) else None,
                   "hold_R": float(hh.loc[both, "r"].mean()) if len(both) else None,
                   "close_now_R": float(w.loc[both, "r"].mean()) if len(both) else None,
                   "n": int(len(both))}
    return out


def part_final():
    res = {}
    for tf in (15, 5, 1):
        if tf in (15, 5) and "rsi" not in frame(tf):
            S.prepare_extra(frame(tf))
        sets = get_setups(tf)
        d3 = candidates(tf, "K", "E3", sets, S.PROFILES[tf])
        d = gate(d3, FINAL)
        t = run_trades(tf, "K", d, cost="usd")
        row = {"K": summarize(tf, "K", t), "dc": dc(t)}
        row["K_bp"] = summarize(tf, "K", run_trades(tf, "K", d, cost="bp"))
        for cu in (0.15, 0.60):
            row[f"K_cost_{cu}"] = S.stats(run_trades(tf, "K", d, cost="usd", cost_usd=cu)["r"].to_numpy()).get("meanR")
        b1 = random_baseline(tf, "K", t, False, cost="usd")
        rng_ok = []
        row["rand_B1"] = welch(t["r"], b1)
        # B2' for this model: random candles in the H1 trend inside the same hours
        f = frame(tf)
        rng = np.random.default_rng(RNG_SEED + 99 + tf)
        outs = []
        for side in (1, -1):
            sa = S.side_arrays(f, side)
            ok = sa["h1"] & ~f["last"] & (f["msince"] < 840)
            pools = {y: np.nonzero(ok & (f["year"] == y))[0] for y in np.unique(f["year"])}
            q = t[t.side == side]
            T0 = [rng.choice(pools[y], 20) for y in q["year"] if len(pools.get(y, [])) > 0]
            M = [np.full(20, m) for y, m in zip(q["year"], q["stop_atr"]) if len(pools.get(y, [])) > 0]
            if not T0:
                continue
            t0, m = np.concatenate(T0), np.concatenate(M)
            E = sa["c"][t0]
            SL = E - m * f["atr"][t0]
            R = E - SL
            r, *_ = S.sim_many(S.M_HOLD, t0, E, SL, E + 3 * R, SL, SL, sa["h"], sa["l"], sa["c"], f["last"], f["msc"],
                               sa["h1"], np.full(len(f["c"]), 50.0), np.full(len(f["c"]), np.nan), f["news"], 8, tf)
            outs.append(r - COST_USD / R)
        row["rand_same_hours"] = welch(t["r"], np.concatenate(outs))
        row["tgt"] = {str(x): S.stats(run_trades(tf, "K", d, tgt=x, cost="usd")["r"].to_numpy()).get("meanR")
                      for x in (2.0, 3.0, 4.0, 0)}
        row["be15"] = S.stats(run_trades(tf, "K", d, mode=S.M_BE15, cost="usd")["r"].to_numpy()).get("meanR")
        row["sleep"] = S.stats(run_trades(tf, "K", d, mode=S.M_SLEEP, cost="usd")["r"].to_numpy()).get("meanR")
        if tf in (15, 5):
            dd = pb_features(tf, "K", d3, S.PROFILES[tf])
            dd["F18"] = dd["overlap"] < tercile_cuts(tf)["overlap_hi"]
            dg = gate(dd, FINAL)
            tl = run_trades(tf, "K", dg, cost="usd")
            labels = {"H4 agrees (G2)": tl["g2bos"], "EMA 9>21>50 at BOS (G4)": tl["g4bos"],
                      "RV >= 0.7 (G3)": tl["rv6"] >= 0.7}
            for k_, nm in (("F19", "D1 agrees"), ("F21", "A+ no second sweep"), ("F17", "not choppy (CHOP <= 61.8)"),
                           ("F18", "clean pullback"), ("F8", "sweep below lower Bollinger band")):
                labels[nm] = tl[k_]
            row["labels"] = {k_: {"yes": dc(tl[v.to_numpy()]), "no": dc(tl[~v.to_numpy()]),
                                  "share": float(v.mean())} for k_, v in labels.items()}
            row["warnings"] = warnings_table(tf, "K", dg)
            # TD: the final model needs no volume, so it runs exactly
            st = get_setups(tf, "TD")
            dt = gate(candidates(tf, "TD", "E3", st, S.PROFILES[tf]), FINAL)
            tt = run_trades(tf, "TD", dt, cost="usd")
            tt["date"] = pd.to_datetime(frame(tf, "TD")["gday"][tt["t0"].to_numpy()])
            new = tt[tt["date"] >= "2026-02-02"]
            row["TD_new"] = S.stats(new["r"].to_numpy())
            row["TD_new"]["stop_med"] = float(new["stop_usd"].median()) if len(new) else None
            row["TD_new"]["per_week"] = len(new) / 44.0
            row["TD_new_trades"] = [{"date": str(r_.date.date()), "side": "BUY" if r_.side == 1 else "SELL",
                                     "r": round(float(r_.r), 2), "stop_usd": round(float(r_.stop_usd), 2),
                                     "exit": {0: "stop", 1: "target", 2: "day end", 3: "rule"}[int(r_.exit)]}
                                    for r_ in new.itertuples()]
            old = tt[tt["date"] <= "2026-01-30"]
            row["TD_2023_12_2026_01"] = S.stats(old["r"].to_numpy())
            tk = t.copy()
            tk["date"] = pd.to_datetime(frame(tf, "K")["gday"][tk["t0"].to_numpy()])
            row["K_2023_12_2026_01"] = S.stats(tk[tk["date"] >= "2023-12-12"]["r"].to_numpy())
        res[tf] = row
        log("final", tf, row["K"]["n"], round(row["K"]["meanR"], 3), row["dc"])
    return res


# ── P6 risk sizing: which signals a small account can take ────────────────────────────────────────────────────
BALANCES = (60, 100, 250, 500, 1000, 2000, 5000)


def min_balance(stop_usd, risk=0.01, cost=COST_USD):
    """Smallest balance whose 1 % risk covers 0.01 lot (1 oz): (stop $ + cost $) per ounce ÷ risk."""
    return (np.asarray(stop_usd) + cost) / risk


def part_risk():
    res = {}
    for tf in (15, 5):
        sets = get_setups(tf)
        d3 = candidates(tf, "K", "E3", sets, S.PROFILES[tf])
        row = {}
        for nm, gates in (("final", FINAL), ("A", A_GATES)):
            t = run_trades(tf, "K", gate(d3, gates), cost="usd")
            t = t[t["year"] >= 2024]
            st = gate(candidates(tf, "TD", "E3", get_setups(tf, "TD"), S.PROFILES[tf]),
                      FINAL if nm == "final" else ("G2", "G4", "G6"))
            tt = run_trades(tf, "TD", st, cost="usd")
            tt = tt[pd.to_datetime(frame(tf, "TD")["gday"][tt["t0"].to_numpy()]) >= "2026-02-02"]
            for src, x in (("K_2024_2026", t), ("TD_new", tt)):
                s_ = x["stop_usd"].to_numpy()
                row[f"{nm}_{src}"] = {
                    "n": int(len(s_)),
                    "stop_q": {q: float(np.quantile(s_, q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9)} if len(s_) else {},
                    "fit": {b: float((min_balance(s_) <= b).mean()) if len(s_) else None for b in BALANCES},
                    "balance_for_median": float(min_balance(np.median(s_))) if len(s_) else None}
        res[tf] = row
        log("risk", tf, {k: (v["n"], round(v["stop_q"].get(0.5, float("nan")), 2)) for k, v in row.items()})
    return res


def main(argv):
    """python3 -m v4.research.run_sp2 [DIR]  — runs O, P, final and risk, saves part_*.json in DIR (default
    reports/sp2_parts), then writes reports/sp2_retest.md / .json with report_sp2."""
    from . import report_sp2
    out = argv[1] if len(argv) > 1 else os.path.join(OUT, "sp2_parts")
    os.makedirs(out, exist_ok=True)
    for name, fn in (("o", part_o), ("p", part_p), ("final", part_final), ("risk", part_risk)):
        res = fn()
        with open(os.path.join(out, f"part_{name}.json"), "w") as fh:
            json.dump(res, fh, indent=1, default=float)
        log("saved", name)
    report_sp2.main(out)


if __name__ == "__main__":
    main(sys.argv)
