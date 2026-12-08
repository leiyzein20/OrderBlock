"""Cross-check of the GBP Confluence Pine script (dist/essential/GBP_Confluence.pine) against the Addendum T engine.

A line-by-line Python port of the script's per-candle logic — sideSig (all 27 triggers, their stops and the
confluences F2–F17), Day.roll (previous-day POC / VAL / VAH) and doExit / doEntry (practice trades) — is run on the
engine's own frames. Indicators (ATR, EMAs, RSI, MACD, Bollinger, ADX) are taken from the engine frame, because
TradingView computes them with its ta.* functions; what is checked is the script's own rules and state.

  * triggers and stops: every event of the port must equal the engine's event, stop for stop (after warm-up);
  * confluences F2–F17: flag for flag (F1 is the higher-timeframe trend, built as in GBP_Signals);
  * volume profile: the port's previous-day POC / VAL / VAH on 5-minute candles equal the engine's daily levels;
  * practice trades: for each preset, the port's trades (entry, exit candle, exit price, nights) equal the
    engine's combo_trades one for one.

Usage: PYTHONPATH=. python3 -m v4.research.gbp_conf_port_check
"""
import math

import numpy as np
import pandas as pd

from v4.research import run_gbp4 as G

NAMES = G.TRIG + G.VTRIG          # script trigger numbers 1..27 in this order
WARM = 300
PIP = 1e-4


def lowest(x, k):
    return pd.Series(x).rolling(k, min_periods=k).min().to_numpy()


def highest(x, k):
    return pd.Series(x).rolling(k, min_periods=k).max().to_numpy()


def prev(x):
    return np.r_[np.nan, x[:-1]]


def regression(close, W=50):
    """ta.linreg(close, 50, 0), slope and the residual sd exactly as the script computes them (variance formula)."""
    n = len(close)
    fit = np.full(n, np.nan)
    k = np.full(n, np.nan)
    sd = np.full(n, np.nan)
    x = np.arange(W) - (W - 1) / 2.0
    sxx = (x * x).sum()
    win = np.lib.stride_tricks.sliding_window_view(close, W)
    ym = win.mean(1)
    b = ((win - ym[:, None]) * x).sum(1) / sxx
    fit[W - 1:] = ym + b * (W - 1) / 2.0
    k[W - 1:] = b
    var = win.var(1)
    sd[W - 1:] = np.sqrt(np.maximum(W * var - b * b * 10412.5, 0) / (W - 2))
    return fit, k, sd


