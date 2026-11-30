"""Course 2 fixtures T1-T5, LV1 (time), F1-F4 (FVG states), Z1-Z3 and I1-I5 (zones), E1/E2 order blocks."""
from reference import timeutil as tu
from reference.bars import Bar
from reference.fvg import FVG, detect, TAPPED, RESPECTED, CE_LOST, INVERTED, IFVG_RESPECTED, IFVG_FAILED
from reference.ob import find_ob, strength, is_major, stacked, idm_swept
from reference.tests.helpers import bar


# ---------------- Rulebook 11: time ----------------
def test_t1_london_start_winter():
    t = tu.ms(tu.ny(2026, 12, 8, 2, 0))
    assert tu.in_session(t, tu.KZ_LONDON)
    assert tu.fmt_ph(t, "%a %d %b %H:%M") == "Tue 08 Dec 15:00"


def test_t2_london_start_mismatch_week():
    t = tu.ms(tu.ny(2027, 3, 16, 2, 0))
    assert tu.fmt_ph(t) == "14:00"
    from datetime import datetime
    from zoneinfo import ZoneInfo
    lbma = datetime(2027, 3, 16, 10, 30, tzinfo=ZoneInfo("Europe/London"))
    assert tu.fmt_ph(tu.ms(lbma)) == "18:30"


def test_t3_t4_gold_day_end():
    e = tu.gold_day_end(tu.ms(tu.ny(2026, 12, 8, 9, 0)))
    assert tu.fmt_ph(e, "%a %d %b %H:%M") == "Wed 09 Dec 06:00"
    e = tu.gold_day_end(tu.ms(tu.ny(2027, 3, 16, 9, 0)))
    assert tu.fmt_ph(e, "%a %d %b %H:%M") == "Wed 17 Mar 05:00"
    # a bar opening at 17:00 NY belongs to the next gold day
    a = tu.gold_day_key(tu.ms(tu.ny(2026, 12, 8, 16, 59)))
    b = tu.gold_day_key(tu.ms(tu.ny(2026, 12, 8, 17, 0)))
    assert a != b


def test_t5_news_blackout():
    news = tu.parse_news("21:30")
    at = lambda h, m: tu.ms(tu.ny(2026, 12, 4, h, m))      # NY clock; PHT = NY + 13 h in winter
    assert tu.fmt_ph(at(8, 30)) == "21:30"
    assert tu.in_news_blackout(at(8, 0), news) and tu.in_news_blackout(at(9, 0), news)
    assert not tu.in_news_blackout(at(7, 59), news) and not tu.in_news_blackout(at(9, 1), news)
    assert tu.news_before(at(8, 0), news) and not tu.news_before(at(8, 31), news)
    assert tu.parse_news("21:30, 23:00; bad, 25:00") == [1290, 1380]


def test_lv1_asian_window():
    assert tu.in_session(tu.ms(tu.ny(2026, 12, 7, 20, 0)), tu.KZ_ASIA)
    assert tu.in_session(tu.ms(tu.ny(2026, 12, 7, 23, 59)), tu.KZ_ASIA)
    arm = tu.ms(tu.ny(2026, 12, 8, 0, 0))
    assert not tu.in_session(arm, tu.KZ_ASIA)
    assert tu.fmt_ph(arm) == "13:00"
    assert tu.fmt_ph(tu.gold_day_end(arm), "%a %H:%M") == "Wed 06:00"


# ---------------- Rulebook 10: FVG ----------------
def fvg():
    return FVG(1, 3654.00, 3652.00)


def test_f1_respect():
    f = fvg()
    assert f.update(Bar(3655, 3655.5, 3653.40, 3653.80)) == 0 and f.state == TAPPED
    assert f.update(Bar(3653.8, 3655.3, 3653.10, 3655.10)) == 1 and f.state == RESPECTED


def test_f2_disrespect_then_ifvg_respect():
    f = fvg()
    f.update(Bar(3654.5, 3654.6, 3652.40, 3652.60))
    assert f.state == CE_LOST
    f.update(Bar(3652.6, 3652.7, 3651.20, 3651.50))
    assert f.state == INVERTED
    f.update(Bar(3650.0, 3650.4, 3649.5, 3650.2))            # below the gap, no re-entry
    assert f.update(Bar(3650.2, 3652.80, 3650.1, 3652.30)) == 0
    assert f.update(Bar(3652.3, 3652.4, 3651.2, 3651.40)) == -1 and f.state == IFVG_RESPECTED


