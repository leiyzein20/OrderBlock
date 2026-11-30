"""Course 2 fixtures S1-S9, S1-alt, R1-R4 (Rulebooks 2 and 3).
15m, ATR(14) = $6.00 -> penMin = max(0.30, 0.20) = $0.30.
"""
import pytest

from reference.structure import (StructureEngine, is_pivot_high, X_BOS, X_CHOCH, IBOS, ICHOCH, MSS,
                                 RANGE_LOCKED, SWEEP_STRUCT, F_MSS, F_VALIDA, F_VIAWICK, F_GAPBREAK,
                                 F_AGAINSTX, location_tags)
from reference.bars import Bar
from reference.tests.helpers import path, bar, seed, piv, node


def common_history():
    """Bars 0..20: PL 3,650.00 at bar 10, internal low 3,671.00 at bar 17, cand 3,680.00 at bar 20."""
    h = path(0, [3656, 3655, 3654.5, 3654, 3653.5, 3653, 3652.5, 3652.2, 3652, 3652.4], 3656.5)
    h.append(bar(10, 3652.4, 3653.0, 3650.00, 3651.5))
    h += path(11, [3655, 3659, 3663, 3667, 3670, 3674], 3651.5)
    h.append(bar(17, 3674, 3674.5, 3671.00, 3672.5))
    h += path(18, [3675, 3677], 3672.5)
    h.append(bar(20, 3677, 3680.00, 3676.5, 3679))
    return h


def engine_common(**kw):
    e = StructureEngine(**kw)
    h = common_history()
    seed(e, h)
    e.x = 1
    e.i_trend = 1
    e.prot = node(h, 10, "lo")
    e.cand = node(h, 20, "hi")
    e.lo = [piv(h, 17, "lo")]
    e.last_x_bi = 5
    return e


