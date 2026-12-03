# Pre-registration — XAU/USD intraday families (frozen 2026-12-02, before any outcome statistic)

Data: Twelve Data XAU/USD 5-minute bars, 2023-12-12 → 2026-12-01 (210,223 bars), converted Sydney → UTC, closed
hours removed (`data/README.md`). Development = 2024-01-01 … 2025-12-31; holdout = 2026 (touched once, at the end).

Fills (unified v4 §11.1): long buys at ask = bid + spread, sells at bid; short the mirror. Spread $0.30 (net),
$0.00 (gross), $0.75 (2.5× stress). Stop and target touched in one 5-minute bar → stop (conservative). Gaps fill at
the open. Flat by 16:55 New York. One open trade per family.

Families (rules in `xauval/families.py` / `xauval/families2.py`; times New York):
* SWEEP — user's v3/v4 core, simplified (no order-block tap): in London 02:00–05:00 or NY 07:00–10:00, H4 and H1
  structure agree; an M5 candle sweeps the Asian low/high or previous-day low/high and closes back inside; within 12
  candles an M5 close beyond the latest M5 swing; stop beyond the extreme − $0.40 (min $1.50); 2R; 6 h max.
  SWEEP_NOSWEEP_B4 — the same without the sweep (ablation).
* C1 ASIA_BRK — Asian range 20:00–00:00; range width W within 0.5–2.0 × its 20-day median; OCO stops at H + s / L − s,
  live 03:00–06:00; stop = opposite side; target 1R (variant 2R); time exit 11:30. ASIA_FADE — break then an M5 close
  back inside → enter against at the next open; stop = extreme since 03:00 + s; target = range middle; exit 11:30.
* C2 STRADDLE — every M30 close 03:00–12:00: E = EMA5 of M30 ranges; OCO at close ± E valid one M30 bar; stop = other
  level (risk 2E); target 1R; exit 16:55; cost gate spread / 2E ≤ 3%.
* C3 VOLFADE (M5 variant) — X = HH(5) − LL(5) ≥ 1.25 × median(X, 480); limit at Bollinger(20, 2) band valid 3 bars;
  stop 1 × ATR14 (min 3 × spread); target 1R; 24-bar time stop.
* C5 FHLH — r1 = close 08:50 vs previous 16:55 close; at 13:00 enter in the sign of r1; exit 13:30 (variant 16:25 →
  16:55). No stop (time exit only; R measured against a 1.5 × ATR14 notional stop).
* C6 ASIA_LONG — long at the 18:05 open, exit 03:00; disaster stop 3 × ATR14(H1).
* C8 NY60_BRK — range 08:20–09:20; OCO at H + s / L − s live 09:20–11:30; stop = opposite side; 1R; exit 13:30;
  cost gate 3%.
* C4 (noise-area momentum) and C7 (post-news) are not run: C4 needs volume for VWAP (the feed has none) and C7 needs a
  verified 2024–2026 release calendar. Both stay untested.

Controls for every family: matched random entries (same clock minute on other gold days, same side, stop distance,
target and exit rule; 20 per trade); mirror (same entries, opposite side); gross / net / stress costs; per-year
split; volatility regime at entry (M5 ATR14 ÷ the median at the same New York hour over the previous 20 days:
FAST > 1.3, SLOW < 0.8).

Verdict rule (fixed now): a family is a **CANDIDATE** only if ALL hold: n ≥ 100 trades; mean net R > 0 in the
development period AND in the 2026 holdout; mean net R at 2.5× spread > 0; mean R beats its matched random entries
with Welch t ≥ 2.0; and the mirror is negative. Otherwise it stays **RESEARCH** ("no edge shown"). With 11 variants
tested, a t of 2.0 is a low bar (Harvey–Liu suggest ≥ 3); any pass is reported with that caveat.
Tradeability at $159.34: share of trades whose R (incl. spread) ≤ $4.78 (3% at 0.01 lot) — reported separately.