def test_f3_ifvg_fails():
    f = fvg()
    f.update(Bar(3654.5, 3654.6, 3652.40, 3652.60))
    f.update(Bar(3652.6, 3652.7, 3651.20, 3651.50))
    f.update(Bar(3651.5, 3654.6, 3651.4, 3654.40))
    assert f.state == IFVG_FAILED


def test_f4_too_small():
    assert detect(Bar(3650, 3652.00, 3649, 3651), Bar(3654, 3655, 3653.50, 3654.5), 7.0) is None
    assert detect(Bar(3650, 3652.00, 3649, 3651), Bar(3654, 3655, 3653.75, 3654.5), 7.0) is not None


# ---------------- Rulebook 8: order blocks ----------------
def z1_bars():
    b = [bar(k, 3650 + k, 3651 + k, 3649 + k, 3650.5 + k, atr=7.0) for k in range(8)]
    b.append(bar(8, 3645.0, 3646.5, 3644.5, 3646.0, atr=7.0))          # up-close (no merge)
    b.append(bar(9, 3646.0, 3646.2, 3642.0, 3643.5, atr=7.0))          # up? no: down-close but higher low
    b[9] = bar(9, 3643.0, 3645.0, 3641.5, 3644.6, atr=7.0)              # up-close
    b.append(bar(10, 3643.5, 3644.00, 3640.00, 3641.0, atr=7.0))       # OB: down-close
    b.append(bar(11, 3641.2, 3648.6, 3640.6, 3646.8, atr=7.0))         # displacement: body 5.60, range 8.00
    b.append(bar(12, 3646.8, 3650.0, 3646.50, 3649.5, atr=7.0))        # FVG 3,644.00 -> 3,646.50 = $2.50
    b.append(bar(13, 3649.5, 3655.0, 3649.0, 3654.5, atr=7.0))
    b.append(bar(14, 3654.5, 3660.0, 3654.0, 3659.5, atr=7.0))
    b.append(bar(15, 3659.5, 3663.0, 3659.0, 3662.5, atr=7.0))
    b.append(bar(16, 3662.5, 3666.00, 3662.0, 3665.5, atr=7.0))        # break bar, legExt 3,666.00
    return b


def test_z1_strength_8_major():
    bars = z1_bars()
    z = find_ob(bars, 16, 3, 1, 7.0)
    assert (z["top"], z["bot"], z["bcase"]) == (3644.00, 3640.00, False)
    s = strength(bars, z, 16, 1, 7.0, external=True, leg_ext=3666.00, legs=[14, 12, 16, 10, 20], idm_present=True)
    assert (s["ineff"], s["bos"], s["push"], s["push_rel"], s["liq"], s["total"]) == (2, 2, 2, 1, 1, 8)
    assert is_major(True, s["leg_size"], 7.0)


def test_z2_strength_5():
    z = {"top": 3644.0, "bot": 3640.0, "end_bi": 10}
    bars = z1_bars()
    bars[11] = bar(11, 3641.2, 3644.5, 3640.6, 3643.0, atr=7.0)        # no displacement
    bars[12] = bar(12, 3643.0, 3646.0, 3645.50, 3645.8, atr=7.0)       # FVG $1.50 < $1.75
    bars[13] = bar(13, 3645.8, 3647.0, 3645.2, 3646.8, atr=7.0)        # smooth rally: no other gap >= $1.75
    bars[14] = bar(14, 3646.8, 3648.5, 3646.5, 3648.0, atr=7.0)
    bars[15] = bar(15, 3648.0, 3650.0, 3647.5, 3649.5, atr=7.0)
    s = strength(bars, z, 16, 1, 7.0, external=False, leg_ext=3666.00, legs=[14] * 5, idm_present=True)
    assert (s["ineff"], s["bos"], s["push"], s["push_rel"], s["liq"], s["total"]) == (0, 1, 2, 1, 1, 5)
    assert is_major(False, s["leg_size"], 7.0)                          # leg $26 >= 2 x ATR $14


