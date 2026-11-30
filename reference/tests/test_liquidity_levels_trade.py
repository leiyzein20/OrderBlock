"""Course 2 fixtures EQ1-EQ3, L-A..L-C, DOL scoring, KL1-KL3, B2, E1/E2/E2-CC, P1-P9, BT1-BT6,
plus prompt tests SR1-SR5, LQ1, LQ6 and PB1."""
import math

from reference.bars import Bar
from reference.liquidity import (EqClusterer, Level, eq_tol, tier, judas, target_score, round_bonus,
                                 pocket_band, merge_display, BROKEN, PENDING, WATCH, ARMED, CONFIRMED)
from reference.keylevels import kl_score, kl_grade, KeyLevelEngine
from reference import sr
from reference import trade as tr


# ---------------- EQ v2 ----------------
def eq_closes(n=150, override=None):
    c = [3630.0] * n
    for k, v in (override or {}).items():
        c[k] = v
    return c


def test_eq1_three_touch_cluster():
    tol = eq_tol(3.00)
    assert round(tol, 2) == 0.30
    q = EqClusterer(1, tol)
    closes = eq_closes()
    q.add({"lvl": 3637.30, "bi": 100}, closes)
    c = q.add({"lvl": 3637.50, "bi": 112}, closes)
    c = q.add({"lvl": 3637.20, "bi": 131}, closes)
    assert c is not None and c["level"] == 3637.50 and c["touches"] == 3
    # EQ2: P4 3,636.70 is $0.50 from the nearest member -> not joined
    assert q.add({"lvl": 3636.70, "bi": 140}, closes) is None and c["touches"] == 3


def test_eq3_close_between_breaks_p1():
    q = EqClusterer(1, 0.30)
    closes = eq_closes(override={105: 3637.60})
    q.add({"lvl": 3637.30, "bi": 100}, closes)
    assert q.add({"lvl": 3637.50, "bi": 112}, closes) is None
    c = q.add({"lvl": 3637.20, "bi": 131}, closes)
    assert c["level"] == 3637.50 and c["touches"] == 2
    assert [m["lvl"] for m in c["members"]] == [3637.50, 3637.20]


# ---------------- SWEEP v2 (5m ATR 3.00: penMin 0.20, penMax 3.00, acceptBuf 1.50, dispMin 1.50) ----------------
def asian_high():
    return Level("AsiaH", 1, 3662.40, 3.00)


def test_la_valid_sweep_confirmed():
    L = asian_high()
    assert L.step(Bar(3660.90, 3664.10, 3660.50, 3661.20), 0) == "SWEPT"
    assert L.sweep_extreme == 3664.10 and not L.oversized
    wick = (3664.10 - 3661.20) / (3664.10 - 3660.50)
    assert round(wick, 2) == 0.81
    assert L.step(Bar(3661.20, 3661.50, 3659.50, 3659.80), 1) is None      # 15:25: one close below L
    # 15:30: second consecutive close below L, travel 3,662.40 - 3,658.00 = 4.40 >= 1.50.
    # The fixture lists CONFIRMED at 15:35; by the rule's own numbers it is already met here.
    assert L.step(Bar(3659.80, 3659.40, 3658.00, 3658.20), 2) == "CONFIRMED"
    assert L.state == ARMED and L.swept_count == 1
    assert tier("AsiaH") == "EXTERNAL" and judas("AsiaH", True, False)


def test_la_trade_framing():
    sl = 3664.10 + 0.40 + 0.20
    assert round(sl, 2) == 3664.70
    tp = 3648.60 + 0.20
    rr = (3659.95 - tp) / (sl - 3659.95)
    assert round(rr, 2) == 2.35
    assert tr.lots_for(1000, 0.5, round(sl - 3659.95, 2)) == 0.01


