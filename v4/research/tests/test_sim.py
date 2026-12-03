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


def test_tmin_is_minutes():
    """Regression: the minute clock must advance 5 per M5 candle whatever the index unit (us or ns)."""
    import numpy as np
    import pandas as pd
    from v4.research.xauval.families2 import prep
    for unit in ("us", "ns"):
        idx = pd.date_range("2025-01-06 00:00", periods=4, freq="5min", tz="UTC").as_unit(unit)
        df = pd.DataFrame({"gday": [1, 1, 1, 1], "open": 1.0, "high": 1.0, "low": 1.0, "close": 1.0}, index=idx)
        f = {}
        try:
            prep(df, f)
        except Exception:
            pass
        assert list(np.diff(f["tmin"])) == [5, 5, 5]


def test_exit_time_uses_gold_day_order():
    """Regression: 13:30 New York must be found after the morning candles, not at the 18:00 start of the gold day."""
    import numpy as np
    from v4.research.xauval.families2 import _exit_time
    nym = np.array([18 * 60, 23 * 60, 2 * 60, 9 * 60 + 20, 13 * 60 + 30, 16 * 60 + 55])
    f = {"nym": nym, "tmin": np.arange(len(nym)) * 100}
    assert _exit_time(f, np.arange(len(nym)), 13 * 60 + 30) == 400
    assert _exit_time(f, np.arange(len(nym)), 3 * 60) == 300


def test_day_end_only_at_1655_not_in_the_evening():
    """Regression: 18:00-23:59 New York starts the gold day; only 16:55-17:00 is its end."""
    import numpy as np
    import pandas as pd
    from v4.research.xauval.features import build
    idx = pd.date_range("2025-01-06 22:00", periods=6, freq="5min", tz="UTC")
    nym = np.array([16 * 60 + 50, 16 * 60 + 55, 18 * 60, 18 * 60 + 5, 23 * 60, 2 * 60])
    df = pd.DataFrame({"open": 1.0, "high": 1.1, "low": 0.9, "close": 1.0, "ny_min": nym, "gday": [1, 1, 2, 2, 2, 2],
                       "year": 2025}, index=idx)
    assert list(build(df)["day_end"]) == [False, True, False, False, False, False]


def test_scalp_break_uses_each_swing_once_and_needs_trend():
    """SC_RALLY / SC_RETEST: a swing high is broken once; later closes above it are not new breaks."""
    import numpy as np
    from v4.research.xauval.families_scalp import _breaks
    n = 8
    c = np.array([10, 11, 12, 11, 10, 13, 14, 15], float)
    f = {"o": c - 0.5, "h": c + 0.1, "l": c - 0.6, "c": c, "sh5": np.full(n, np.nan), "sl5": np.full(n, np.nan),
         "tr_h1": np.ones(n), "e20": np.full(n, 2.0), "e50": np.ones(n)}
    f["sh5"][4] = 12.1                       # swing high confirmed on candle 4
    out = list(_breaks(f))
    assert [(j, d, lvl) for j, d, lvl, ok in out] == [(5, 1, 12.1)]
    assert out[0][3]                         # body 0.5 of range 0.7 and trend up
    f["tr_h1"][:] = -1
    assert not list(_breaks(f))[0][3]        # same break against the H1 trend: not tradeable