def port_side(f, side):
    """sideSig of the script for one side. Returns events (n x 27), stops (n x 27, structure level) and flags (n x 17)."""
    v = G.view(f, side)
    s = 1.0 if side == 1 else -1.0
    o, h, l, c = v["o"], v["h"], v["l"], v["c"]
    n = f["n"]
    atr = f["atr"]
    rr, xm, xg, x9, x50 = v["rsi"], v["macd"], v["msig"], v["e9"], v["e50"]
    xbl = v["blo"]
    xbu = v["bup"]
    xpd = v["pdl"]
    vol = f["vol"]
    xpoc = v["poc"] if vol else np.full(n, np.nan)
    xval = v["val"] if vol else np.full(n, np.nan)
    vv = f["v"] if vol else np.zeros(n)
    vavg = f["vavg"] if vol else np.full(n, np.nan)
    m = f["ny_min"]
    fx = f["fx"]
    newDay = np.r_[True, fx[1:] != fx[:-1]]
    lrE, lrK, lrSd = regression(f["c"])
    lo3, lo5, lo10, lo20 = lowest(l, 3), lowest(l, 5), lowest(l, 10), lowest(l, 20)
    lo40, hi40 = prev(lowest(l, 40)), prev(highest(h, 40))
    hi20p = prev(highest(h, 20))
    rLow = lowest(rr, 3) <= 40
    bTch = highest(xbl - l, 3) >= 0
    rg = h - l
    lw = np.minimum(o, c) - l
    EV = np.zeros((n, 27), bool)
    SX = np.full((n, 27), np.nan)
    FL = np.zeros((n, 17), bool)
    st = dict(la=None, lA=np.nan, rA=np.nan, mA=np.nan, lb=None, lB=np.nan, ha=None, hA=np.nan, hb=None, hB=np.nan,
              sv=[np.nan] * 5, si=[None] * 5, rOn=False, rL=np.nan, rT=None, fOn=False, fT=np.nan, fB=np.nan,
              fG=None, oOn=False, oT=np.nan, oB=np.nan, oD=None, dOn=False, dN=np.nan, dS=np.nan, dOp=np.nan,
              dLo=np.nan, vDn=False, lastDiv=None, lastSw=None)
    lt = lambda a, b: (not np.isnan(a)) and (not np.isnan(b)) and a < b
    for t in range(n):
        pl = t >= 6 and l[t - 3] < min(l[t - 4], l[t - 5], l[t - 6]) and l[t - 3] < min(l[t - 2], l[t - 1], l[t])
        ph = t >= 6 and h[t - 3] > max(h[t - 4], h[t - 5], h[t - 6]) and h[t - 3] > max(h[t - 2], h[t - 1], h[t])
        zin = (st["fOn"] and t - st["fG"] <= 30 and l[t] <= st["fT"] and h[t] >= st["fB"]) or \
              (st["oOn"] and t - st["oD"] <= 50 and l[t] <= st["oT"] and h[t] >= st["oB"])
        divR = divM = e13 = e16 = e17 = e22 = e25 = False
        s16 = s17 = s25 = np.nan
        if pl:
            p = t - 3
            if st["la"] is not None and 5 <= p - st["la"] <= 50 and lt(l[t - 3], st["lA"]):
                divR = lt(st["rA"], rr[t - 3]) and rr[t - 3] < 40
                divM = lt(st["mA"], xm[t - 3]) and xm[t - 3] < 0
            st["lb"], st["lB"] = st["la"], st["lA"]
            st["la"], st["lA"], st["rA"], st["mA"] = p, l[t - 3], rr[t - 3], xm[t - 3]
            st["sv"] = [l[t - 3]] + st["sv"][:4]
            st["si"] = [p] + st["si"][:4]
            st["dOn"] = False
            if st["lb"] is not None and 10 <= p - st["lb"] <= 60 and abs(st["lA"] - st["lB"]) <= 0.3 * atr[t - 3]:
                N = h[t - 3]
                for j in range(4, t - st["lb"] + 1):
                    N = max(N, h[t - j])
                st["dN"], st["dS"] = N, min(st["lA"], st["lB"])
                st["dOn"] = c[t - 1] <= N and c[t - 2] <= N
        if ph:
            st["hb"], st["hB"] = st["ha"], st["hA"]
            st["ha"], st["hA"] = t - 3, h[t - 3]
        if divR:
            st["lastDiv"] = t
        if st["rOn"]:
            if t - st["rT"] > 12:
                st["rOn"] = False
            elif l[t] <= st["rL"] + 0.2 * atr[t] and c[t] > st["rL"]:
                e13 = True
                st["rOn"] = False
        if not np.isnan(st["hA"]) and c[t] > st["hA"] and c[t - 1] <= st["hA"]:
            st["rOn"], st["rL"], st["rT"] = True, st["hA"], t
        if st["fOn"] and t - st["fG"] > 30:
            st["fOn"] = False
        if st["fOn"] and l[t] <= st["fT"]:
            e16 = c[t] > st["fB"] and c[t] > o[t]
            s16 = min(l[t], st["fB"])
            st["fOn"] = False
        if t >= 2 and l[t] > h[t - 2] and l[t] - h[t - 2] >= 0.3 * atr[t]:
            st["fOn"], st["fT"], st["fB"], st["fG"] = True, l[t], h[t - 2], t
        if st["oOn"] and t - st["oD"] > 50:
            st["oOn"] = False
        if st["oOn"] and l[t] <= st["oT"]:
            e17 = c[t] > st["oB"] and c[t] > o[t]
            s17 = min(l[t], st["oB"])
            st["oOn"] = False
        if t >= 8 and not np.isnan(st["hA"]) and c[t] - o[t - 3] >= 2 * atr[t] and c[t] > st["hA"]:
            j = 0
            for i in range(4, 9):
                if j == 0 and c[t - i] < o[t - i]:
                    j = i
            if j > 0:
                st["oOn"], st["oT"], st["oB"], st["oD"] = True, h[t - j], l[t - j], t
        if st["dOn"] and t - st["la"] <= 30 and c[t] > st["dN"]:
            e22 = True
            st["dOn"] = False
        if newDay[t]:
            st["dOp"], st["dLo"], st["vDn"] = o[t], l[t], False
        else:
            st["dLo"] = min(st["dLo"], l[t])
        if not st["vDn"] and lt(st["dOp"], xval[t]) and 120 <= m[t] < 720 and c[t] > xval[t] and c[t - 1] <= xval[t]:
            e25, s25, st["vDn"] = True, st["dLo"], True
        e14 = st["la"] is not None and t - st["la"] <= 50 and l[t] < st["lA"] and c[t] > st["lA"]
        if e14:
            st["lastSw"] = t
        near = e18 = False
        for j in range(6):
            jj = min(j, 4)
            if j == 5:
                S = xpd[t]
            else:
                S = st["sv"][jj] if st["si"][jj] is not None and t - st["si"][jj] <= 200 else np.nan
            if not np.isnan(S):
                if abs(l[t] - S) <= 0.15 * atr[t] and c[t] > S + 0.1 * atr[t] and c[t] > o[t]:
                    e18 = True
                if (S <= l[t] and l[t] - S <= 0.5 * atr[t]) or (lo3[t] <= S < c[t]):
                    near = True
        R1 = math.floor(l[t] / 0.005 + 1e-7) * 0.005
        R2 = math.floor(c[t] / 0.005 + 1e-7) * 0.005
        near = near or l[t] - R1 <= 0.5 * atr[t] or (R2 - 0.005 if R2 >= c[t] else R2) >= lo3[t]
        e19 = False
        if st["lb"] is not None and st["lA"] > st["lB"] and t - st["la"] <= 60:
            L = st["lB"] + (st["lA"] - st["lB"]) * (t - st["lb"]) / (st["la"] - st["lb"])
            e19 = l[t] <= L + 0.1 * atr[t] and c[t] > L and c[t] > o[t]
        e20 = False
        if st["hb"] is not None and st["hA"] < st["hB"]:
            U = st["hB"] + (st["hA"] - st["hB"]) * (t - st["hb"]) / (st["ha"] - st["hb"])
            U1 = st["hB"] + (st["hA"] - st["hB"]) * (t - 1 - st["hb"]) / (st["ha"] - st["hb"])
            e20 = c[t - 1] <= U1 and c[t] > U
        chL = s * lrE[t] - 2 * lrSd[t]
        g = lambda x, d: x[t - d] if t - d >= 0 else np.nan
        b2 = g(o, 2) - g(c, 2)
        ev = [
            g(rr, 1) < 30 and rr[t] >= 30,
            divR,
            g(xm, 1) <= g(xg, 1) and xm[t] > xg[t],
            divM,
            g(x9, 1) <= g(x50, 1) and x9[t] > x50[t],
            g(c, 1) < g(o, 1) and c[t] > o[t] and o[t] <= g(c, 1) and c[t] >= g(o, 1) and c[t] - o[t] > g(o, 1) - g(c, 1),
            rg[t] > 0 and lw[t] >= 2 * abs(c[t] - o[t]) and lw[t] >= 0.6 * rg[t] and c[t] >= h[t] - rg[t] / 3
            and rg[t] >= 0.5 * atr[t] and l[t] <= lo5[t],
            g(h, 1) <= g(h, 2) and g(l, 1) >= g(l, 2) and c[t] > g(h, 2),
            b2 > 0 and b2 >= 0.5 * g(atr, 2) and abs(g(c, 1) - g(o, 1)) <= 0.3 * b2 and c[t] > o[t]
            and c[t] > (g(o, 2) + g(c, 2)) / 2,
            g(c, 1) < g(xbl, 1) and c[t] > xbl[t],
            g(f["bbw"], 1) <= g(f["bbq"], 1) and c[t] > xbu[t],
            c[t] > hi20p[t],
            e13, e14,
            hi40[t] - lo40[t] <= 8 * atr[t] and l[t] < lo40[t] and c[t] > lo40[t],
            e16, e17, e18, e19, e20,
            s * lrK[t] > 0 and l[t] <= chL and c[t] > chL,
            e22,
            l[t] <= xpoc[t] + 0.1 * atr[t] and l[t] >= xpoc[t] - 0.5 * atr[t] and c[t] > xpoc[t] and c[t] > o[t],
            l[t] <= xval[t] + 0.1 * atr[t] and l[t] >= xval[t] - 0.5 * atr[t] and c[t] > xval[t] and c[t] > o[t],
            e25,
            c[t] > hi20p[t] and vv[t] >= 2 * vavg[t],
            vv[t] >= 3 * vavg[t] and rg[t] > 0 and lw[t] >= 0.5 * rg[t] and c[t] >= l[t] + 0.5 * rg[t] and l[t] <= lo20[t],
        ]
        sx = {1: lo5[t], 2: g(l, 3), 3: lo5[t], 4: g(l, 3), 5: lo10[t], 6: min(l[t], g(l, 1)), 8: g(l, 2), 9: lo3[t],
              10: lo3[t], 11: v["bmid"][t], 12: lo5[t], 16: s16, 17: s17, 20: lo10[t], 22: st["dS"], 25: s25,
              26: lo5[t]}
        for k in range(27):
            EV[t, k] = bool(ev[k])
            SX[t, k] = sx.get(k + 1, l[t])
        FL[t] = [False, c[t] > x50[t], x9[t] > x50[t], c[t] > v["e200"][t], rLow[t], rr[t] >= 50,
                 v["mh"][t] > g(v["mh"], 1), near, bTch[t], c[t] > o[t] and c[t] >= l[t] + 0.6 * rg[t],
                 120 <= m[t] < 720, st["lastDiv"] is not None and t - st["lastDiv"] <= 9, zin,
                 f["adx"][t] >= 25, f["adx"][t] < 20, st["lastSw"] is not None and t - st["lastSw"] <= 9,
                 bool(vol) and vv[t] >= 1.5 * vavg[t]]
    return EV, SX, FL


