"""TP ladder (Section 10.8) and 0.01-lot sizing. Mirrors f_ladder and f_size in XAU_SMC_v3.pine.

levels: list of (price, name) — armed, untaken T1/T2 liquidity (T3 levels are never passed in).
Round numbers are added here exactly as the Pine code does (3 multiples of roundStep beyond the entry).
"""
import math
from dataclasses import dataclass, field

P = dict(tp1R=1.0, tp2R=2.0, tp3FallbackR=3.0, tp3MinGapR=0.5, tp3MaxR=6.0, tpBuffer=0.20, minRR=2.0,
         gateMode="STRICT_NEAREST", tpMode="HYBRID", minNetRR=0.0, roomMinR=2.0, spreadUSD=0.30, roundStep=50,
         equity=159.34, riskPct=1.0, maxRiskPctMin=3.0, ozPerLot=100.0, exitPlan="AUTO", commissionPerLot=0.0)

OK, RR, LADDER, GEOMETRY, ROOM = 0, 1, 2, 3, 4


@dataclass
class Ladder:
    code: int
    tp1: float = None
    tp2: float = None
    tp3: float = None
    tag: str = "R-proj"
    nearR: float = None
    nearName: str = ""
    nearPx: float = None
    rrNet: float = None


def ladder(d, en, sl, levels, p=P, rooms=(), round_numbers=True):
    """rooms: list of (edge price, name) of opposing daily/weekly S/R areas for the room filter."""
    R = d * (en - sl)
    out = Ladder(OK, nearR=p["tp3MaxR"])
    if R <= 0:
        out.code = GEOMETRY
        return out
    px = [(lv, nm) for lv, nm in levels if d * (lv - en) > 0]
    if round_numbers:
        step = p["roundStep"]
        r0 = math.ceil(en / step) * step if d == 1 else math.floor(en / step) * step
        for k in range(3):
            rp = r0 + d * k * step
            if d * (rp - en) > 0:
                px.append((rp, f"${rp:.0f}"))
    rr = lambda price: (d * (price - en) - p["tpBuffer"]) / R
    near = min(px, key=lambda x: rr(x[0]), default=None)
    nxt = min((x for x in px if rr(x[0]) >= p["minRR"]), key=lambda x: rr(x[0]), default=None)
    if near is not None:
        out.nearR, out.nearName, out.nearPx = rr(near[0]), near[1], near[0]
    if out.nearR < p["minRR"] and (p["gateMode"] == "STRICT_NEAREST" or out.nearR < p["tp1R"] or nxt is None):
        out.code = RR
    # the ladder is always computed (r12), so a setup blocked by the R:R gate still shows its levels
    tp1 = en + d * p["tp1R"] * R
    tp2 = en + d * p["tp2R"] * R
    if p["tpMode"] == "LIQUIDITY":
        if p["gateMode"] == "TP1_SNAP" and out.nearR < p["minRR"] and near is not None:
            tp1 = near[0] - d * p["tpBuffer"]
        if nxt is not None:
            tp2 = nxt[0] - d * p["tpBuffer"]
    r2 = d * (tp2 - en) / R
    c3 = min((x for x in px if r2 + p["tp3MinGapR"] <= rr(x[0]) <= p["tp3MaxR"]), key=lambda x: rr(x[0]), default=None)
    if c3 is None or p["tpMode"] == "R_ONLY":
        tp3 = en + d * max(p["tp3FallbackR"], r2 + 1.0) * R
        tag = "R-proj"
    else:
        tp3 = c3[0] - d * p["tpBuffer"]
        tag = c3[1]
    out.tp1, out.tp2, out.tp3, out.tag = tp1, tp2, tp3, tag
    if out.code == OK and not (d * (tp1 - en) > 0 and d * (tp2 - tp1) > 0 and d * (tp3 - tp2) > 0):
        out.code = LADDER
    out.rrNet = (d * (tp2 - en) - p["spreadUSD"]) / (R + p["spreadUSD"])
    if out.code == OK and p["minNetRR"] > 0 and out.rrNet < p["minNetRR"]:
        out.code = RR
    if out.code == OK and rooms:
        cands = [(d * (edge - en) / R, nm) for edge, nm in rooms if d * (edge - en) / R > 0]
        if cands:
            best = min(cands)
            if best[0] < p["roomMinR"]:
                out.code, out.nearR, out.nearName = ROOM, best[0], best[1]
    return out


PLAN = {"SINGLE_TP1": 1, "SINGLE_TP2": 2, "SINGLE_TP3": 3, "HALF": 4, "THIRDS": 5}


@dataclass
class Size:
    riskPctMin: float
    maxStop: float
    lots: float
    plan: int
    q1: float
    q2: float
    q3: float
    note: str = ""
    status: str = field(default="")


def size(R, p=P):
    """Risk at the 0.01-lot minimum (incl. spread), floor-rounded lots, exit plan. Never rounds up."""
    rpm = 100 * (R + p["spreadUSD"]) * 0.01 * p["ozPerLot"] / p["equity"]
    max_stop = p["equity"] * p["maxRiskPctMin"] / 100 / (0.01 * p["ozPerLot"]) - p["spreadUSD"]
    lots = math.floor(p["equity"] * p["riskPct"] / 100 / (R * p["ozPerLot"]) / 0.01 + 1e-9) * 0.01
    used = max(lots, 0.01)
    auto = 5 if used >= 0.03 - 1e-9 else 4 if used >= 0.02 - 1e-9 else 2
    plan = auto if p["exitPlan"] == "AUTO" else PLAN[p["exitPlan"]]
    note = ""
    if (plan == 5 and used < 0.03 - 1e-9) or (plan == 4 and used < 0.02 - 1e-9):
        note = f"partials need ≥ {'0.03' if plan == 5 else '0.02'} lot"
        plan = 2
    q1 = math.floor(used / 3 / 0.01 + 1e-9) * 0.01 if plan == 5 else math.floor(used / 2 / 0.01 + 1e-9) * 0.01 if plan == 4 else 0.0
    q2 = q1 if plan == 5 else used - q1 if plan == 4 else 0.0
    q3 = used - q1 - q2 if plan == 5 else 0.0
    status = "OK" if rpm <= p["riskPct"] else "AMBER" if rpm <= p["maxRiskPctMin"] else "SKIP"
    return Size(rpm, max_stop, used, plan, q1, q2, q3, note, status)