def feed(e, bars):
    out = []
    for b in bars:
        out += [(b.t // 900_000, ev) for ev in e.step(b)]
    return out


def kinds(events, bi=None):
    return [(ev.kind, ev.dir) for b, ev in events if bi is None or b == bi]


def pullback_s1():
    """Bars 21..34: bar 24 low 3,670.40 takes the IDM; pullback bottoms 3,662.00 at bar 28."""
    rows = [bar(21, 3679, 3679.5, 3676, 3677), bar(22, 3677, 3677.4, 3674, 3675),
            bar(23, 3675, 3675.3, 3672.5, 3673), bar(24, 3673, 3673.5, 3670.40, 3671),
            bar(25, 3671, 3671.3, 3667, 3668), bar(26, 3668, 3668.3, 3664.5, 3665),
            bar(27, 3665, 3665.4, 3663, 3664), bar(28, 3664, 3664.8, 3662.00, 3663.5)]
    rows += path(29, [3666, 3669, 3672, 3675, 3677, 3679], 3663.5, wick=0.3)
    return rows


def test_s7_tie_rule():
    highs = [3660.00, 3662.00, 3664.00, 3664.00, 3661.00, 3660.50]
    bars = [Bar(h - 1, h, h - 2, h - 0.5, k) for k, h in enumerate(highs)]
    assert is_pivot_high(bars, 4, 2)        # candidate bar 2 (first 3,664.00) confirmed 2 bars later
    assert not is_pivot_high(bars, 5, 2)    # the second 3,664.00 bar is not a pivot


def test_s1_r1_range_lock():
    e = engine_common()
    ev = feed(e, pullback_s1()[:3])
    lo, hi, locked, _, _ = e.range()
    assert (lo, hi, locked) == (3650.00, 3680.00, False)          # R1: PROVISIONAL before bar 24
    ev = feed(e, pullback_s1()[3:8])
    assert (RANGE_LOCKED, 1) in kinds(ev, 24)
    lo, hi, locked, _, _ = e.range()
    assert (lo, hi, locked) == (3650.00, 3680.00, True)
    assert (lo + hi) / 2 == 3665.00


def test_s2_valid_bos():
    e = engine_common()
    feed(e, pullback_s1())
    ev = feed(e, [bar(35, 3679, 3683.10, 3678.5, 3681.80)])
    bos = [x for b, x in ev if x.kind == X_BOS]
    assert len(bos) == 1 and bos[0].dir == 1 and bos[0].level == 3680.00
    assert bos[0].flags & F_VALIDA
    assert e.prot["lvl"] == 3662.00 and e.prot["bi"] == 28


@pytest.mark.parametrize("mode", ["Close", "WICK"])
def test_s3_wick_no_exceed(mode):
    e = engine_common(bos_mode=mode)
    feed(e, pullback_s1())
    ev35 = feed(e, [bar(35, 3679, 3683.50, 3678.5, 3677.90)])
    ev36 = feed(e, [bar(36, 3677.9, 3682.10, 3675.5, 3676.00)])
    assert X_BOS not in [k for k, _ in kinds(ev35 + ev36)]
    if mode == "Close":
        assert (SWEEP_STRUCT, 1) in kinds(ev35)
    else:
        assert (SWEEP_STRUCT, 1) not in kinds(ev35) and e.pend is None
        assert (SWEEP_STRUCT, 1) in kinds(ev36)
    assert e.prot["lvl"] == 3650.00                              # PL unchanged; 3,662 is internal


@pytest.mark.parametrize("mode", ["Close", "WICK"])
def test_s4_wick_then_exceed(mode):
    e = engine_common(bos_mode=mode)
    feed(e, pullback_s1())
    feed(e, [bar(35, 3679, 3683.50, 3678.5, 3677.90)])
    ev36 = feed(e, [bar(36, 3677.9, 3685.20, 3676.5, 3679.00)])
    bos = [x for b, x in ev36 if x.kind == X_BOS]
    if mode == "WICK":
        assert len(bos) == 1 and bos[0].flags & F_VIAWICK
        assert e.prot["lvl"] == 3662.00
    else:
        assert not bos and (SWEEP_STRUCT, 1) in kinds(ev36)


def s1alt_bars():
    rows = [bar(21, 3679, 3679.4, 3677, 3677.5), bar(22, 3677.5, 3677.8, 3676.2, 3676.5),
            bar(23, 3676.5, 3676.8, 3675.6, 3676), bar(24, 3676, 3676.3, 3674.50, 3675.2),
            bar(25, 3675.2, 3676.5, 3675.0, 3676.2), bar(26, 3676.2, 3677.5, 3675.8, 3677.2),
            bar(27, 3677.2, 3678.3, 3676.9, 3678), bar(28, 3678, 3678.9, 3677.5, 3678.6),
            bar(29, 3678.6, 3679.5, 3678.2, 3679.2), bar(30, 3679.2, 3682.00, 3679.0, 3681.20)]
    return rows


def test_s1_alt_idm_recent_no_bos():
    e = engine_common()
    ev = feed(e, s1alt_bars())
    assert X_BOS not in [k for k, _ in kinds(ev)]
    assert not e.locked and e.cand["lvl"] == 3682.00 and e.cand["bi"] == 30


def test_s1_alt_pullback_mode_bos_not_validA():
    e = engine_common(lock_rule="PULLBACK")
    ev = feed(e, s1alt_bars())
    bos = [x for b, x in ev if x.kind == X_BOS]
    assert len(bos) == 1 and b_of(ev, bos[0]) == 30
    assert not (bos[0].flags & F_VALIDA)                         # 3,674.50 > EQ 3,665.00
    assert e.prot["lvl"] == 3674.50


def b_of(ev, target):
    return next(b for b, x in ev if x is target)


def test_s8_outside_bar():
    e = engine_common()
    feed(e, pullback_s1()[:4])                                    # locked at bar 24
    ev = feed(e, [bar(25, 3671, 3681.00, 3649.50, 3666.00)])
    ks = kinds(ev)
    assert (SWEEP_STRUCT, -1) in ks and (SWEEP_STRUCT, 1) in ks
    assert X_BOS not in [k for k, _ in ks] and X_CHOCH not in [k for k, _ in ks]
    assert e.x == 1


@pytest.mark.parametrize("close,expect_bos", [(3682.50, True), (3678.00, False)])
def test_s9_gap_open(close, expect_bos):
    e = engine_common()
    feed(e, pullback_s1()[:4])
    ev = feed(e, [bar(25, 3684.00, 3684.6, min(3678.0, close) - 0.2, close)])
    bos = [x for b, x in ev if x.kind == X_BOS]
    if expect_bos:
        assert len(bos) == 1 and bos[0].flags & F_GAPBREAK
    else:
        assert not bos and (SWEEP_STRUCT, 1) in kinds(ev)


def s5_engine():
    e = StructureEngine()
    h = common_history() + pullback_s1() + [bar(35, 3679, 3683.10, 3678.5, 3681.80)]
    h += path(36, [3682.5, 3683, 3684, 3685, 3687], 3681.8, wick=0.3)
    h.append(bar(41, 3687, 3687.5, 3686.00, 3687.2))
    h += path(42, [3689, 3692, 3695], 3687.2, wick=0.3)
    h.append(bar(45, 3695, 3698.00, 3694.6, 3696))
    h += [bar(46, 3696, 3696.3, 3692, 3692.5), bar(47, 3692.5, 3692.8, 3689, 3690),
          bar(48, 3690, 3692.6, 3689.8, 3692.4), bar(49, 3692.4, 3694.00, 3692.0, 3693.0)]
    seed(e, h)
    e.x = 1
    e.i_trend = 1
    e.prot = node(h, 28, "lo")
    e.cand = node(h, 45, "hi")
    e.lo = [piv(h, 41, "lo")]
    e.last_x_bi = 35
    return e


def s5_bars():
    rows = [bar(50, 3693, 3693.5, 3690, 3690.5), bar(51, 3690.5, 3691, 3687, 3687.5),
            bar(52, 3687.5, 3688, 3684, 3684.50), bar(53, 3684.5, 3684.8, 3680, 3681),
            bar(54, 3681, 3681.3, 3677, 3678), bar(55, 3678, 3678.5, 3676.00, 3677)]
    rows += path(56, [3680, 3684, 3688, 3691], 3677, wick=0.3)
    rows.append(bar(60, 3691, 3695.5, 3690.5, 3695.0))
    rows += path(61, [3695.5, 3696, 3696.5, 3696, 3696.8, 3697, 3696.6, 3697.1, 3697.2], 3695.0, wick=0.3)
    rows.append(bar(70, 3697.2, 3700.0, 3696.5, 3699.30))
    return rows


def test_s5_r4_failed_minor_choch():
    e = s5_engine()
    ev = feed(e, s5_bars())
    ks52 = [(x.kind, x.dir) for b, x in ev if b == 52]
    assert (ICHOCH, -1) in ks52 and (RANGE_LOCKED, 1) in ks52
    ich = next(x for b, x in ev if b == 52 and x.kind == ICHOCH)
    assert ich.flags & F_AGAINSTX                                # minor CHoCH: xTrend stays +1
    rl = next(x for b, x in ev if b == 52 and x.kind == RANGE_LOCKED)
    assert (rl.level, rl.b) == (3662.00, 3698.00)               # R4: EQ 3,680.00
    assert (ICHOCH, 1) in kinds(ev, 60)                          # rally through 3,694.00
    bos = [x for b, x in ev if x.kind == X_BOS]
    assert len(bos) == 1 and b_of(ev, bos[0]) == 70 and bos[0].level == 3698.00
    assert e.prot["lvl"] == 3676.00 and bos[0].flags & F_VALIDA
    assert e.x == 1


def s6_engine():
    e = StructureEngine()
    h = s5_engine().bars + s5_bars()
    h += path(71, [3701, 3703, 3705, 3707, 3708, 3709, 3710, 3710.5], 3699.3, wick=0.3)
    h.append(bar(79, 3710.5, 3711.0, 3709.8, 3710.6))
    h.append(bar(80, 3710.6, 3712.00, 3709.5, 3710))
    h += path(81, [3706, 3702, 3698, 3695, 3694], 3710, wick=0.3)
    seed(e, h)
    e.x = 1
    e.prot = node(h, 55, "lo")
    e.cand = node(h, 80, "hi")
    e.maj = node(h, 80, "hi")
    e.locked = True
    e.last_x_bi = 70
    return e


def test_s6_major_choch_with_mss():
    e = s6_engine()
    rows = [bar(86, 3694, 3694.0, 3691.50, 3692), bar(87, 3692, 3692.2, 3686.5, 3687),
            bar(88, 3687, 3687.90, 3684, 3685), bar(89, 3685, 3685.3, 3679.5, 3680),
            bar(90, 3680, 3681.0, 3674.80, 3677.10)]
    rows += [bar(91, 3677.1, 3678.4, 3676.0, 3678), bar(92, 3678, 3678.3, 3676.4, 3677),
             bar(93, 3677, 3677.3, 3676.1, 3676.5), bar(94, 3676.5, 3676.9, 3676.0, 3676.2),
             bar(95, 3676.2, 3676.5, 3672.8, 3673.40)]
    ev = feed(e, rows)
    assert (SWEEP_STRUCT, -1) in kinds(ev, 90)
    assert X_CHOCH not in [k for k, _ in kinds(ev, 90)]
    ch = [x for b, x in ev if x.kind == X_CHOCH]
    assert len(ch) == 1 and b_of(ev, ch[0]) == 95 and ch[0].dir == -1 and ch[0].level == 3676.00
    assert ch[0].flags & F_MSS                                   # FVG $3.60 >= 0.25 x 6 = $1.50
    assert e.x == -1 and e.prot["lvl"] == 3712.00


def test_r2_r3_location_tags():
    t = location_tags(3657.50, 3650.0, 3680.0)
    assert t["discount"] and t["ote_long"]
    assert round(3680.0 - 0.705 * 30, 2) == 3658.85
    t = location_tags(3669.50, 3650.0, 3680.0)
    assert t["premium"] and t["ote_short"]
