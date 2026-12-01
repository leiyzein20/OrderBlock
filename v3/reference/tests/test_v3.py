"""Numeric acceptance tests of the v3 prompt (Section 17.4), run against the Python twin of the Pine rules."""
import pathlib
import re
from datetime import datetime

import pytest

from v3.reference import ladder as L
from v3.reference import news as N
from v3.reference import ntz as Z
from v3.reference import quality as Q
from v3.reference import timeutil as T
from v3.reference.trade import Pos

NY, PHT = T.NY, T.PHT
ROOT = pathlib.Path(__file__).resolve().parents[2]


def ny(*a):
    return datetime(*a, tzinfo=NY)


def ph(*a):
    return datetime(*a, tzinfo=PHT)


def default_news_text():
    src = (ROOT / "XAU_SMC_v3_Signals.pine").read_text()
    parts = re.findall(r'^const string N\d = "(.*)"$', src, re.M)
    return "".join(parts).encode().decode("unicode_escape").encode("latin-1").decode("utf-8")


# ── Sessions (S-) ─────────────────────────────────────────────────────────────────────────────────
@pytest.mark.parametrize("day,asia,lon,nyb", [
    (ph(2026, 12, 8, 12), ("08:00", "17:00"), ("16:00", "01:00"), ("21:00", "06:00")),   # S-1
    (ph(2027, 6, 15, 12), ("08:00", "17:00"), ("15:00", "00:00"), ("20:00", "05:00")),   # S-2
    (ph(2025, 12, 1, 12), ("08:00", "17:00"), ("16:00", "01:00"), ("21:00", "06:00")),   # S-10
])
def test_session_boxes(day, asia, lon, nyb):
    assert T.window_pht(day, "asiaSess") == asia
    assert T.window_pht(day, "lonSess") == lon
    assert T.window_pht(day, "nySess") == nyb


def test_s3_s4_mismatch_weeks():
    d = ph(2027, 3, 16, 12)
    assert T.window_pht(d, "lonSess") == ("16:00", "01:00")
    assert T.window_pht(d, "kzLondon") == ("14:00", "17:00")
    assert T.window_pht(d, "kzNYAM") == ("19:00", "22:00")
    assert T.window_pht(d, "nySess") == ("20:00", "05:00")
    d = ph(2027, 11, 2, 12)
    assert T.window_pht(d, "lonSess") == ("16:00", "01:00")
    assert T.window_pht(d, "nySess") == ("20:00", "05:00")
    assert T.window_pht(d, "kzLondon") == ("14:00", "17:00")


def test_s5_asian_range():
    assert T.window_pht(ny(2026, 12, 7, 21), "kzAsia") == ("09:00", "13:00")
    assert T.window_pht(ny(2027, 6, 14, 21), "kzAsia") == ("08:00", "12:00")


def test_s6_next_killzone_is_computed():
    assert T.next_start_pht(ph(2026, 12, 7, 13, 30), "kzLondon") == "15:00"
    assert T.next_start_pht(ph(2027, 3, 15, 13, 30), "kzLondon") == "14:00"


def test_killzone_ids():
    assert T.kz_id(ph(2026, 12, 8, 15, 15)) == 1     # Q-7 sweep candle, London KZ
    assert T.kz_id(ph(2026, 12, 8, 16, 50)) == 1     # Q-7 trigger
    assert T.kz_id(ph(2026, 12, 8, 21, 5)) == 2      # NY AM KZ
    assert T.kz_id(ph(2026, 12, 8, 13, 0)) == 0
    assert T.in_session(ny(2026, 12, 8, 16, 55), "rollBlock")
    assert not T.in_session(ny(2026, 12, 8, 18, 5), "rollBlock")


# ── Gold day (D-) ─────────────────────────────────────────────────────────────────────────────────
def test_d1_gold_day_roll():
    assert T.gold_day_dom(ny(2026, 12, 8, 16, 55)) == 8
    assert T.gold_day_dom(ny(2026, 12, 8, 17, 0)) == 9
    assert ny(2026, 12, 8, 17, 0).astimezone(PHT).strftime("%a %H:%M") == "Wed 06:00"


def test_d3_sunday_open_belongs_to_monday():
    assert T.gold_day(ny(2026, 12, 13, 18, 0)) == 20261214
    assert T.gold_day(ny(2026, 12, 11, 16, 55)) == 20261211


def test_d4_summer_roll():
    assert ny(2027, 6, 15, 17, 0).astimezone(PHT).strftime("%a %d %H:%M") == "Wed 16 05:00"
    assert T.gold_day_dom(ny(2027, 6, 15, 17, 0)) == 16