def check_triggers(f, label):
    bad = 0
    for side in (1, -1):
        EV, SX, FL = port_side(f, side)
        v, E, Fm = G.signals(f, side)
        names = NAMES if f["vol"] else G.TRIG
        for k, name in enumerate(names):
            ev, sl = E[name]
            a = EV[WARM:, k]
            b = ev[WARM:].astype(bool)
            nd = int((a != b).sum())
            i = np.nonzero(a & b)[0] + WARM
            ds = np.nanmax(np.abs((SX[i, k] - 0.1 * f["atr"][i]) - sl[i])) if len(i) else 0.0
            if nd or ds > 1e-9:
                bad += 1
                print(f"  {label} side {side:+d} {name}: event diffs {nd}, max stop diff {ds:.2e} ({int(b.sum())} events)")
        for j in range(1, 17 if f["vol"] else 16):
            nd = int((FL[WARM:, j] != Fm[WARM:, j]).sum())
            if nd:
                bad += 1
                print(f"  {label} side {side:+d} F{j + 1}: {nd} differences")
        print(f"  {label} side {side:+d}: {int(EV[WARM:].sum())} events over 27 triggers checked")
    return bad


def port_profile(src):
    """Day.roll of the script on 5-minute candles: previous-day POC / VAL / VAH for every candle."""
    fx = G.fxday(src.index.as_unit("ns").asi8)
    lo, hi, vol = src["low"].to_numpy(), src["high"].to_numpy(), src["volume"].to_numpy()
    n = len(src)
    out = np.full((n, 3), np.nan)
    vp, bLo, bHi = {}, None, None
    cur = (np.nan, np.nan, np.nan)
    for t in range(n):
        if t == 0 or fx[t] != fx[t - 1]:
            cur = (np.nan, np.nan, np.nan)
            if bLo is not None:
                N = bHi - bLo + 1
                hist = [vp.get(bLo + b, 0.0) for b in range(N)]
                tot = sum(hist)
                pv, pk = -1.0, 0
                for b in range(N):
                    if hist[b] > pv:
                        pv, pk = hist[b], b
                if tot > 0:
                    a = z = pk
                    acc = pv
                    while acc < 0.7 * tot:
                        up = hist[z + 1] if z + 1 < N else -1.0
                        dn = hist[a - 1] if a > 0 else -1.0
                        if up < 0 and dn < 0:
                            break
                        if up >= dn:
                            z += 1
                            acc += up
                        else:
                            a -= 1
                            acc += dn
                    cur = ((bLo + pk) * PIP, (bLo + a - 0.5) * PIP, (bLo + z + 0.5) * PIP)
            vp, bLo, bHi = {}, None, None
        li, hi_ = int(round(lo[t] / PIP)), int(round(hi[t] / PIP))
        w = vol[t] / (hi_ - li + 1)
        for b in range(li, hi_ + 1):
            vp[b] = vp.get(b, 0.0) + w
        bLo = li if bLo is None else min(bLo, li)
        bHi = hi_ if bHi is None else max(bHi, hi_)
        out[t] = cur
    return out