def test_la2_failed_sweep():
    L = asian_high()
    L.step(Bar(3660.90, 3664.10, 3660.50, 3661.20), 0)
    L.step(Bar(3661.2, 3661.8, 3660.6, 3661.00), 1)
    assert L.step(Bar(3661.0, 3664.9, 3660.9, 3664.60), 2) == "FAILED" and L.state == BROKEN


def test_lb_acceptance_at_pdh():
    L = Level("PDH", 1, 3680.00, 3.00)
    assert L.step(Bar(3679.5, 3682.40, 3679.2, 3681.10), 0) == "PENDING"
    assert L.step(Bar(3681.1, 3683.0, 3680.8, 3682.60), 1) == "BROKEN"
    assert L.step(Bar(3682.6, 3682.7, 3678.00, 3678.2), 2) is None          # not reclassified as a sweep
    L2 = Level("PDH", 1, 3680.00, 3.00)
    assert L2.step(Bar(3679.5, 3682.40, 3679.2, 3681.80), 0) == "BROKEN"


def test_lc_two_bar_reclaim():
    L = Level("EQH", 1, 3637.50, 7.00)
    assert L.step(Bar(3636.0, 3639.90, 3635.8, 3638.30), 0) == "PENDING"
    assert L.step(Bar(3638.3, 3638.6, 3635.5, 3635.90), 1) == "SWEPT"
    assert L.sweep_extreme == 3639.90 and not L.oversized
    L1 = Level("EQH", 1, 3637.50, 7.00, reclaim_bars=1)
    assert L1.step(Bar(3636.0, 3639.90, 3635.8, 3638.30), 0) == "BROKEN"


def test_dol_score_and_round_bonus():
    assert target_score(1, 1, False, 0) == 3
    assert target_score(2, 3, True, 4) == 2 + 2 + 1 - 1.0
    assert round_bonus(3640.15, 0.20) and not round_bonus(3643.0, 0.20)


def test_lq1_pocket_band():
    accept = 0.5 * 7.00
    band = pocket_band(accept, 7.00)
    assert band == 3.50
    assert round(3662.40 + band, 2) == 3665.90 and round(3648.60 - band, 2) == 3645.10


def test_lq6_display_merge():
    out = merge_display([{"side": 1, "price": 3680.00, "name": "PDH", "tier": 1},
                         {"side": 1, "price": 3680.15, "name": "Asia H", "tier": 2}], eq_tol(1.00))
    assert len(out) == 1 and out[0]["price"] == 3680.15 and out[0]["names"] == ["PDH", "Asia H"]
    assert out[0]["tier"] == 1


# ---------------- Rulebook 7 key levels ----------------
def test_kl1_kl2_kl3():
    assert kl_score(True, True, False, 4, 3.8, True, 8, 40) == 7 and kl_grade(7) == "Strong"
    assert kl_score(True, False, False, 0, 3.8, False, 0, 40) == 3          # KL2 before (illustrative parts)
    assert kl_score(True, False, True, 0, 3.8, False, 0, 40) == 5          # retest-rejection adds +2
    assert kl_score(True, True, False, 4, 3.8, True, 120, 40) == 6
    assert math.exp(-3) < 0.5


def test_kl_engine_role_reversal_after_break_and_retest():
    """Two daily pivot highs at ~3,705 form a zone; a close above, then a retest from above re-activates it."""
    rows = []
    path = [3660, 3670, 3680, 3695, 3704, 3690, 3680, 3670, 3665, 3672, 3685, 3696, 3706, 3694, 3684,
            3676, 3672, 3678, 3690, 3698, 3700, 3714, 3722, 3726, 3722, 3712, 3716, 3720, 3724]
    o = 3655.0
    for k, c in enumerate(path):
        rows.append(Bar(o, max(o, c) + 2, min(o, c) - 2, c, k, 10.0))
        o = c
    rows[25] = Bar(3722, 3723, 3708.0, 3716.0, 25, 10.0)                  # retest from above, rejection
    e = KeyLevelEngine(piv_len=2, lookback=250, tau=40)
    for b in rows:
        e.step(b)
    assert len(e.zones) == 1
    z = e.zones[0]
    assert z["crossed"] and z["retested"] and not z["broken"]
    assert e.score(z) >= 2