def test_z3_bcase_merge():
    bars = [bar(k, 3680 - k, 3681 - k, 3679 - k, 3680.5 - k, atr=7.0) for k in range(5)]
    bars.append(bar(5, 3672.5, 3673.00, 3669.80, 3670.2, atr=7.0))     # A: down-close
    bars.append(bar(6, 3670.4, 3674.20, 3670.30, 3673.9, atr=7.0))     # B: small up bar
    bars.append(bar(7, 3673.9, 3677.0, 3673.5, 3676.8, atr=7.0))       # C
    bars.append(bar(8, 3676.8, 3680.0, 3676.40, 3679.5, atr=7.0))      # D: low 3,676.40 - B high 3,674.20 = 2.20
    bars.append(bar(9, 3679.5, 3684.0, 3679.0, 3683.5, atr=7.0))
    z = find_ob(bars, 9, 1, 1, 7.0)
    assert z["bcase"] and (z["top"], z["bot"], z["mt"]) == (3674.20, 3669.80, 3672.00)


def test_e1_ob_from_sweep_bar():
    rows = [bar(0, 3650, 3657.60, 3649, 3652, atr=14.0)]                 # swing high 3,657.60
    rows += [bar(1, 3652, 3653, 3645, 3646, atr=14.0), bar(2, 3646, 3647, 3638, 3639, atr=14.0),
             bar(3, 3639, 3641.0, 3636.0, 3640.5, atr=14.0),             # 12:00 up-close
             bar(4, 3640.50, 3642.00, 3624.90, 3630.20, atr=14.0),      # 13:00 sweep bar, down-close
             bar(5, 3630.2, 3647.0, 3629.0, 3646.0, atr=14.0),
             bar(6, 3646.0, 3662.0, 3646.00, 3661.30, atr=14.0)]        # 15:00 break
    z = find_ob(rows, 6, 0, 1, 14.0)
    assert (z["top"], z["bot"]) == (3642.00, 3624.90)
    assert rows[6].l - rows[4].h == 4.00 and 4.00 / 14.0 >= 0.25


def test_e2_bearish_ob():
    rows = [bar(0, 3680, 3681, 3676.20, 3678, atr=7.0),                  # swing low 3,676.20
            bar(1, 3678, 3684, 3677.5, 3683.5, atr=7.0), bar(2, 3683.5, 3687.0, 3683.0, 3686.2, atr=7.0),
            bar(3, 3687.0, 3687.5, 3685.5, 3686.20, atr=7.0),            # 20:00 down-close
            bar(4, 3686.20, 3692.30, 3684.90, 3687.40, atr=7.0),        # 20:15 up-close sweep
            bar(5, 3687.4, 3687.6, 3677.0, 3678.0, atr=7.0),
            bar(6, 3678.0, 3681.00, 3672.5, 3673.60, atr=7.0)]          # 20:45 break
    z = find_ob(rows, 6, 0, -1, 7.0)
    assert (z["top"], z["bot"]) == (3692.30, 3684.90)
    assert round(rows[4].l - rows[6].h, 2) == 3.90


# ---------------- Rulebook 6: stacking and inducement ----------------
def test_i1_i5_stack():
    M = {"top": 3644.00, "bot": 3640.00, "major": True}
    m = {"top": 3648.50, "bot": 3646.50, "major": is_major(False, 9.0, 7.0)}
    assert not m["major"] and stacked(M, m, 1, 7.0)                    # gap $2.50 <= $10.50
    m5 = {"top": 3658.00, "bot": 3656.00, "major": False}
    assert not stacked(M, m5, 1, 7.0)                                   # gap $12.00 > $10.50


def test_i2_i3_i4_idm_swept():
    assert idm_swept(3646.50, 1, [3650.0, 3646.20, 3643.70])           # I2: through m's distal, then tap
    assert idm_swept(3646.50, 1, [3643.70])                             # I3: same bar counts
    assert idm_swept(3652.30, 1, [3655.0, 3651.90, 3643.50])            # I4: IDM pivot swept before the tap
    assert not idm_swept(3652.30, 1, [3655.0, 3653.0])
