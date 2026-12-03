# Backtest corrections (r3, 3 Dec 2026)

Three bugs in the backtest's clock were found while building r3. All three are fixed, each has a regression test in
`tests/test_sim.py`, and every table in `backtest_results.md` and `backtest_vp.md` was re-run after the last fix.
**The r2 claim that NY60 passed was produced by bug 2 and is withdrawn.**

| # | Bug | Effect | Fix |
|---|---|---|---|
| 1 | The minute clock (`tmin`) assumed the price index was in nanoseconds; the CSV loader stores microseconds. | Every timed exit was computed at the wrong time, including SWEEP's maximum holding time and FHLH's 30-minute exit. | Minutes now come from a time difference, whatever the unit (`test_tmin_is_minutes`). |
| 2 | `_exit_time` compared raw clock minutes, but the gold day starts at 18:00 New York. An exit time before 18:00 (e.g. 13:30) matched the day's FIRST candle (18:00). | Every trade with a clock-time exit (NY60, ASIA_BRK, ASIA_FADE, ASIA_LONG) closed one candle after entry. NY60's "+0.01R, CANDIDATE" in r2 came from this. | Minutes are compared as minutes since 18:00 (`test_exit_time_uses_gold_day_order`). |
| 3 | `day_end` (16:55 New York, the forced exit) was `minute ≥ 16:55`, which is also true for every candle from 18:00 to 23:59 — the first hours of the gold day. | Trades entered in the evening (ASIA_LONG at 18:05, VOLFADE, the unfiltered video POC rule) closed one candle after entry or were skipped. | `16:55 ≤ minute < 18:00` (`test_day_end_only_at_1655_not_in_the_evening`). |

Not affected: VP_BRK, VP_80 and VP_REV (no clock-time exit, entries in the killzones or 02:00–12:00, so the 16:55
exit was already right for them).

## What changed in the verdicts

| Family | r2 (buggy) | r3 (fixed) |
|---|---|---|
| NY60_BRK | +0.01R, t 2.0, CANDIDATE (weak) | +0.03R, t 1.08 vs random, **RESEARCH** — removed from Signals |
| ASIA_BRK (Asian range breakout, 1R) | no edge | +0.10R, t 2.80, passes every check — **but the median stop is $29.78**: 19% of $159 per trade at 0.01 lot; 0% of trades fit a 3% risk |
| ASIA_BRK_2R | no edge | +0.10R, t 2.34, passes — same $30 stop problem |
| ASIA_LONG | −0.01R | +0.05R, but random entries at the same times +0.04R (t 0.31): gold's overnight drift, not a setup |
| VP_POC_NOFILTER (Data Trader video rule 1) | 46 trades, −0.22R | 78 trades, 24% won, −0.29R: fails |
| SWEEP | 84 trades, 33% won, −0.12R | 84 trades, 32% won, −0.13R (bug 1: its holding-time limit) |
| SWEEP without the sweep | 916 trades, −0.02R | 954 trades, +0.005R, t 0.98 vs random: no edge |

ASIA_BRK is not added to the charts: it passed only on a rule a $159 account cannot hold (a 3% risk would need an
account of about $1,000 at 0.01 lot), and one pass among 16 families tried is what chance alone would sometimes give.
It stays in the research list for a bigger account or a cent account and for a demo forward test.