def test_d9_month_end():
    assert T.gold_day_dom(ny(2027, 4, 30, 16, 55)) == 30
    assert T.gold_day_dom(ny(2027, 5, 2, 18, 0)) == 3


# ── News (W-) ─────────────────────────────────────────────────────────────────────────────────────
def _one(line):
    ev, bad = N.parse(line)
    assert bad == 0 and len(ev) == 1
    e = ev[0]
    return e, e.t.astimezone(PHT), e.block_from.astimezone(PHT), e.block_to.astimezone(PHT)


def test_w1_nfp():
    e, t, a, b = _one("2026-12-04 08:30 NFP 1")
    assert (t.strftime("%a %d %H:%M"), a.strftime("%H:%M"), b.strftime("%H:%M")) == ("Fri 04 21:30", "21:00", "22:00")


def test_w2_fomc():
    e, t, a, b = _one("2026-12-09 14:00 FOMC F")
    assert e.tier == 3
    assert (a.strftime("%a %d %H:%M"), b.strftime("%H:%M")) == ("Thu 10 02:30", "04:00")


def test_w3_tier2():
    e, t, a, b = _one("2026-12-01 10:00 ISM+JOLTS 2")
    assert (a.strftime("%a %d %H:%M"), b.strftime("%H:%M")) == ("Tue 01 22:45", "23:15")


def test_w4_dst():
    _, t, a, b = _one("2027-03-12 08:30 PPI 2")
    assert (t.strftime("%H:%M"), a.strftime("%H:%M"), b.strftime("%H:%M")) == ("21:30", "21:15", "21:45")
    _, t, a, b = _one("2027-03-16 08:30 RETAIL 2")
    assert (t.strftime("%H:%M"), a.strftime("%H:%M"), b.strftime("%H:%M")) == ("20:30", "20:15", "20:45")


def test_w7_bad_lines():
    ev, bad = N.parse("2027-13-01 08:30 X 1\n2027-01-08 25:00 NFP 1\n2027-01-08 08:30 NFP\n2027-01-13 08:30 CPI 1")
    assert bad == 3 and len(ev) == 1


def test_w8_unconfirmed():
    e, *_ = _one("2027-01-04 10:00 ISM_MFG 2 ?")
    assert e.unconfirmed and (e.t - e.block_from).seconds == 15 * 60


def test_w11_adhoc_tier1_buffers():
    ev, _ = N.parse("", adhoc=[ph(2026, 12, 16, 21, 0)])
    e = ev[0]
    assert (e.block_from.astimezone(PHT).strftime("%H:%M"), e.block_to.astimezone(PHT).strftime("%H:%M")) == ("20:30", "21:30")


def test_default_list_and_w6_expiry():
    ev, bad = N.parse(default_news_text())
    assert bad == 0 and len(ev) == 60
    assert N.valid_through(ev) == "29 Jun 2027"
    assert not N.state_at(ev, ny(2027, 6, 23, 12))[2]
    assert N.state_at(ev, ny(2027, 6, 30, 12))[2]
    for e in ev:                                             # every default event is on a weekday
        assert e.t.weekday() < 5


def test_w5_warning_then_block():
    ev, _ = N.parse("2026-12-04 08:30 NFP 1")
    block, soon, _ = N.state_at(ev, ph(2026, 12, 4, 20, 30))
    assert block is None and soon is not None
    block, soon, _ = N.state_at(ev, ph(2026, 12, 4, 21, 0))
    assert block is not None


# ── No-trade zone (N-) ────────────────────────────────────────────────────────────────────────────
def test_n1_chop():
    assert round(Z.chop_from(70, 20, 14), 2) == 47.47
    assert round(Z.chop_from(56, 20, 14), 2) == 39.01
    assert round(Z.chop_from(120, 20, 14), 2) == 67.89


def test_n2_flat_window():
    assert Z.chop_from(5, 0, 14) == 100.0


def test_n3_hysteresis():
    assert Z.chop_hysteresis([60.0, 62.0, 60.0, 59.0, 58.5]) == [False, True, True, True, False]


def test_n4_n5_structural():
    assert Z.ntz(False, 3, 0) == (True, "whipsaw 3")
    assert Z.ntz(False, 2, 0) == (False, "")
    assert Z.ntz(False, 0, 4) == (True, "EQ crosses 4")


def test_n6_dead_volatility():
    r = 2.10 / 3.80
    assert round(r, 2) == 0.55
    assert Z.ntz(False, 0, 0, atr_ratio=r) == (True, "dead volatility 0.55")