def check_profile(src):
    out = port_profile(src)
    f = G.frame(src, "5m", {}, True)
    bad = 0
    for k, name in enumerate(("poc", "val", "vah")):
        a, b = out[:, k], f[name]
        both = np.isfinite(a) & np.isfinite(b)
        diff = int((np.abs(a[both] - b[both]) > 1e-9).sum()) + int((np.isfinite(a) != np.isfinite(b))[WARM:].sum())
        bad += diff > 0
        print(f"  profile {name}: {int(both.sum())} candles compared, {diff} differences")
    return bad


def port_trades(f, side, trig, ex, a, b):
    """doExit / doEntry of the script, fed with the engine's events, stops (incl. -0.1 ATR) and confluences."""
    v, E, Fm = G.sig(f, side)
    ev, sl = E[trig]
    o, h, l, c = v["o"], v["h"], v["l"], v["c"]
    n = f["n"]
    tgt, maxb = {"X1 1.5R": (1.5, 24), "X2 2R": (2.0, 24), "X3 3R": (3.0, 24), "X4 trailing": (math.inf, 100)}[ex]
    lim = 2 * 3600 * 10 ** 9 if f["tf"] in G.INTRA else 4 * 86400 * 10 ** 9
    gap = np.r_[False, (f["t"][1:] - f["te"][:-1]) > lim]
    fx = f["fx"]
    newDay = np.r_[True, fx[1:] != fx[:-1]]
    wd = (fx.astype(np.int64) + 3) % 7
    xs = c < prev(lowest(l, 10))
    on, lastX, out = False, -1, []
    for t in range(n):
        if on and t > t0:
            px = None
            if gap[t]:
                px, xb = c[t - 1], t - 1
            else:
                if newDay[t] and t >= t0 + 2:
                    nights += 3 if wd[t - 1] == 2 else 1
                xb = t
                if l[t] <= SL:
                    px = min(o[t], SL)
                elif h[t] >= TP:
                    px = TP
                elif ex == "X4 trailing" and xs[t]:
                    px = c[t]
                elif t - t0 >= maxb:
                    px = c[t]
            if px is not None:
                out.append((t0, xb, round(px, 7), nights))
                on, lastX = False, xb
        conf = (a < 0 or Fm[t, a]) and (b < 0 or Fm[t, b])
        if ev[t] and f["ok"][t] and conf and not on and lastX < t and np.isfinite(sl[t]):
            SL = min(sl[t], c[t] - 3 * PIP)
            R = c[t] - SL
            TP = c[t] + tgt * R
            on, t0, nights = True, t, 0
    return out