# ---------------- prompt 10.3: S/R merge, role, band ----------------
def test_sr1_band():
    top, bot = sr.display_band(3622.00, 3588.00, sr.SUPPORT, 100.0)
    assert (top, bot) == (3622.00, 3597.00)
    assert sr.display_band(3622.00, 3588.00, sr.SUPPORT, 100.0, ltf_chart=False) == (3622.00, 3588.00)


def test_sr4_merge():
    out = sr.merge([{"top": 3622.00, "bot": 3588.00, "tf": "D", "score": 7},
                    {"top": 3628.00, "bot": 3620.00, "tf": "4H", "score": 4}], 100.0, {"D": 100.0, "4H": 40.0, "W": 250.0})
    assert len(out) == 1
    z = out[0]
    assert (z["top"], z["bot"], z["score"]) == (3628.00, 3588.00, 8) and sr.tag(z, sr.SUPPORT) == "D+4H S 8/8"


def test_sr2_sr3_sr5_role_and_flip():
    z = sr.RoleState(3710.00, 3700.00)
    z.update(3690.0)
    assert z.role == sr.RESIST and not z.flipped
    z.update(3708.50)                                                     # SR3: close inside -> no flip
    assert z.role == sr.RESIST and z.inside
    z.update(3711.20)                                                     # SR2: 15m close above
    assert z.role == sr.SUPPORT and z.flipped and not z.retested
    z.update(3716.00, zone_high=3717.0, zone_low=3708.00)                 # rejection from the new side
    assert z.retested
    z5 = sr.RoleState(3622.00, 3588.00)
    z5.update(3654.0)
    z5.update(3600.0)                                                     # SR5: inside keeps its role
    assert z5.inside and z5.role == sr.SUPPORT


# ---------------- Rulebook 1 room filter ----------------
def test_b2_room():
    assert tr.room_ok(1, 3642.10, 4.90, [(3684.00, 3680.00)])             # 37.90 = 7.7R
    assert not tr.room_ok(1, 3642.10, 4.90, [(3652.00, 3648.00)])         # 5.90 = 1.2R
    assert not tr.room_ok(1, 3600.00, 4.90, [(3622.00, 3588.00)])         # entry inside a zone: veto


# ---------------- Rulebook 9 / 12: entries, sizing, lifecycle ----------------
def test_e1_numbers():
    sl = tr.stop_price(1, 3637.60)
    assert round(sl, 2) == 3637.20
    sl, stop = tr.apply_min_stop(1, 3642.10, sl)
    assert round(stop, 2) == 4.90
    n, rr, ok = tr.rr_gate(1, 3642.10, stop, [3668.40, 3700.00])
    assert n == 3668.40 and round(rr, 2) == 5.33 and ok
    assert tr.lots_for(1000, 0.5, stop) == 0.01
    assert tr.lots_for(1000, 0.5, 17.60) == 0.0                           # OB_DISTAL variant -> SKIP(SIZE)
    assert round(tr.fixed_tp(1, 3642.10, stop), 2) == 3651.90             # PB1 / V1-S2: FIXED_2R


def test_e2_and_e2cc():
    sl = tr.stop_price(-1, 3686.10)
    assert round(sl, 2) == 3686.70
    stop = round(sl - 3682.00, 2)
    n, rr, ok = tr.rr_gate(-1, 3682.00, stop, [3668.70])
    assert round(rr, 2) == 2.79 and ok and tr.lots_for(1000, 0.5, stop) == 0.01
    stop_cc = round(sl - 3680.90, 2)
    assert stop_cc == 5.80 and tr.lots_for(1000, 0.5, stop_cc) == 0.0     # E2-CC: SKIP(SIZE)
    assert round((3680.90 - 3668.90) / stop_cc, 2) == 2.07


