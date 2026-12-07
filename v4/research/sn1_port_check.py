"""Cross-check of the SN1 Pine script (dist/essential/XAU_SN1_Sniper.pine) against the research engine.

A line-by-line Python port of the script's per-candle logic (clock, in-script H1 / H4 / D1, hand-made swing points,
pools, the state machine, the trigger reasons and the trade exits) is run on the same candles as the engine's final
SN-15 / SN-5 model (gate G6 only, $0.30 cost). The script's trades must match the engine's trades one for one.
ATR and the chart EMAs are taken from the engine frame (TradingView computes them with ta.atr / ta.ema).

Usage: python3 -m v4.research.sn1_port_check [TF ...]   (default 15 5; Twelve Data candles, data/xauusd_m5_utc_latest.csv)
"""
import sys

import numpy as np
import pandas as pd

from v4.research import run_sp2 as RS
from v4.research.xauval import sp2 as S


class Htf:
    def __init__(self):
        self.key, self.lc, self.pend, self.e20, self.e50, self.n, self.bull, self.bear = -1, np.nan, False, np.nan, np.nan, 0, False, False

    def fin(self, c):
        self.e20 = c if np.isnan(self.e20) else self.e20 + 2.0 / 21.0 * (c - self.e20)
        self.e50 = c if np.isnan(self.e50) else self.e50 + 2.0 / 51.0 * (c - self.e50)
        self.n += 1
        self.bull = c > self.e50 and self.e20 > self.e50
        self.bear = c < self.e50 and self.e20 < self.e50

    def feed(self, day, ms, msc, close, blk):
        key = day * 100 + ms // blk
        if self.pend and key != self.key:
            self.fin(self.lc)
        self.key = key
        self.lc = close
        ends = msc % blk == 0 or msc >= 1380
        self.pend = not ends
        if ends:
            self.fin(close)


class Side:
    def __init__(self, s):
        self.s = s
        self.pl, self.pb = [], []
        self.lastPH = np.nan
        self.st = 0
        self.open = False
        self.lastX = -1
        self.trades = []


def run(tf, cost=0.30, win=True):
    f = RS.frame(tf, "TD")
    prm = S.PROFILES[tf]
    K, AGE, RCL, BOSN, HLN = prm["k"], prm["pool_age"], prm["reclaim"], prm["bos_n"], prm["hl_n"]
    o, h, l, c, t_ns = f["o"], f["h"], f["l"], f["c"], f["t"]
    atr, e9, e21, e50 = f["atr"], f["e9"], f["e21"], f["e50"]
    msince = f["msince"].astype(int)
    n = len(c)
    H1, H4, D1 = Htf(), Htf(), Htf()
    SD = [Side(1), Side(-1)]
    day = 0
    h1b = np.zeros(n, bool)
    h4b = np.zeros(n, bool)
    newday = np.zeros(n, bool)

    def shv(t):
        if t < 2 * K:
            return np.nan
        p = t - K
        for j in range(1, K + 1):
            if h[p] <= h[p - j] or h[p] < h[p + j]:
                return np.nan
        return h[p]

    def slv(t):
        if t < 2 * K:
            return np.nan
        p = t - K
        for j in range(1, K + 1):
            if l[p] >= l[p - j] or l[p] > l[p + j]:
                return np.nan
        return l[p]

    def shut(d, px, xb, why):
        r = (px - d.E) / d.R - cost / d.R
        d.open = False
        d.lastX = xb
        d.trades.append(dict(side=d.s, t0=d.t0, E=d.s * d.E, SL=d.s * d.SL, xb=xb, why=why, r=r))

    for t in range(n):
        ms = msince[t]
        msc = ms + tf
        nd = t == 0 or ms < msince[t - 1] or (t_ns[t] - t_ns[t - 1]) >= 72_000 * 1_000_000_000
        newday[t] = nd
        lastB = msc >= 1380
        sh, sl = shv(t), slv(t)
        if nd:
            day += 1
            for d in SD:
                if d.open:
                    shut(d, d.s * c[t - 1], t - 1, "day end (gap)")
                if d.st != 0:
                    d.st = 0
        H1.feed(day, ms, msc, c[t], 60)
        H4.feed(day, ms, msc, c[t], 240)
        D1.feed(day, ms, msc, c[t], 1440)
        h1b[t], h4b[t] = H1.bull, H4.bull
        for d in SD:
            s = d.s
            hh = h[t] if s == 1 else -l[t]
            ll = l[t] if s == 1 else -h[t]
            cc = s * c[t]
            plNow = sl if s == 1 else -sh
            phNow = sh if s == 1 else -sl
            g1 = H1.bull if s == 1 else H1.bear
            # manage
            if d.open and t > d.t0:
                if ll <= d.SL:
                    shut(d, d.SL, t, "STOP")
                elif hh >= d.TP:
                    shut(d, d.TP, t, "TARGET")
                elif lastB:
                    shut(d, cc, t, "day end")
            # pivots and pools
            if not np.isnan(phNow):
                d.lastPH = phNow
            if not np.isnan(plNow):
                d.pl.append(plNow)
                d.pb.append(t - K)
            swept = np.nan
            for q in range(len(d.pl) - 1, -1, -1):
                lv = d.pl[q]
                if t - d.pb[q] > AGE:
                    del d.pl[q], d.pb[q]
                elif ll < lv:
                    swept = lv if np.isnan(swept) else min(swept, lv)
                    del d.pl[q], d.pb[q]
            if d.st == 0 and not np.isnan(swept) and g1 and not np.isnan(d.lastPH) and d.lastPH > cc:
                d.st, d.i0, d.L, d.X, d.LH, d.a0, d.down, d.bos, d.hlc = 1, t, swept, ll, d.lastPH, atr[t], 0, -1, -1
            if d.st in (1, 2):
                if ll < d.X:
                    d.X = ll
                d.down = d.down + 1 if cc < d.L - 0.3 * d.a0 else 0
                if d.down >= 2:
                    d.st = 0
                else:
                    if d.st == 1:
                        if cc > d.L:
                            d.st = 2
                        elif t - d.i0 >= RCL:
                            d.st = 0
                    if d.st == 2:
                        if cc > d.LH:
                            d.st, d.bos, d.HH = 3, t, hh
                        elif t - d.i0 > BOSN:
                            d.st = 0
            if d.st in (3, 4):
                if cc < d.X:
                    d.st = 0
                elif t - d.bos > HLN:
                    d.st = 0
                else:
                    fire = False
                    if d.st == 4:
                        if ll < d.HL:
                            d.st = 3
                        elif cc > d.HH and t > d.hlc:
                            fire = True
                    if fire:
                        d.st = 0
                        why = "day end" if lastB else "time" if (win and ms >= 840) else "busy" if (d.open or d.lastX >= t) else ""
                        if why == "":
                            d.E, d.SL = cc, d.X - 0.25 * d.a0
                            d.R = d.E - d.SL
                            d.TP = d.E + 3.0 * d.R
                            d.t0, d.open = t, True
                    else:
                        if d.st == 3 and not np.isnan(plNow) and t - K > d.bos and plNow > d.X:
                            d.st, d.HL, d.hlc = 4, plNow, t
                        d.HH = max(d.HH, hh)
    trades = pd.DataFrame(SD[0].trades + SD[1].trades).sort_values("t0").reset_index(drop=True)
    gchg = np.r_[True, f["gidx"][1:] != f["gidx"][:-1]]
    return trades, dict(h1_bull=float(np.mean(h1b == f["h1_bull"])), h4_bull=float(np.mean(h4b == f["h4_bull"])),
                        newday=float(np.mean(newday == gchg)), n=n)