def test_n8_er_flat():
    assert Z.er([5.0] * 12, 10) == 0.0
    assert Z.ntz(False, 0, 0, er_v=0.0, use_er=True) == (True, "ER low")


def test_n9_adx_optional():
    assert Z.ntz(False, 0, 0, adx=15, use_adx=False)[0] is False
    assert Z.ntz(False, 0, 0, adx=15, use_adx=True) == (True, "ADX<20")


def test_n11_priority():
    assert Z.ntz(True, 0, 0, atr_ratio=0.5)[1] == "chop"


# ── Ladder, sizing and trade management (TM) ──────────────────────────────────────────────────────
TM1_LEVELS = [(3661.80, "Asia H"), (3668.40, "PDH")]      # the M5 pivot 3,654.20 is T3 and never passed in


def test_tm1_ladder():
    r = L.ladder(1, 3652.00, 3647.70, TM1_LEVELS)
    assert r.code == L.OK
    assert round(r.nearR, 2) == 2.23 and r.nearName == "Asia H"
    assert (round(r.tp1, 2), round(r.tp2, 2), round(r.tp3, 2), r.tag) == (3656.30, 3660.60, 3668.20, "PDH")
    assert round((r.tp3 - 3652.00) / 4.30, 2) == 3.77


def test_tm2_size():
    s = L.size(4.30)
    assert round(s.riskPctMin, 2) == 2.89 and s.status == "AMBER"
    assert s.lots == 0.01 and s.plan == 2


def test_tm3_rr_display():
    r = L.ladder(1, 3652.00, 3647.70, TM1_LEVELS)
    assert round(r.rrNet, 2) == 1.80


def test_tm4_rr_skip_short():
    sl = 3665.80 + 0.40 + 0.30
    assert round(sl, 2) == 3666.50
    r = L.ladder(-1, 3662.50, sl, [(3657.10, "NY L")])
    assert r.code == L.RR and r.nearName == "NY L" and round(r.nearR, 2) == 1.30


def test_tm4b_rr_skip_still_has_levels():
    # r12: a setup blocked by the R:R gate keeps its ladder, so the panel can show entry / SL / TP / RR
    r = L.ladder(-1, 3662.50, 3666.50, [(3657.10, "NY L")])
    assert r.code == L.RR
    assert round(r.tp1, 2) == 3658.50 and round(r.tp2, 2) == 3654.50 and r.tp3 < r.tp2


def test_tm5_size_skip():
    s = L.size(8.00)
    assert round(s.riskPctMin, 2) == 5.21 and s.status == "SKIP"
    assert f"{s.maxStop:.2f}" == "4.48"


def test_tm6_min_stop():
    en, raw = 3652.00, 3651.20 - 0.40
    sl = en - 1.50 if en - raw < 1.50 else raw
    assert round(sl, 2) == 3650.50
    r = L.ladder(1, en, sl, [])
    assert (round(r.tp1, 2), round(r.tp2, 2)) == (3653.50, 3655.00)
    s = L.size(1.50)
    assert round(s.riskPctMin, 2) == 1.13 and s.status == "AMBER"


def _tm1_pos(**kw):
    return Pos(1, 3652.00, 3647.70, 3656.30, 3660.60, 3668.20, **kw)


def test_tm7_tp2_path():
    p = _tm1_pos()
    p.step(3656.50, 3653.10, 3655.0)
    assert p.st == 2
    p.step(3658.00, 3651.90, 3653.0)
    assert p.st == 2 and p.retest
    p.step(3660.70, 3657.80, 3660.0)
    assert p.st == 11 and round(p.grossR, 2) == 2.0 and round(p.resUSD, 2) == 8.30


def test_tm8_auto_breakeven():
    p = _tm1_pos(be_mode="AUTO_AT_TP1")
    p.step(3656.50, 3653.10, 3655.0)
    p.step(3658.00, 3651.90, 3653.0)
    assert p.st == 14 and round(p.grossR, 2) == 0.0 and round(p.resUSD, 2) == -0.30


def test_tm9_same_bar_pessimistic():
    p = _tm1_pos()
    p.step(3660.80, 3647.50, 3655.0)
    assert p.st == 13 and round(p.grossR, 2) == -1.0 and round(p.resUSD, 2) == -4.60 and p.same