def test_p5_p6_p8():
    n, rr, ok = tr.rr_gate(1, 3642.10, 4.90, [3650.14, 3655.00])
    assert round(rr, 1) == 1.6 and not ok                                 # nearest decides
    sl, stop = tr.apply_min_stop(1, 3642.10, 3641.00)
    assert stop == 1.50 and round(sl, 2) == 3640.60
    lots = tr.lots_for(5000, 0.5, 4.90)
    assert lots == 0.05
    tp1_lots = math.floor(lots * 0.5 / 0.01 + 1e-9) * 0.01
    assert round(tp1_lots, 2) == 0.02 and round(lots - tp1_lots, 2) == 0.03
    assert round(tr.max_affordable_stop(1000, 0.5), 2) == 5.00


def test_bt1_bt5_fills():
    b = lambda o, h, l, c: Bar(o, h, l, c)
    assert tr.long_limit_fill(3642.10, b(3645, 3646, 3641.95, 3644)) is None
    assert tr.long_limit_fill(3642.10, b(3645, 3646, 3641.90, 3644)) == 3642.10
    assert tr.long_limit_fill(3642.10, b(3640.00, 3643, 3639, 3642)) == 3640.00
    assert tr.short_limit_fill(3682.00, b(3680, 3682.00, 3679, 3681)) == 3682.00
    assert tr.stop_hit(-1, 3686.70, b(3684, 3686.50, 3683, 3685))


def test_bt6_expectancy():
    outcomes = [("filled", 2.0)] * 4 + [("filled", -1.0)] * 3 + [("missed", 0.0)] * 2 + [("skip", None)]
    per_setup, per_fill = tr.expectancy(outcomes)
    assert round(per_setup, 2) == 0.56 and round(per_fill, 2) == 0.71


def e1_order(max_pending=12):
    return tr.Order(1, 3642.10, 3637.20, 3651.90, is_limit=True, max_pending=max_pending)


def test_pb1_e1_fill_and_tp():
    o = e1_order()
    assert o.step(Bar(3646, 3647, 3644.00, 3645)) is None                 # 21:10: no fill
    assert o.step(Bar(3645, 3646, 3641.70, 3643.0)) == "FILLED"           # 21:15
    assert o.step(Bar(3643, 3652.0, 3642.5, 3651.5)) == tr.CLOSED_TP
    assert round(o.result_r, 2) == 2.0 and round(2.0 * 4.90, 2) == 9.80


def test_p7_fill_and_stop_same_bar():
    o = e1_order()
    assert o.step(Bar(3644, 3645, 3636.80, 3640)) == tr.CLOSED_SL and o.result_r == -1.0


def test_p2_close_below_stop_is_fill_then_stop():
    """A bar that closes below the stop must have traded through the buy limit above it, so the
    pessimistic rule records fill + stop (-1R); C2 can only cancel a long order that is not yet reachable."""
    o = e1_order()
    assert o.step(Bar(3640, 3641, 3636.9, 3637.00)) == tr.CLOSED_SL


def test_p4_max_bars():
    o = e1_order()
    res = [o.step(Bar(3650, 3650.5, 3645, 3649)) for _ in range(12)]
    assert res[-1] == "C5 MAX_BARS" and all(r is None for r in res[:-1])


def test_p1_target_first():
    o = tr.Order(-1, 3682.00, 3686.70, 3668.90, is_limit=True)
    assert o.step(Bar(3676, 3677, 3668.70, 3669.5)) == "C1 TARGET_FIRST" and o.missed_winner


def test_p3_p9_external_cancels():
    o = e1_order()
    assert o.step(Bar(3650, 3650.5, 3645, 3649), cancel="C4 KZ_END") == "C4 KZ_END"
    o = e1_order()
    assert o.step(Bar(3650, 3650.5, 3645, 3649), cancel="C6 NEWS") == "C6 NEWS"
