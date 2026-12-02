import numpy as np

from v4.research.xauval.sim import simulate
from v4.research.xauval.stats import summary

S = 0.30


def bars(rows):
    a = np.array(rows, float)
    return a[:, 0], a[:, 1], a[:, 2], a[:, 3]


def test_long_target_spread_counted_once():
    # entry at the ask 100.30, stop 98.00 (bid) -> R = 2.30; TP 2R = 104.90 (bid)
    o, h, l, c = bars([[100, 100, 100, 100], [100, 105, 99.5, 104], [104, 106, 103, 105]])
    t = simulate(o, h, l, c, 0, 1, 2.0, 2.0, 10, S)
    assert round(t.risk, 2) == 2.30 and round(t.tp, 2) == 104.90
    assert t.reason == "TP" and round(t.r, 6) == 2.0 and round(t.usd, 2) == 4.60


def test_short_stop_on_ask_and_same_bar_tie_is_a_loss():
    # short at the bid 100.00; stop 101.50 + 0.30 = 101.80 (ask); a bar that touches both stop and target -> stop first
    o, h, l, c = bars([[100, 100, 100, 100], [100, 101.6, 95, 96]])
    t = simulate(o, h, l, c, 0, -1, 1.5, 2.0, 10, S)
    assert round(t.sl, 2) == 101.80 and round(t.risk, 2) == 1.80
    assert t.reason == "SL" and round(t.r, 6) == -1.0


def test_gap_through_stop_fills_at_open():
    o, h, l, c = bars([[100, 100, 100, 100], [97, 97.5, 96.5, 97]])
    t = simulate(o, h, l, c, 0, 1, 2.0, 2.0, 10, S)
    assert t.reason == "SL" and t.exit_px == 97 and t.r < -1.0


def test_time_stop_short_exits_at_ask():
    o, h, l, c = bars([[100, 100, 100, 100], [100, 100.5, 99.5, 99.0], [99, 99.5, 98.8, 99.2]])
    t = simulate(o, h, l, c, 0, -1, 2.0, 3.0, 2, S)
    assert t.reason == "TIME" and round(t.exit_px, 2) == 99.50 and round(t.usd, 2) == 0.50


def test_summary():
    s = summary(np.array([2.0, -1.0, -1.0, 2.0]))
    assert s["n"] == 4 and s["win"] == 0.5 and s["meanR"] == 0.5 and s["pf"] == 2.0