def check_trades(f, label, trig, ex, a, b):
    d = G.combo_trades(f, trig, ex, a, b, ["design", "check", "holdout", ""])
    bad = 0
    for side in (1, -1):
        mine = port_trades(f, side, trig, ex, a, b)
        x = d[d["side"] == side]
        x = x[~((x["why"] == 3) & (x["xb"] == f["n"] - 1))]
        eng = [(int(r.t0), int(r.xb), round(float(r.px), 7), int(r.nights)) for r in x.itertuples()]
        diff = len(set(mine) ^ set(eng))
        bad += diff > 0
        print(f"  {label} {trig} F{a + 1 if a >= 0 else '-'} F{b + 1 if b >= 0 else '-'} {ex} side {side:+d}: "
              f"script {len(mine)} trades, engine {len(eng)}, differences {diff}")
    return bad


def main():
    bad = 0
    fv = G.frames_for("1h", "volume")["f"]
    print("1h, Oanda with tick volume (all 27 triggers):")
    bad += check_triggers(fv, "1h vol")
    G._SIG.clear()
    f4 = G.frames_for("4h", "price")["f"]
    print("4h, Oanda + Twelve Data (22 price triggers):")
    bad += check_triggers(f4, "4h")
    print("practice trades (presets):")
    f4v = G.frames_for("4h", "volume")["f"]
    bad += check_trades(f4v, "P1 4h", "VA_REENTRY", "X2 2R", 9, 16)
    bad += check_trades(f4, "P2 4h", "PINBAR", "X3 3R", 7, 14)
    f15 = G.frames_for("15m", "volume")["f"]
    bad += check_trades(f15, "P3 15m", "RSI_OS", "X2 2R", 7, 16)
    bad += check_trades(fv, "P4 1h", "VOL_BO", "X1 1.5R", 10, 13)
    f5 = G.frames_for("5m", "price")["f"]
    bad += check_trades(f5, "P5 5m", "ENGULF", "X4 trailing", 10, 12)
    f1 = G.frames_for("1h", "price")["f"]
    bad += check_trades(f1, "P6 1h", "BB_REENTRY", "X3 3R", 4, 15)
    print("previous-day volume profile (5-minute candles, 2015):")
    src = G.load_oanda_vol()
    bad += check_profile(src[(src.index >= "2015-01-01") & (src.index < "2016-01-01")])
    print("RESULT:", "all equal" if bad == 0 else f"{bad} checks with differences")


if __name__ == "__main__":
    main()
