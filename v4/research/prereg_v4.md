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