## Addendum A — volume-profile families (frozen 2026-12-03, before any outcome statistic)

Source: Course 3 (VP-A from the "BEST Volume Profile Trading Guide" video, which a secondary write-up attributes to
the YouTube channel Data Trader; its strategies 2–3 were cut off in the transcript, so VP_REV and VP_BRK use the
standard textbook forms, not the video's exact words) and the standard 80% rule (VP-C). Same data, fills, costs,
controls and verdict rule as above. **Profile = time at price** (each M5 candle weighs 1, spread evenly over its
range): the Twelve Data feed has no volume. 60 rows over the prior gold day (18:00–16:55 New York), 70% value area
grown from the POC by the heavier neighbouring row (Pine f_build). "Closed outside" = the day's last close above VAH
(+1) or below VAL (−1). Killzones = London 02:00–05:00 and New York 07:00–10:00. One trade per family per day.

* VP_POC — prior day closed outside value. First M5 candle of the day whose range includes the prior POC = the touch;
  coming from above → long, from below → short. Within 6 candles: a wick through the POC that closes back on the
  approach side followed by 2 candles closing in the trade direction (entry at the 2nd close), or an engulfing candle
  in the trade direction (entry at its close), whichever completes first. Entry must be in a killzone and H4/H1 bias
  must agree. Stop = extreme since the touch ∓ $0.40 (min $1.50); target 2R; flat 16:55.
  VP_POC_NOFILTER — the same without the killzone and bias filters (ablation).
* VP_REV (value-area rejection) — in a killzone, the first M5 candle of the day whose high is above the prior VAH and
  that closes back below it → short; mirror at VAL → long. Stop = that candle's extreme ± $0.40 (min $1.50); 2R.
* VP_BRK (value-area breakout) — in a killzone, the first M5 close above VAH whose previous close was at or below it →
  long (mirror below VAL); H4/H1 bias must agree. Stop = the breakout candle's low − $0.40 (min $1.50); 2R.
* VP_80 (80% rule) — the 02:00 New York open is above VAH (or below VAL); the first M15 close back inside value starts
  the count; 4 consecutive M15 closes inside (60 min) → entry at the 4th close toward the far edge (open above → short,
  target VAL). Cancelled by an M15 close back outside on the original side; must complete by 12:00 New York.
  Stop = re-entry edge ± $0.40; target = the far value-area edge (any R:R; the share with R:R ≥ 2 is reported).

## Addendum B — scalping families (frozen 2026-12-03, before any outcome statistic)

Asked for by the user ("scalpers trade rallies, pullbacks …"). Three textbook M5 scalps, written once here and not
tuned afterwards. Same data, fills, costs, controls and verdict rule as above. Window: entry candle opening 02:00–
11:59 New York (London + New York). Trend = M5 EMA20 above EMA50 and the H1 structure trend up (long), mirror for
short. Market entry at the signal candle's close. Stop = the reference extreme ∓ $0.40, at least $1.50 from the
entry. Target 1.5R. Time exit 60 minutes after entry (and 16:55). One open trade per family at a time; a new signal
is taken only after the previous trade has closed. The FAST / NORMAL / SLOW split (regime > 1.3 / < 0.8) is reported
as a secondary result, because the user scalps when the market is fast.

* SC_PULL (trend pullback) — in trend, a candle whose low touches or crosses EMA20 (high for shorts), that closes back
  above EMA20 and closes up (open < close). Stop reference = the lowest low of that candle and the 2 before it.
* SC_RALLY (momentum break) — in trend, the first close above the latest confirmed M5 swing high (2 candles each side)
  whose previous close was at or below it, with a body at least half the candle's range. Each swing is used once.
  Stop reference = the breakout candle's low.
* SC_RETEST (break and retest) — after a SC_RALLY-type break of level L (trend true at the break), within the next 12
  candles the first candle whose low reaches L and that closes back above L and up. Cancelled if a candle closes below
  L first. Stop reference = the retest candle's low.