def test_tm10_thirds():
    P = dict(L.P, equity=600.0)
    assert L.size(4.30, P).lots == 0.01 and L.size(4.30, P).plan == 2
    P = dict(L.P, equity=1300.0)
    s = L.size(4.30, P)
    assert round(s.lots, 2) == 0.03 and s.plan == 5 and round(s.q1, 2) == round(s.q2, 2) == round(s.q3, 2) == 0.01
    p = _tm1_pos(lots=0.03, plan=5, q1=s.q1, q2=s.q2, q3=s.q3, be_mode="AUTO_AT_TP1")
    p.step(3656.50, 3653.10, 3655.0)
    p.step(3654.00, 3651.90, 3652.5)
    assert p.st == 14 and round(p.grossR, 2) == 0.33 and round(p.resUSD, 2) == 3.40


def test_tm11_thirds_needs_three_lots():
    s = L.size(4.30, dict(L.P, equity=1000.0, exitPlan="THIRDS"))
    assert round(s.lots, 2) == 0.02 and s.plan == 2 and "0.03" in s.note
    assert L.size(4.30, dict(L.P, equity=1000.0)).plan == 4


def test_tm12_strict_vs_snap():
    lv = [(3658.80, "Asia H"), (3668.40, "PDH")]
    r = L.ladder(1, 3652.00, 3647.70, lv)
    assert r.code == L.RR and round(r.nearR, 2) == 1.53
    r = L.ladder(1, 3652.00, 3647.70, lv, dict(L.P, gateMode="TP1_SNAP", tpMode="LIQUIDITY"))
    assert r.code == L.OK
    assert (round(r.tp1, 2), round(r.tp2, 2), round(r.tp3, 2), r.tag) == (3658.60, 3668.20, 3672.50, "R-proj")


def test_pending_fill_rules():
    p = Pos(1, 3650.10, 3647.70, 3652.50, 3654.90, 3660.0, is_limit=True)
    p.step(3653.0, 3649.90, 3652.0)            # low 3649.90 > 3650.10 - 0.30: no fill
    assert p.st == 0
    p.step(3652.0, 3649.70, 3651.0)            # trades through by the spread: filled
    assert p.st == 1
    q = Pos(1, 3650.10, 3647.70, 3652.50, 3654.90, 3660.0, is_limit=True)
    q.step(3655.0, 3649.0, 3654.0)             # fill and TP2 on one bar: missed, flagged
    assert q.st == 17
    r = Pos(1, 3650.10, 3647.70, 3652.50, 3654.90, 3660.0, is_limit=True)
    r.step(3655.0, 3652.0, 3654.0)             # TP2 before any fill: C1
    assert r.st == 16 and r.why == "C1 TARGET_FIRST"


# ── Quality (Q-) ──────────────────────────────────────────────────────────────────────────────────
def test_q1_first_fail_order():
    bits, ff, i = Q.first_fail([False, True, False, True, True, True, True, True, True])
    assert ff == "BIAS" and bits == "010111111" and i == 0


def test_q7_grades():
    s, bits = Q.score(1, 1, "PDL", 1, 1, 3649.00, 3640.10, 3655.0, 36.0, 2.23)
    assert s == 5 and bits == "111110" and Q.grade(s, True) == "A"
    s, _ = Q.score(1, 1, "PDL", 1, 1, 3649.00, 3640.10, 3655.0, 45.0, 2.23)
    assert s == 4 and Q.grade(s, True) == "B"
    s, _ = Q.score(1, 1, "EQL", 1, 1, 3649.00, 3640.10, 3655.0, 45.0, 2.23)
    assert s == 3 and Q.grade(s, True) == "B"
    s, _ = Q.score(1, 1, "EQL", 0, 1, 3649.00, 3640.10, 3655.0, 45.0, 2.23)
    assert s == 2 and Q.grade(s, True) == "C"


def test_q9_shadow_stats():
    rows = [(True, 2), (True, 2), (True, -1), (True, -1), (False, 2), (False, -1), (False, -1), (False, -1), (False, -1), (False, 0)]
    st = Q.shadow_stats(rows)
    assert st["allowed_n"] == 4 and round(st["allowed_mean"], 2) == 0.50
    assert st["blocked_n"] == 6 and round(st["blocked_mean"], 2) == -0.33


def test_q10_equal_weights():
    base = dict(x15=0, d=1, sweep_type="EQL", sweep_kz=0, kz_now=1, ob_top=3660.0, ob_bot=3650.0, eq=3655.0, chop=50.0, near_r=2.0)
    assert Q.score(**base)[0] == 0
    for k, v in [("x15", 1), ("sweep_type", "PDL"), ("sweep_kz", 1), ("ob_top", 3655.0), ("chop", 38.2), ("near_r", 3.0)]:
        assert Q.score(**dict(base, **{k: v}))[0] == 1