def engine(tf):
    st = RS.get_setups(tf, "TD")
    d = RS.gate(RS.candidates(tf, "TD", "E3", st, S.PROFILES[tf]), RS.FINAL)
    t = RS.run_trades(tf, "TD", d, cost="usd")
    t = t.assign(E=np.where(t["side"] == 1, t["E"], -t["E"]), SL=np.where(t["side"] == 1, t["SL"], -t["SL"]))
    return t[["side", "t0", "E", "SL", "xb", "r"]].sort_values("t0").reset_index(drop=True)


def main(argv):
    tfs = [int(a) for a in argv] or [15, 5]
    for tf in tfs:
        p, agree = run(tf)
        e = engine(tf)
        m = p.merge(e, on=["side", "t0"], how="outer", suffixes=("_pine", "_eng"), indicator=True)
        both = m[m["_merge"] == "both"]
        same = (np.isclose(both["E_pine"], both["E_eng"]) & np.isclose(both["SL_pine"], both["SL_eng"])
                & (both["xb_pine"] == both["xb_eng"]) & np.isclose(both["r_pine"], both["r_eng"]))
        print(f"\n{tf}m  candles {agree['n']:,}  same bar state: H1 {agree['h1_bull']:.4%}  H4 {agree['h4_bull']:.4%}  "
              f"new day {agree['newday']:.4%}")
        print(f"  trades: port {len(p)}, engine {len(e)}, matched {len(both)}, identical {int(same.sum())}, "
              f"port only {int((m['_merge'] == 'left_only').sum())}, engine only {int((m['_merge'] == 'right_only').sum())}")
        print(f"  mean R: port {p['r'].mean():+.3f}, engine {e['r'].mean():+.3f}")
        bad = m[(m["_merge"] != "both")]
        if len(bad) or (~same).any():
            cols = ["side", "t0", "E_pine", "E_eng", "xb_pine", "xb_eng", "r_pine", "r_eng", "_merge"]
            print(pd.concat([bad, both[~same]])[cols].head(20).to_string())


if __name__ == "__main__":
    main(sys.argv[1:])
