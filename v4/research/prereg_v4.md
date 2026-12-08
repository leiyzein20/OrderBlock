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

## Addendum C — all-session scalps, no higher-timeframe gate (frozen 2026-12-03, before any outcome statistic)

Asked for by the user, who trades a real account during the Philippine day (the Asian session) and wants entry
signals without the H4/H1 agreement. Rules written once here from the common YouTube / TradingView scalping patterns
(liquidity sweep + market-structure shift as taught by Smart Risk / ICT-style channels; EMA pullback, momentum break
and break-and-retest; displacement fair-value-gap retrace; Bollinger + RSI fade for ranging hours). Same data, fills,
costs, controls and verdict rule as above.

Common rules: every hour of the gold day (entry candle 18:00–16:29 New York); market entry at the signal candle's close
unless stated; stop at least $1.50 from the entry; target 1.5R unless stated; time exit 60 minutes after entry (and
16:55); one open trade per family; a new signal only after the previous trade closed. Trend (where used) = M5 EMA20
vs EMA50 only — no H1 / H4 condition. Reported by session (New York clock): ASIA 19:00–02:00 (08:00–15:00 Philippine
time), LONDON 02:00–07:00 (15:00–20:00 PHT), NEW YORK 07:00–12:00 (20:00–01:00 PHT), LATE 12:00–19:00. The "with
trend" rows of C1 and C6 are secondary.

* C1 SWEEP_MSS (the user's own trade on 3 Dec) — liquidity = the latest confirmed M15 swing high (2 M15 candles each
  side, visible only after confirmation), each used once. Sweep = an M5 high above it. MSS level = the latest
  confirmed M5 swing low (2 each side) at the sweep candle, which must be below the swept level. Within the next 12
  M5 candles, the first close below the MSS level → short at that close. Stop = the highest high since the sweep
  + $0.40. Mirror for longs (swing low swept, close above the latest M5 swing high). A newer sweep replaces a pending one.
* C2 PULL_ALL — Addendum B SC_PULL with the EMA-only trend, every hour.
* C3 RALLY_ALL — Addendum B SC_RALLY with the EMA-only trend, every hour.
* C4 RETEST_ALL — Addendum B SC_RETEST with the EMA-only trend, every hour.
* C5 FVG_DISP — candle j−1 is a displacement candle (body ≥ ATR14 at j−2, closing in the direction); bullish gap when
  low[j] > high[j−2]. Buy limit at low[j] (top of the gap), valid for candles j+1…j+12, filled when the ask reaches
  it; cancelled if a candle closes below high[j−2] first. Stop = low[j−2] − $0.40. Stop checked on the fill candle.
  Mirror for shorts.
* C6 BB_FADE — a close above the upper Bollinger band (20, 2) with RSI(7) ≥ 80 arms a short; the next candle that
  closes back inside the band and down (close < open), within 3 candles, is the entry. Stop = highest high of the last
  3 candles + $0.40. Target = the 20-period middle band at entry; skipped if that is less than 0.5R away. Mirror for
  longs (RSI(7) ≤ 20).

## Addendum D — peak reversals at swing extremes (frozen 2026-12-03, before any outcome statistic)

Asked for by the user ("sniper entries on the peaks of the highs and lows of each swing that move more than $5
immediately"; they trade 0.02–0.03 lot). A swing high is only known after price has turned, so the earliest signal
that does not repaint is a rejection candle that CLOSES right at a fresh extreme. Same data, fills, costs, controls and
verdict rule as Addendum C (entry candle 18:00–16:29 New York, market entry at the signal close, stop at least $1.50
away, time exit 60 minutes and 16:55, one open trade per family). ATR = ATR14 on M5.

* D1 PEAK_PIN — candle j has the highest high of the last 24 candles (2 hours, j included), its range is at least
  0.5 × ATR, its upper wick (high − max(open, close)) is at least half its range, and it closes in the lower third of
  its range → short at the close. Stop = high[j] + $0.40 (+ spread), at least $1.50. Target 2R. Mirror for longs
  (lowest low of 24, lower wick ≥ half, close in the upper third).
* D2 PEAK_ENGULF — candle j−1 has the highest high of the last 24 candles; candle j closes below the low of candle j−1
  and below its own open (a key-reversal close) → short at the close. Stop = max(high[j−1], high[j]) + $0.40.
  Target 2R. Mirror for longs.
* D3 DAY_EXT — D1 or D2 (whichever fires first), but the extreme must also be the highest high (lowest low) of the
  gold day so far (since 18:00 New York), with at least 24 candles of the day before it → the reversal at the day's
  extreme. Same stop; target 2R.
* Secondary rows: D3 with a 1R target; D1–D3 by session.
* Extra statistic for the user's question: the share of trades whose price moved at least $5 in their favour before
  the exit (maximum favourable excursion within the trade, the stop candle excluded), and $ per trade at 0.01, 0.02
  and 0.03 lot.
* Trade management variants (added before any run, after the user asked for two take-profits and an early "take
  profit now" when price turns): applied to D1, D2 and D3, each with its own placebo and mirror run under the same
  management.
  - M0 FIXED — one target at 2R (the rows above).
  - M1 TP1_BE — half closed at TP1 = 1R; the stop on the other half moves to the entry (break-even); TP2 = 2R; time
    exit 60 minutes. On the TP1 candle the stop is checked first; if that candle also trades back through the entry,
    the second half is counted as closed at the entry.
  - M2 TP1_BE_PROTECT — M1, plus "take profit now": once the best open profit (from candle highs / lows) has reached
    0.5R, a candle that CLOSES with half or more of that best profit given back closes everything still open at that
    close.

## Addendum E — multi-timeframe trend + confirmation candle (frozen 2026-12-03, before any outcome statistic)

Asked for by the user after the Scalper sold into a $110 rally on 3 Dec ("act like a pro trader: multi-timeframe,
confirmation candles"). Same data, fills, costs, controls and verdict rule as Addendum C. Every signal is still
decided on CLOSED candles; higher-timeframe values come from the last CLOSED candle of that timeframe.

* Trend on a timeframe = EMA20 vs EMA50 of its closes (up when EMA20 > EMA50, down when below).
* Scalp filter **S**: the trade direction must equal BOTH the M15 trend and the H1 trend. Time exit 60 minutes (and
  16:55).
* Intraday filter **I**: the trade direction must equal BOTH the H1 trend and the H4 trend. Time exit 240 minutes
  (and 16:55). Target 2R for every base.
* Confirmation **+C**: the base signal fires on candle j; candle j+1 must close beyond candle j's extreme in the trade
  direction (buy: close[j+1] > high[j]; sell: close[j+1] < low[j]). Entry at candle j+1's close; the stop reference
  becomes the most extreme of the base reference and candle j+1. No confirmation → no trade. The filter is checked on
  the entry candle.
* Bases (each candle that meets the rule is a signal; one open trade per row; entry candle 18:00–16:29 New York):
  - PULL — Addendum C C2 (M5 EMA20 / EMA50 trend, dip to EMA20 and close back, stop ref = last 3 candles).
  - DIP — the D2 failed-extreme rule with a 12-candle (1 hour) window, i.e. the end of a pullback: a new 1-hour low
    whose next candle closes above that candle's high and up → buy (mirror sell). Stop ref = the extreme.
  - SWEEP — Addendum C C1 (sweep of an M15 swing, close through the last M5 swing within 12 candles).
  - BRK — Addendum C C3 (strong close through the last M5 swing with the M5 EMA trend). Stop ref = the candle.
* Scalp targets: 1.5R (PULL, SWEEP, BRK), 2R (DIP). Rows: each base × {S, S+C, I, I+C} = 16 rows, all reported.

## Addendum F — the Scalper r8 defaults as one system (frozen 2026-12-03, before any outcome statistic)

Asked for by the user ("Did you already backtest it?"). Addendum E tested each base on its own; this tests the three
bases the Scalper r8 turns on by default, run together the way the script runs them. Same data, fills, costs,
controls and verdict rule as Addendum C.

* Bases: SWEEP (Stop-hunt), BRK (Breakout), PULL (Trend dip), exactly as in Addendum E, Intraday filter (H1 + H4
  trend agree on the signal candle AND on the entry candle), confirmation candle on, target 2R, time exit 240 minutes
  (and 16:55), entry candle 18:00–16:29 New York.
* One trade at a time across all three: a signal is taken only if its entry candle comes after the exit candle of the
  open trade. Two bases on the same signal candle: the first stored wins, in the script's order SWEEP, BRK, PULL.
* Daily stop: after 2 losing trades (net $ < 0) in one gold day (18:00 New York to 18:00), no new entries until the
  next gold day.
* Rows: F_R8 (all of the above) and F_R8_NOSTOP (the same without the daily stop), both reported. Extra numbers, not
  part of the verdict: $ at 0.01 lot per trade, per day and per month; the worst day, worst month, longest losing
  run and the largest drop from a peak (in $ at 0.01 lot).

## Addendum G — the user's documents and transcripts: untested setups, and signal frequency (frozen 2026-12-03, before any outcome statistic)

Asked for by the user ("review all the documents, strategies, transcriptions I sent … the last signal was a week
ago"). Inventory of every entry setup in the uploads (courses 1–3, unified strategy v4, reliability review, M5
strategy, scalping review, 4 transcripts) and where each was already tested: SET-SWEEP simplified (base prereg),
VP-A / VP-C and VP value-area rows (Addendum A), Asian range / NY60 / straddle (base), EMA pullback, momentum break,
retest, FVG retrace, BB fade, sweep + MSS (B, C), peaks (D), multi-timeframe filters (E, F); 4HR, 3LS and 9MA only in
the user's own review (not with these controls). Never tested: the order-block / zone chains (SET-OB, SD-C, Smart
Risk A / B / C) and the IFVG entry. Same data, fills, costs, controls and verdict rule as Addendum C. Entry candle
18:00–16:29 New York unless stated; one open trade per row; stop via the usual rule (reference extreme ∓ $0.40, at
least $1.50); market entry at the trigger close.

**Part 1 — zone chains.** Higher-timeframe (HTF) candles are resampled from M5 and used only after they close.
HTF swings: 2 candles each side, usable once confirmed. A bullish HTF BOS = an HTF close above the latest confirmed
HTF swing high not broken before (each swing broken once); mirror for bearish. At a bullish BOS on HTF candle p: leg
low bar k = the lowest low of HTF candles p−10…p; the order block (OB) = the last down-close candle at k or up to 3
candles before it; OB zone = [low of candle k, high of the OB candle]. No down-close candle → no OB. The leg's FVG =
the first bullish HTF FVG (low[q] > high[q−2]) with k+2 ≤ q ≤ p; zone = [high[q−2], low[q]]. A zone becomes active on
the first M5 candle after HTF candle p has closed and replaces the previous zone of that direction; it expires after
96 M5 candles (M15 zones) or 288 (H1 zones). Before the tap, an M5 close below the zone bottom deletes it. Tap = the
first M5 candle whose low reaches the zone top (with depth: top − depth × height). From the tap candle, a 12-candle
window; the zone is used once. In the window an M5 close below the zone bottom cancels. Triggers: **MSS** = an M5
close above the latest confirmed M5 swing high (2 each side) with the previous close at or below it; **IFVG** = the
first M5 close above the top (low[k−2]) of the latest bearish M5 FVG (high[k] < low[k−2]) formed since the zone
became active and not yet closed through. Stop reference = the lowest low since the tap. Target 2R, time exit 240
minutes (and 16:55). Mirror everything for shorts. Rows:
* G_A_OB15_IFVG — Smart Risk A: M15 BOS whose leg low swept the previous confirmed M15 swing low (leg low below the
  latest swing low confirmed before bar k), M15 OB, any touch, IFVG trigger.
* G_A_OB15_MSS — the same with the MSS trigger (closest to SET-SWEEP's full chain).
* G_OB15_MSS — SET-OB: any M15 BOS (no sweep needed), M15 OB, MSS trigger.
* G_B_OBH1_MSS — Smart Risk B / SD-C: the H1 BOS must be the 2nd bullish BOS in a row; H1 OB; tap needs 30% depth;
  MSS trigger.
* G_C_FVGH1_IFVG — Smart Risk C: an H1 CHoCH (a bullish BOS after 3 bearish BOS in a row); the FVG of its leg; any
  touch; IFVG trigger.

**Part 2 — transcript setups with these controls** (rules from the user's review §9, written there before this run):
* G_4HR — range = M5 candles 00:00–04:00 New York (≥ 44 of 48). After 04:00 a close above the high arms a short
  (below the low a long); a close beyond the other side replaces it; the extreme is tracked from the arming candle.
  The next close strictly inside the range triggers; the setup is used. Stop = extreme ∓ $0.40 (min $1.50); 2R; flat
  16:55; same gold day only. G_4HR_H1 — the same, taken only when the H1 trend (EMA20 vs EMA50) agrees.
* G_3LS — SMMA (Wilder) 21 > 50 > 200, close > SMMA200, SMMA50 > SMMA50 12 candles ago, both gaps > 0.25 × ATR14,
  RSI14 > 50; candles i−3…i−1 down with falling closes; candle i up, open ≤ close[i−1], close ≥ close[i−1] + 0.5 ×
  (open[i−3] − close[i−1]). Stop = entry − 2 × candle i's range (min $1.50); target 1R; exit after 6 candles. Mirror.
* G_9MA — SMA9 > SMA9 3 candles ago, close and SMA9 above SMA50, low ≤ SMA9 < close, candle is a bullish engulfing
  (previous candle down, open ≤ previous close, close ≥ previous open) or a hammer (lower wick ≥ 2 × body, upper wick
  ≤ body); 03:00–12:00 New York; stop = candle low − $0.40 (min $1.50); 1R; 2-hour exit. Mirror.

**Part 3 — signal frequency.** The Addendum E bases with the **H1 trend only** (no H4), confirmation candle, 2R, 240
minutes: G_BRK_H1C, G_PULL_H1C, G_SWEEP_H1C; and G_R10 = Addendum F's system with the H1-only filter (SWEEP + BRK +
PULL, one trade at a time, stop after 2 losses a day).

Extra numbers for every row (not part of the verdict): trades per day, share of gold days with at least one trade,
the longest run of gold days with no trade, $ at 0.01 lot per trade.

## Addendum H — liquidity limit ("sniper") entries (frozen 2026-12-03, before any outcome statistic)

Asked for by the user: "if price will dip for a second to a specific price to trigger stop losses, warn me so I can
put a buy limit". A resting limit order just beyond a liquidity pool, where stops are expected to sit, is filled only
if price runs the stops. Same data, costs, controls and verdict rule as Addendum C, with limit fills: a buy limit at
ask price P fills on the first candle whose bid low ≤ P − spread (at min(P, open + spread) on a gap); a sell limit at
bid price P fills when the bid high ≥ P (at max(P, open)). The stop is checked on the fill candle (a stop and the
fill in the same candle count as a loss); the target from the next candle. Target 2R; time exit 240 minutes after the
fill (and 16:55). One open trade per row: an order whose price is reached while a trade is open is cancelled.

* Pools (buy limits below lows; sell limits above highs; mirror):
  - PD — the previous gold day's low / high; orders live from the gold day's first candle to 16:29 New York.
  - AS — the Asian range (20:00–00:00 New York) low / high; orders live 00:00–16:29 New York.
  - EQ — equal lows / highs: a newly confirmed M15 swing low within 0.10 × ATR14(H1) of the previous confirmed M15
    swing low; pool = the lower of the two; orders live for 96 M5 candles from the confirmation.
  - SW — the latest confirmed M15 swing low / high (2 M15 candles each side); live until a newer swing replaces it.
* Order: limit at pool ∓ 0.25 × ATR14(M5) (beyond the pool), ATR taken on the candle the order is placed; placed only
  if the last close is on the near side of the limit; one fill per pool.
* Stop: 1.0 × ATR14(M5) beyond the limit price. Rows H_<pool> (both sides), H_<pool>_H1 (only in the H1 trend
  direction, EMA20 vs EMA50 of the last closed H1 candle before the fill candle), H_<pool>_H1_3 (as _H1 with a fixed
  $3.00 stop, what $159 allows at 2% and 0.01 lot). 12 rows.
* Extra numbers: fills per day, share of gold days with a fill, how often the fill candle also hit the stop, the
  median $ stop, and what share of pool breaks went on more than 1 ATR beyond the limit (a "cascade", Osler 2005).

## Addendum I — reclaim entries at liquidity pools (frozen 2026-12-03, before any outcome statistic)

Addendum H's limit orders lost in all 12 rows. The descriptive overshoot table (reports/liq_overshoot.md, not a rule
test) shows that after price trades through a pool, a candle closes back on the near side within 15 minutes in about
two thirds of cases. This addendum tests entering only AFTER that close back (the "confirmation" version of the
user's buy-limit idea; the Scalper's Stop-hunt setup already does this for the latest M15 swing, tested in C / E / G).
Same data, fills, costs, controls and verdict rule as Addendum C.

* Pools: PD, AS and EQ exactly as in Addendum H (live windows included). SW is not repeated (it is the Stop-hunt).
* Event: the first candle j in the pool's live window, outside 16:30–18:00 New York, that trades through the pool
  (bid low < pool for a low, bid high > pool for a high), only if the close before the window opened was on the near
  side. One event per pool.
* Reclaim: the first candle k in j … j+2 that closes back on the near side (close > pool for a low, close < pool for a
  high), outside 16:30–18:00. None → no trade for that pool.
* Entry at the close of k: a buy at close + spread (ask), a sell at close (bid). Stop beyond the extreme of candles
  j … k by $0.40 (plus the spread for a sell), at least $1.50 from the entry (the shared `_stops`). Target 2R, time
  exit 240 minutes and 16:55 New York. One open trade per row; a reclaim while a trade is open is skipped.
* Rows: I_<pool> (both sides) and I_<pool>_H1 (only in the direction of the H1 trend, EMA20 vs EMA50 of the last H1
  candle closed by k's close). 6 rows.
* Extra numbers as Addendum H: trades per day, share of gold days with a trade, longest dry spell, median $ stop,
  trades with stops ≤ $4.78.

## Addendum J — affordable stops and a $5 target (frozen 2026-12-03, before any outcome statistic)

Asked for by the user after a Trend dip BUY with a $19.38 stop: "don't give a signal with a big loss; small wins of
$5 or more are enough". Base: the Scalper r10 default system (G_R10 = families_mtf.combo with the H1 trend on the
signal and entry candle, confirmation candle, one trade at a time, stop after 2 losing trades a gold day, 240-minute
and 16:55 exits). Same data, fills, costs, controls and verdict rule as Addendum C. $ figures are at 0.01 lot
($1 per $1 move); the stop distance includes the spread (entry at ask for a buy, the stop is hit on the bid).

* J_R10_CAP: as G_R10, but a confirmed entry whose stop risk is over $4.78 (3% of $159.34) is not taken (it does not
  block later signals). Target 2R.
* J_R10_CAP_T5: as J_R10_CAP, target a fixed $5.00 move from the entry (bid ≥ entry + 5 for a buy, ask ≤ entry − 5 for
  a sell), i.e. +$5.00 at 0.01 lot.
* J_R10_CAP3_T5: as J_R10_CAP_T5 with the cap at $3.19 (2%).
* J_R10_FIX_T5: every G_R10 entry, the setup's stop replaced by a fixed $4.78 risk, target $5.00.
* J_R10_FIX3_T5: as J_R10_FIX_T5 with a fixed $3.19 risk.
* J_BRK_CAP_T5, J_PULL_CAP_T5, J_SWEEP_CAP_T5: J_R10_CAP_T5 with one setup only (Breakout, Trend dip, Stop-hunt).
* 8 rows. Extra numbers: trades per day, share of gold days with a trade, longest dry spell, median $ stop.

## Addendum K — "bait" reversal at a recent low / high (frozen 2026-12-04, before any outcome statistic)

Asked for by the user after the 3 Dec 2026 rally from 3,648 (no signal): enter on the first candle that shows the dip
below / to a recent low was bait (stops taken or the low tested, then buyers take over), as close to the low as a
closed candle allows. Same data, fills, costs, controls and verdict rule as Addendum C. The 3-year data has no volume,
so no volume condition is tested.

* Pool: L = the lowest low of candles j−48 … j−3 (the 4 hours before the last two candles); H = the highest high.
* Signal candle j (closed M5), BUY (mirror for SELL):
  1. Liquidity: m = min(low[j], low[j−1]) is in L − 2·ATR … L + 1·ATR (the old low was swept by up to 2 ATR, or
     tested from within 1 ATR above). ATR = ATR14(M5) of candle j−1.
  2. Candle: a bullish engulfing (candle j−1 red, candle j green, close[j] ≥ open[j−1], open[j] ≤ close[j−1] +
     0.1·ATR) OR a hammer (lower wick ≥ 2 × body and ≥ half the range, close in the top 40% of the range).
  3. Close[j] > L (back above the old low).
  4. The dip: close[j−1] < EMA20(M5)[j−1].
  5. Not 16:30–18:00 New York.
* Entry at the close of j (buy at ask = close + spread; no confirmation candle). Stop: m − $0.40, at least $1.50
  from the entry (the shared `_stops`). Target 2R, time exit 240 minutes and 16:55. One open trade per row.
* Rows: K_RV (both sides), K_RV_H1 (only the H1 trend direction, last H1 candle closed by j's close), K_RV_H1_CAP
  (K_RV_H1 without entries whose stop risk is over $4.78), K_RV_H1_CAP_T5 (as _CAP with a $5.00 target). 4 rows.
* Default rule for the Scalper, fixed now: the new setup ships switched ON only if K_RV_H1 has net mean R ≥ −0.05
  (about break-even, like the setups already on); otherwise it ships OFF with its record shown.

## Addendum L — volume: GLD exchange volume at the bait, climax, absorption, delta, breakouts, volume profile (frozen 2026-12-04, before any outcome statistic)

Asked for by the user ("how can you know and verify volume strategies"). The XAU/USD feed has no volume, so volume
comes from the SPDR Gold Shares ETF (GLD), whose shares are traded on a US exchange with real, reported volume.
Prices, fills, costs, controls (placebo = same New York clock minute on 20 other gold days; mirror), the dev / 2026
split and the CANDIDATE rule are those of Addendum C. Rules frozen now, before any volume statistic was computed
against trade outcomes (the only checks run so far: row counts, time alignment and the GLD / XAU price ratio).

**Data**
* GLD 5-minute bars, regular hours only (09:30–15:55 bar opens, New York), Twelve Data, 2023-12-01 → 2026-12-03
  (`data/gld_m5_utc.csv`, built by `tools/gld_merge.py`, 58,506 bars, 754 sessions). Each bar is matched to the
  XAU/USD candle with the same UTC open time. So every volume condition can only be true while GLD trades:
  22:30–05:00 Philippine time (21:30–04:00 during US daylight saving).
* GLD 1-minute bars, regular hours (`data/gld_m1_utc.csv`, same tool) for the delta.
* RVt[j] = GLD volume of candle j ÷ the mean GLD volume in the same New York clock slot over the previous 20 sessions
  that have that slot (at least 10 needed, past data only). Undefined → every condition using it is false.
* dr[j] (delta ratio) = (up − down) ÷ (up + down) over the five GLD 1-minute bars inside candle j; a 1-minute bar's
  volume is "up" if it closes above its open, "down" if below; if close = open it follows the previous 1-minute close
  (unchanged: half each). All five bars must exist, else undefined.
* L / H, ATR, EMA20 and the H1 trend exactly as Addendum K (L = lowest low of candles j−48 … j−3).

**Rows** (entry at the close of candle j; stop = the shared `_stops`: the reference extreme − $0.40, at least $1.50;
target 2R; time exit 240 minutes and 16:55; one open trade per row; not 16:30–18:00 New York)
1. L_K_RTH — Addendum K_RV_H1 signals on candles that have RVt (baseline for rows 2–4, no volume condition).
2. L_K_VHI — L_K_RTH with max(RVt[j], RVt[j−1]) ≥ 1.5 ("big volume at the bait").
3. L_K_VLO — L_K_RTH with max(RVt[j], RVt[j−1]) < 1.0 ("quiet dip").
4. L_K_DLT — L_K_RTH with dr[j] ≥ +0.2 for a BUY (≤ −0.2 for a SELL).
5. L_CLX — volume climax at the 4-hour extreme: RVt[j] ≥ 3, low[j] ≤ L + 0.5·ATR, close[j] ≥ low[j] + 0.6·range[j]
   → BUY, reference = low[j]; mirror for SELL. Both sides.
6. L_CLX_H1 — L_CLX in the H1 trend direction only.
7. L_ABS — absorption (big effort, small result): RVt[j] ≥ 2, range[j] ≤ 0.6·ATR, low[j] ≤ L + 0.5·ATR, close[j] ≥
   the candle's midpoint → BUY, reference = low[j]; mirror. Both sides.
8. L_DLT_SW — delta at a sweep: low[j] < L, close[j] > L, dr[j] ≥ +0.3 → BUY, reference = low[j]; mirror. Both sides.
9. L_BRK — breakout without volume (baseline for 10): close[j] > the highest high of candles j−12 … j−1, body ≥ 50% of
   the range, H1 trend up, candle j has RVt → BUY, reference = low[j]; mirror.
10. L_VBRK — L_BRK with RVt[j] ≥ 2.
11. L_VP — value-area rejection on the previous GLD session's volume profile: each XAU candle of that session spreads
    its GLD volume evenly over $0.50 price bins from its low to its high; POC = the biggest bin; value area = 70 % of
    the volume, grown from the POC by adding the bigger neighbouring bin. Levels are live from the end of that session
    to the end of the next one (all hours). BUY: the first candle of the period whose low ≤ VAL while the previous
    close > VAL starts the touch; within that candle and the next 5, the first green candle closing above VAL → BUY,
    reference = the lowest low since the touch. SELL mirror at VAH. One touch per level per period.
12. L_VP_H1 — L_VP in the H1 trend direction only.
13. L_SYS_RTH — the Scalper default system (Addendum J base: SWEEP + BRK + PULL, H1 trend on signal and entry candle,
    confirmation candle, 2R, 240 minutes, stop after 2 losing trades a day) — its trades whose signal candle has RVt
    (baseline for 14–15). The filter is applied to the finished trade list.
14. L_SYS_VHI — L_SYS_RTH trades with RVt[signal candle] ≥ 1.5.
15. L_SYS_VLO — L_SYS_RTH trades with RVt[signal candle] < 1.0.

**Ship rule for the Scalper, fixed now.** A row is added switched ON only if its verdict is CANDIDATE (for the filter
rows 2–4, 10, 14–15 the filtered row itself must be CANDIDATE, not just better than its baseline). It would read GLD
volume with `request.security("AMEX:GLD", "5", volume)` (and `request.security_lower_tf` for the delta), so it
could only fire during GLD hours. If no row is CANDIDATE, no volume rule is added and the tick-volume number on the
signal boxes stays information only. 15 rows are tested, so one passing by luck is possible; that is reported with
the result. Results are reported either way.

## Addendum M — US news times and intraday momentum (frozen 2026-12-04, before any outcome statistic)

Asked for by the user ("go further … request permission … research and analysis"). Same XAU/USD data, fills, costs,
controls (placebo = same New York clock minute on 20 other gold days, same side, risk and target; mirror), dev / 2026
split and CANDIDATE rule as Addendum C.

**News calendar** (`data/news_utc.csv`, built by `tools/news_calendar.py`; not committed, rebuildable): release
times of the US jobs report (NFP), CPI, PPI, GDP, PCE / personal income and retail sales from the FRED release
calendar (2025–2026, with times) and ALFRED release dates (2023–2024, stamped 08:30 New York, the standard time of
these reports; ALFRED and FRED agree on every 2025 date), plus every FOMC statement (14:00 New York) from the
Federal Reserve's calendar page. Events at the same minute count once. Event candle j = the M5 candle that opens at
the event minute; ATR = ATR14(M5) of candle j−1.

**Evidence behind the time rows.** Intraday momentum: the return of the day so far predicts the last half hour before
the exchange close (Gao, Han, Li & Zhou 2018 on the S&P 500 ETF; Jin et al. 2020 on Chinese commodity futures;
Baltussen, Da, Lammers & Martens 2021 across 60+ futures). Not found tested on spot gold. The London PM gold fix
"leak" (Caminschi & Heaney 2014) was measured on the pre-2015 fixing, which was replaced by the LBMA Gold Price
auction in March 2015; it is not tested here.

**Rows** (one open trade per row; not 16:30–18:00 New York for entries)
1. M_SYS_ALL — the Scalper default system (as Addendum L row 13, all hours, no volume condition): baseline.
2. M_SYS_NONEWS — M_SYS_ALL without trades whose entry candle opens from 30 minutes before to 60 minutes after an
   event (filter on the finished trade list).
3. M_SYS_NEWS — only those trades (the complement of row 2).
4. M_NEWS_MOM — event candle j with range ≥ 1.5·ATR and close ≠ open: enter at its close in the direction of its
   close (BUY if close > open), stop beyond the candle's far end (the shared `_stops`, reference = low[j] for a BUY,
   high[j] for a SELL), target 2R, time exit 60 minutes.
5. M_NEWS_MOM15 — the first 15 minutes: move = close[j+2] − open[j]; if |move| ≥ 1.5·ATR, enter at the close of j+2 in
   its direction, reference = the lowest low (BUY) / highest high (SELL) of j … j+2, target 2R, time exit 60 minutes.
6. M_IMOM_ROD — intraday momentum to the COMEX close (13:30 New York): r = close of the 12:55 New York candle ÷ close
   of the previous gold day's 13:25 New York candle − 1. r > 0 → BUY at the close of the 12:55 candle; r < 0 → SELL.
   Stop 1·ATR from the entry; exit at the close of the 13:25 candle (no target). One trade a day.
7. M_IMOM_FH — as row 6 but r = close of the 08:45 New York candle ÷ the previous 13:25 close − 1 (overnight + first
   half hour of the COMEX day session, as in Gao et al.).

For rows 6–7 the placebo (same minute, same side, other days) tests whether the morning's direction matters; the
mirror tests the opposite side.

**Ship rule, fixed now.** Rows 4–7 are added to the Scalper switched ON only if CANDIDATE; otherwise not added.
News blackout: the Scalper gets an input where the user types today's news times (Philippine time). Its default is
ON only if row 3's net mean R is below 0 AND at least 0.10 R below row 2's; otherwise the input ships OFF. Results
are reported either way.

## Addendum N — 14 untouched years (Kaggle, 2010–2023): the default signals, and tick-volume rules (frozen 2026-12-04, before any outcome statistic)

Asked for by the user ("try kaggle …"). Every earlier addendum used the Twelve Data history, which starts on
2023-12-12. This addendum uses older years that no rule here was ever built or tested on.

**Data.** Kaggle dataset `novandraanugrah/xauusd-gold-price-historical-data-2004-2024`, version 11, downloaded
2026-12-03 with Kaggle's own library (`kagglehub`): XAUUSD 1- and 5-minute OHLC with broker tick volume,
2004-06-11 → 2026-01-30. The dataset does not name the broker. Converted by `tools/kaggle_merge.py` to
`data/kaggle_m5_utc.csv` and `data/kaggle_m1_utc.csv` (2009-11-01 → 2023-12-12 UTC; not committed). Checks run so far
(none uses trade outcomes): timestamps are broker server time = New York time + 7 h (closes match Twelve Data best
at UTC+2 in winter and UTC+3 in summer, median gap $0.09–0.12 in 2024–Jan 2025); about 270 of 276 possible M5 bars
per gold day from 2010 on (thin, often flat bars before 2008); missing 2025-09-15 → 2025-10-14 and 2026-01-14 → 21;
tick volume is about 8× higher after the October 2025 gap (a new source). So everything below uses 2010–2023 only.

**Common rules.** Fills, costs ($0.30 net, $0.75 stress, $0 gross), stops (`_stops`), targets, exits, the filler-day
filter and the CANDIDATE checks are those of Addendum C, with three changes fixed now:
* Trades counted: gold days 2010-01-04 → 2023-12-11 (Nov–Dec 2009 is warm-up only).
* Dev = 2010–2016, holdout = 2017–2023 (instead of dev < 2026, holdout 2026).
* Placebo: the same New York clock minute on 20 other gold days drawn from the 60 gold days before and after the
  trade (not from the whole history: a $5 stop meant something very different in 2012 and in 2023). Same side, risk,
  target and holding time as before. Mirror unchanged.

**Part A — the signals as shipped (r14 defaults and Intraday mode), on the untouched years**
1. N_SYS — the Scalper default system (Addendum L row 13: SWEEP + BRK + PULL, H1 trend on the signal and entry candle,
   confirmation candle, 2R, 240 minutes, stop after 2 losing trades a day).
2. N_SYS_H4 — the same with the H1 + H4 trend ("Intraday" mode).
3. N_SWEEP — N_SYS with only the stop-hunt reversal setup.
4. N_BRK — only the breakout setup.
5. N_PULL — only the trend-dip setup.
Reported: everything Addendum C reports, plus each year 2010–2023, and the dollar result at 0.01 lot.
Data check (not a test): N_SYS on Kaggle 2023-12-12 → 2025-09-12 next to N_SYS on Twelve Data for the same dates,
to see whether the two feeds give similar trades.

**Part B — tick-volume rules (Addendum L's rows, with broker tick volume instead of GLD volume, all hours)**
* tv[j] = tick volume of candle j. RVt[j] = tv[j] ÷ the mean tick volume in the same New York clock slot over the
  previous 20 gold days that have that slot (at least 10; past data only). dr[j] = Addendum L's delta ratio from the
  five 1-minute bars of candle j, with 1-minute tick volume.
* Volume profile (rows 11–12): the previous gold day (17:00–17:00 New York) instead of the previous GLD session; the
  levels are live through the next gold day.
6. N_K_BASE — Addendum K_RV_H1 (bait reversal with the H1 trend) on candles with RVt: baseline for 7–9.
7. N_K_VHI · 8. N_K_VLO · 9. N_K_DLT — as L rows 2–4.
10. N_CLX · 11. N_CLX_H1 · 12. N_ABS · 13. N_DLT_SW · 14. N_BRK_V0 (baseline) · 15. N_VBRK — as L rows 5–10.
16. N_VP · 17. N_VP_H1 — as L rows 11–12 with the previous gold day's tick-volume profile.
18. N_SYS_VHI · 19. N_SYS_VLO — N_SYS trades with RVt[signal candle] ≥ 1.5 / < 1.0 (baseline: row 1).

**Ship rules, fixed now.**
* Part A changes no signal rule and no default: a change chosen by looking at these years would need yet another
  untouched period to check, and there is none left. The README reports rows 1–5 with their yearly numbers. If
  N_SYS's net mean R over 2010–2023 is ≤ 0, the README says plainly that the default signals lost money on these
  years, and the Scalper's Mode tooltip gets one sentence saying so; if it is > 0, the README says so with "not
  proven" unless row 1 is CANDIDATE. Any default change is left to the user, with the numbers.
* Part B: a row is added to the Scalper switched ON only if it is CANDIDATE (for filter rows, the filtered row itself).
  It would read the chart's own tick volume (`volume` on the user's IC Markets chart), which is a different broker's
  count than this dataset's; that difference is reported. If no row is CANDIDATE, no volume rule is added. 14 volume
  rows are tested, so one passing by luck is possible; that is reported with the result. Results are reported either
  way.

## Addendum O — independent re-test of the "SP2" sniper pullback rulebook, rules frozen exactly as written (frozen 2026-12-07, before any outcome statistic)

Asked for by the user (7 Dec 2026), who supplied `XAUUSD_sniper_pullback_strategy_SP2.md` (another session's
rulebook, dated 7 Dec 2026) and chose "re-test SP2, then improve". SP2 reports +0.375 R a trade after costs for its
15-minute model "SP2-A" (249 trades, 2004 → Jan 2026, 95 % range +0.21 … +0.54, 6 of 6 eras positive), +0.129 R
for the 5-minute "SP2-B" and −0.004 R on 1 minute. Its own Appendix A says the entry-time window and some gates
were chosen after looking at results. This addendum codes SP2's rules from its text alone (no code was shared) and
runs them unchanged. Nothing below has been computed yet; the only checks run on the new files are bar counts.

**Data.**
* K = the same Kaggle XAUUSD dataset as Addendum N (version 11, re-downloaded 2026-12-07 with `kagglehub`), now the
  full period: `tools/kaggle_merge.py --start 2004-06-01 --end 2026-02-01` on `XAU_15m_data.csv`, `XAU_5m_data.csv`
  and `XAU_1m_data.csv` → `data/kaggle_full_m15_utc.csv` (493,881 bars), `kaggle_full_m5_utc.csv` (1,442,422) and
  `kaggle_full_m1_utc.csv` (6,784,493), 2004-06-11 → 2026-01-30, tick volume. SP2 describes its data as "XAUUSD
  M1–MN with tick volume, June 2004 – 30 January 2026, clock New York + 7 h", very probably this dataset.
* TD = Twelve Data XAU/USD M5 (`data/xauusd_m5_utc_latest.csv`, 2023-12-12 → 2026-12-04), no volume; 15-minute bars
  are built from complete groups of three 5-minute bars. **TD-new = 2026-02-02 → 2026-12-04, the only period SP2 never
  saw.**
* PP = the user's Pepperstone MT5 export (Razor account), when it arrives: the same frozen rules, no change, with the
  export's per-candle spread.

**Engine (SP2 §2, §9, §13, §17.2–17.5 and Appendix A, coded literally).** Long side coded once; shorts run on the
price-mirrored series (every price × −1; H1/H4 "bear" states; EMA stack reversed).
* Profiles (SP2 §17.2): M15 → pivot k 2, pool age 32, reclaim 2, BOS within 16 candles of the sweep, HL + trigger
  within 24 candles of the BOS, P0 look-back 32. M5 → 3, 48, 3, 24, 48, 48. 1 minute → the M5 profile (SP2 gives
  k = 3 for 1 m and no other 1 m values).
* Swing high at bar p: high[p] > each of the k highs before it and ≥ each of the k highs after it; known only at bar
  p + k (mirror for swing lows). ATR(14) = Wilder (as Pine `ta.atr`). EMAs as Pine (`adjust = False`).
* Higher timeframes: bars built from the entry file (the 5-minute file for 1-minute runs) in New York time. H1 on the
  hour; H4 from 18:00 New York (18, 22, 02, 06, 10, 14; the last 3 hours); D1 = gold day. State bull = close > EMA50
  and EMA20 > EMA50 of that timeframe; bear = mirror; else neutral. An entry candle sees an H1 / H4 / D1 candle only
  once that candle's end time is at or before the entry candle's close.
* RV (G3): volume ÷ median volume of the same slot (minutes since 18:00 New York ÷ bar minutes) over the previous 20
  gold days, at least 10 of them having that slot, else missing; rv6 = mean of the last 6 non-missing RV values (at
  least 3), else missing (fails G3).
* Per candle, in SP2-115's order: (1) new gold day → delete unfinished setups; (2) confirm pivots (new swing high →
  lastPH; new swing low → pool); (3) drop pools older than the pool age (from the pivot bar); every pool with
  low < level is consumed; the lowest consumed level = "swept"; (4) IDLE and swept and H1 bull (G1) and lastPH > close
  → SWEPT (L = swept, X = low, LH = lastPH, atr0, rv6, sweep bar i0); (5) SWEPT / RECLAIMED: low < X → X = low (and
  "second sweep" if RECLAIMED); close < L − 0.3·atr0 counts up, else resets, 2 in a row → delete (breakdown); SWEPT:
  close > L → RECLAIMED (and the BOS test on the same candle), else bar − i0 ≥ reclaim → delete; RECLAIMED: close > LH
  → BOS (bosBar, HH = high, G2 = H4 bull, G4 = EMA9 > EMA21 > EMA50), else bar − i0 > BOS window → delete; (6) BOS /
  HL_FORMED: close < X → delete; bar − bosBar > HL window → delete; HL_FORMED: low < HL → back to BOS; else close > HH
  (HH of earlier candles) on a candle after the HL's confirmation candle → TRIGGER; BOS: a swing low confirmed now,
  pivot bar > bosBar and level > X → HL_FORMED; finally HH = max(HH, high). A trigger always returns the side to IDLE.
* Gates at the trigger: G2 and G4 (as recorded at the BOS), G3 (rv6 at the sweep ≥ 0.7), G6 (the trigger candle
  opens 18:00–08:00 New York), and no open trade on that side (one trade at a time per side, per model).
* Trade: entry = trigger close; stop = X − 0.25·atr0; R = entry − stop; target 3R. From the next candle: low ≤ stop →
  stop (first, even if the target is also touched), else high ≥ target → target, else at the close of the gold day's
  last candle → time exit. Fills exactly at stop / target. Result R = (exit − entry) ÷ R − cost ÷ R.
* Costs: SP2's 1 basis point of the entry price per round trip (for comparison with SP2) and **Razor $0.30 per ounce
  per round trip** (raw spread about $0.23 + commission $3.50 per lot per side = $0.07 per ounce; the default for
  everything new); sensitivity $0.15 and $0.60. PP: the export's spread at entry + $0.07.
* E0 / E1 (SP2 §8): E0 = first candle after the sweep, before any BOS, that closes bullish, above the previous
  candle's high and above L; stop = lowest low since the sweep − 0.25·atr0. E1 = the BOS candle's close; stop =
  X − 0.25·atr0. Each entry type is its own model with its own one-trade-per-side rule. For "all setups" rows only G1
  applies (as SP2 §8.1).

**Rows.**
1. O_A15 — SP2-A, 15 m, all gates, 3R (SP2 §1.2), by era (2004–07, 2008–11, 2012–15, 2016–19, 2020–23, 2024–26),
   by side, exits.
2. O_B5 — SP2-B, 5 m. 3. O_A1 — the same rules on 1 m.
4. O_BUILD — 15 m build-up (SP2 §8.2): E3 all setups → + H4 → + RV → + EMA stack → + time window.
5. O_E — E0 / E1 / E3, all setups (G1 only), 2R, on 1 m, 5 m, 15 m (SP2 §8.1).
6. O_SESS — 15 m model with H4 + RV + EMA gates, by the session of the trigger (Asia 18–02, London 02–08, NY
   morning 08–12, NY afternoon 12–17 New York).
7. O_TGT — SP2-A with 2R, 3R, 4R, no target. 8. O_MGMT — SP2-A with SP2 §12.1's management rules (breakeven after
   +1.5R; half at 1R; exit when the low comes within 0.25R of X; exit on a close below the first swing low confirmed
   after entry; exit at 12:00 NY; at 10:00 NY; after 8 hours).
9. O_RAND — for each SP2-A / SP2-B trade, 20 random candles from the same year and side with the same stop size in
   ATR, the same target and day-end exit: B1 = any candle with the H1 state agreeing; B2 = candles that also pass H4,
   EMA stack, rv6 ≥ 0.7 and the time window. Reported: real − B1, real − B2, Welch t.
10. O_ROB — SP2 Appendix B.3: k = 3; all windows × 1.5 and × 0.67 (rounded); reclaim within 3.
11. O_TD — SP2-A and SP2-B without G3 (TD has no volume) on TD-new; and K vs TD without G3 on 2023-12-12 → 2026-01-30
   (feed check, same dates).

**Verdict for SP2's headline, fixed now.** On K with SP2's 1 bp cost: "reproduced" if O_A15's mean R is inside
+0.21 … +0.54 and ≥ 5 of 6 eras are positive; "partly reproduced" if its mean R is > 0 with the 95 % range above 0 but
outside SP2's range or < 5 eras positive; "not reproduced" otherwise. Trade-count differences from SP2's 249 are
reported. Reproducing SP2 on the same data only checks the arithmetic: SP2's time window and gates were chosen on
these years, so TD-new and PP are the only real outside tests; with about one 15 m signal a month, TD-new can at most
show a gross failure, which is reported as such.

## Addendum P — the user's full sniper study beyond SP2: pullback types, traps, entries, CLOSE NOW exits, confluence modules (frozen 2026-12-07, before any outcome statistic)

Same data, engine, costs (Razor $0.30 default) and reports as Addendum O. **Decisions use design = 2008-01-01 →
2016-12-31 and check = 2017-01-01 → 2026-01-30** (2004–07 shown, never used for a decision: thin data). Reported for
every row: trades, win %, mean R, 95 % range (mean ± 1.96 standard errors), profit factor, worst drawdown (R),
longest losing streak, trades a week, median stop in $ (per year, and in today's terms = median stop in ATR × the
median ATR(14) of TD 2026-11-05 → 2026-12-04), eras positive. Many rows are tested, so one passing by luck is
possible; requiring both periods is the guard, and the count of rows tested is printed with the results.

**Models.** CORE15 / CORE5 / CORE1 = E3, G1 only, 3R (SP2 setups without SP2's extra gates). A15 / B5 = SP2-A / SP2-B.

**P1 Pullback types (SP2 §6.1 measures, recorded at the sweep).** depth = (P0 − X) ÷ atr0 with P0 = highest high of
the P0 look-back before the sweep; speed = (P0 − sweep-candle low) ÷ atr0 ÷ candles from P0; overlap = mean over
P0+1 … sweep of max(0, min(high, high[1]) − max(low, low[1])) ÷ (high − low). Fast = speed in the top third, slow =
bottom third, choppy = overlap in the top third; the cut-offs are the terciles of all design-period setups that
reached SWEPT on that timeframe, computed once and then applied everywhere. Liquidity pullback = every setup (it swept
a pool and reclaimed it). Reported: E0 / E1 / E3 (G1 only, 3R) by type, timeframe and period. A type gets a
"caution" label if its E3 mean R < 0 in both periods with ≥ 30 trades in each; types are never gates.
Breakout vs reversal: setups deleted as breakdowns — the share whose price reached L − 2·atr0 before closing back
above L that gold day, and the mean R an E0 entry would have had on them.

**P2 Traps, per timeframe (1 m, 5 m, 15 m).**
* Trap A (re-sweep): share of RECLAIMED setups with a second sweep before the BOS; share of stopped-out E0, E1 and
  E3 trades whose 2R target was reached later that gold day; E3 (G1 only and A15 / B5) with vs without a second sweep.
* Trap B (post-sweep consolidation): "consolidation" = after the reclaim and before the trigger, ≥ 4 candles in a row
  whose combined range ≤ 1.0·atr0; "reset" = an HL broken while close ≥ X (SP2-053). Reported: how often each happens,
  E1 vs E3 results on setups with them, and how many E1 trades on those setups were stopped before the E3 trigger.

**P3 Entry models.** E0, E1, E3 with the A15 / B5 gates (G2 and G4 measured at the entry candle for E0, at the BOS
for E1 / E3; G3 at the sweep; G6 at the entry candle), per timeframe: what waiting gains, in R and in trades.

**P4 CLOSE NOW exits (on A15, B5 and CORE15 trades).** Each is tested as an automatic exit (at that candle's close)
against holding to stop / 3R / day end: X1 close below the first swing low confirmed after entry (opposite CHoCH);
X2 close below the HL; X3 low ≤ X + 0.25R (liquidity revisit); X4 the closed H1 state stops being bull; X5 after
reaching +1R, a close ≤ entry + 0.2R (gave back); X6 RSI(14) closes < 40; X7 no new high for 8 candles (15 m) / 24
(5 m); X8 time running out: the first candle closing at or after 16:00 New York with the target more than 1R away;
X9 the 12:00 New York sleep close; X10 news: the last candle closing ≥ 15 minutes before a US high-impact release in
`data/news_utc.csv` (2023-01 → 2026-01 only; descriptive, small n). An exit becomes an automatic "CLOSE NOW" only if
it raises mean R against holding by ≥ +0.02R in both periods on 15 m and does not lower it on 5 m; otherwise it is a
warning. For every warning: the share of trades that still reached the target after it fired, and their mean final
R. "TP probability" table: on CORE15 and CORE5 trades, the share that reach the target before day end from each
state (R still to go ≤ 1, 1–2, > 2 × hours left ≤ 1, 1–3, 3–6, > 6), design vs check; shown in the rulebook only for
cells with ≥ 30 trades in both periods and a difference ≤ 10 points.

**P5 Confluence modules.** Standalone (SP2 §10's protocol: in the H1 trend, entry at the signal close, stop
1.5·ATR, 2R, day-end exit, one trade at a time, vs random candles in the same H1 trend): S1 EMA9/21 cross; S2 "real"
cross (SP2-080) plus whipsaw rate (crosses back within 10 candles) and follow-through (+1 ATR before −1 ATR); S3
RSI(14) crosses up 30 / 40 / above 70; S4 MACD(12,26,9) histogram turns positive; S5 Bollinger(20,2) wick below the
lower band and close back inside; S6 squeeze breakout (band width in its lowest 20 % of 100 candles, then a close
above the upper band); S7 volume spike (≥ 2× its 20-candle mean, bullish candle); S8 VWAP bounce (session VWAP from
18:00 New York, hlc3 × tick volume: low ≤ VWAP < close, bullish candle). A standalone module could become a signal
only with mean R > 0 in both periods and t ≥ 2 against random; otherwise it is not a signal.
Inside (each added as one extra gate to A15, and to CORE15, on 15 m; 5 m reported beside): F1 EMA21 held (no close
below EMA21 from P0 to the sweep); F2 EMA50 held; F3 EMA stack at the trigger; F4 RSI(14) < 30 at the sweep; F5 RSI
bullish divergence at the sweep (RSI at the sweep candle > RSI at the swept pool's pivot candle); F6 RSI ≥ 50 at the
trigger; F7 MACD histogram > 0 at the trigger; F8 sweep-candle low below the lower Bollinger band; F9 squeeze
(band width in its lowest 20 % of 100 candles) at the BOS; F10 sweep-candle volume ≥ 1.5× its 20-candle mean; F11
RV at the trigger ≥ 1.0; F12 sweep low at or below the prior gold day's VAL (tick-volume profile, rows of 0.03 % of
the day's high, 70 % value area); F13 trigger close above the prior day's POC; F14 sweep candle closes above VWAP;
F15 trigger above VWAP; F16 ADX(14) ≥ 20 at the sweep; F17 Choppiness Index(14) ≤ 61.8 at the sweep; F18 overlap
below the choppy cut-off; F19 D1 state agrees; F20 the swept pool lies within 0.15·atr0 of the prior day's low, the
Asia-session low (18:00–02:00 New York) or a $10 round number ("external liquidity"); F21 no second sweep (SP2's
"A+"). Decision for each: **gate** if, on 15 m, mean R with it ≥ mean R without it + 0.05 in both periods, it keeps
≥ 40 % of the trades, and on 5 m it is not worse by more than 0.05 in either period; **label** if it raises mean R in
both periods but fails one of the other conditions; **ignore** otherwise. Removal works the same way for SP2's own
gates G2, G3, G4, G6: each is dropped from A15 in turn and must earn its place by the same rule (measured as "A15"
vs "A15 without it").
Bias-timeframe variants (15 m only; separate engine runs because G1 decides which setups start): G1 on H2 or H3
instead of H1, and G2 on D1 instead of H4. Reported, and adopted only by the gate rule above.

**P6 Final model and ship rules.** The rulebook's signal = A15 plus only the changes that pass P4 / P5 above; nothing
is tuned beyond that. If Addendum O's verdict is "not reproduced", the rulebook says so first and presents the best
model by these rules with its numbers, including "no signal is worth trading" if every row is ≤ 0 in either period.
Risk sizing uses the user's balance as an input (default $60, risk 1 % = $0.60): lots = floor(balance × risk ÷
(stop $ + cost $) ÷ 100, 0.01); below 0.01 → "SKIP". Reported: the share of 2024–2026 signals that fit at $60 and
the balance each median stop needs. Drawings (channels, trendlines, S/R zones, containers, previous-day levels) are
specified in the rulebook from confirmed pivots; they are not backtested here and the rulebook says so. Every result
is reported, including the rows that fail. No Pine script changes in this addendum.

## Addendum Q — GBPUSD: how it moves, "breakout about to happen", and scalp setups (pullback, rally, breakout, retest, London / Asian range, SN1 port) (frozen 2026-12-08, before any outcome statistic)

The user is switching from gold to GBPUSD and wants a scalper (5-minute chart, target $5–10 an hour at about 0.04 lot)
with a separate map, a warning when a breakout is about to happen, and setups for pullbacks, rallies, breakouts and
retests, with a judgement of how fast and how consistent the move is and whether it is a fakeout. Everything below is
written before any setup result, speed or fakeout statistic has been computed on GBPUSD.

**Data.** Twelve Data `GBP/USD` 5-minute candles 2020-03-19 → 2026-12-08 (tools/fx_td_merge.py: Sydney time → UTC,
duplicates dropped, weekend Friday 17:00 → Sunday 17:00 New York removed). 15-minute and H1 / H4 candles are built
from them. No volume. **Design period 2020-04-01 → 2023-06-30, check period 2023-07-01 → 2026-12-08.** 2020-03 is
used only to warm indicators up. Decisions need both periods.

**Costs (Pepperstone Razor, MT5).** Spread 0.2 pip average (Pepperstone's own table) + commission $3.50 per lot per
side ($7 round trip = 0.7 pip) = **0.9 pip per trade** default; **1.5 pip** stress case (wider spreads at the open,
news and slippage). 1 pip = 0.0001; at 0.04 lot one pip is $0.40, so $5 = 12.5 pips and $10 = 25 pips.
Prices are Twelve Data's (mid) quotes; the cost is subtracted once per trade.

**Clock.** Sessions in New York time (Philippine time shown in reports): Asia 19:00–02:00, London 02:00–08:00 (the
"London open" hour 02:00–03:00 = 15:00–16:00 PHT in winter), London / New York overlap 08:00–12:00, New York
afternoon 12:00–17:00, rollover 17:00–19:00 (thin). The forex day rolls at 17:00 New York; Fridays end at 17:00.

**Common trade rules (all setups unless stated).** Entry at the close of the signal candle; stop as the setup
defines, never closer than 3 pips (wider kept); **target 1.5R; time stop 12 candles (1 hour)** at that candle's close;
stop counted first if stop and target are inside the same candle; no trade opens in the last hour before the Friday
close; one trade at a time per setup and side. Results: trades, win %, mean R net of cost, 95 % range, profit
factor, worst drawdown (R), trades a day, mean pips net, **$ per trade and $ per hour of the London + New York
window (02:00–12:00 NY) at 0.04 lot**, by period, by session and by year. Variants reported but adopted only by
the rule below: target 1R and 2R, time stop 6 and 24 candles, cost 1.5 pip.

**H1 trend (used where stated).** H1 candles from the 5-minute candles (clock hours), EMA20 / EMA50 of H1 closes;
up = H1 close > EMA50 and EMA20 > EMA50 (down mirrored); a closed H1 candle counts from the 5-minute candle that
ends it. **5-minute indicators:** ATR(14) Wilder, EMA 9 / 21 / 50, Bollinger(20, 2).

**Q0 How GBPUSD moves (descriptive, no decision).**
* Range of each H1 candle (pips) by hour (New York and PHT) and session; share of hours whose range ≥ 12.5 and
  ≥ 25 pips; the "perfect trade" per hour = max(high − open, open − low) − 0.9 pip and the share ≥ 12.5 / 25.
* Daily range; Asian range (19:00–02:00 NY); share of days London (02:00–08:00) breaks the Asian high, the low,
  both, neither.
* Speed: share of 5-minute candles ≥ 5 pips; time for a 10-pip move from each session start.
* Consistency: lag-1 autocorrelation of 5-minute, 15-minute and 1-hour returns per session (positive = moves tend
  to continue, negative = they tend to reverse); efficiency ratio ER(12) = |close − close[12]| ÷ sum of |close
  changes| over 12 candles.
* Fakeouts: for breaks of (a) the Asian high / low during 02:00–05:00 NY, (b) the previous day's high / low,
  (c) the 24-candle (2-hour) high / low, (d) round numbers 00 / 50: the share where price closes back on the other
  side within 6 candles (fakeout rate), and the median and 75th percentile of how far it went beyond the level
  before returning (pips), per session and period.

**Q1 "Breakout about to happen" (squeeze warning).** Squeeze = Bollinger(20, 2) width on 5 m in its lowest 20 % of the
last 100 candles **and** the last 12 candles' range ≤ 1.0 × the median 12-candle range of the same clock hour over
the previous 20 days. Measured: the probability that the next 12 candles' range ≥ 1.5 × that hour's median
(an expansion), after a squeeze vs all candles of the same hour; the share of expansions that go with the H1
trend; and the fakeout rate of the first 24-candle break after a squeeze vs other 24-candle breaks.
**The warning goes into the map only if** a squeeze raises the expansion probability by ≥ 10 percentage points in
both periods; it is a direction-free warning unless the with-trend share is ≥ 60 % in both periods.

**Q2 Setups (5 m, both sides, long rules shown; shorts mirrored).**
* **S1 PULLBACK** — H1 up; EMA21 > EMA50 on 5 m; a candle's low ≤ EMA21 within the last 3 candles; the signal candle
  closes above the previous candle's high and above EMA21. Stop = lowest low of the last 4 candles − 0.1·ATR.
* **S2 RALLY** — H1 up; a candle with body ≥ 1.0·ATR, close in the top 25 % of its range, close > highest high of
  the previous 12 candles. Stop = that candle's low − 0.1·ATR.
* **S3 BREAKOUT** — H1 up; close > highest high of the previous 24 candles (2 hours) after at least 12 candles
  without a new 24-candle high. Stop = max(level − 1.0·ATR, lowest low of the last 6 candles − 0.1·ATR)
  (whichever is closer to entry, then the 3-pip minimum).
* **S4 RETEST** — after an S3 breakout of level L (signal or not), within the next 12 candles: a candle's low ≤ L +
  0.2·ATR and it closes > L (first time only). Stop = that candle's low − 0.2·ATR.
* **S5 LONDON BREAKOUT** — no H1 condition; the first 5-minute close above the Asian high (19:00–02:00 NY) between
  02:00 and 05:00 NY; Asian range must be 10–60 pips. Stop = the Asian midpoint; exit at 1.5R, stop, or 12:00 NY
  (this setup has no 1-hour time stop).
* **S6 ASIAN FAKEOUT (Judas swing)** — between 02:00 and 05:00 NY a candle trades ≥ 0.1·ATR below the Asian low and,
  within 6 candles, a candle closes back above the Asian low → long. Stop = lowest low since the break − 0.1·ATR;
  target 1.5R; exit by 12:00 NY. (The high side mirrored → short.) First signal per day and side only.
* **S7 SN1 PORT (15 m)** — the gold rulebook's SN-15 exactly as frozen (Addendum P final model: H1 state, pools,
  sweep → reclaim → BOS → HL → trigger, stop X − 0.25·ATR, 3R, day-end exit, window 18:00–08:00 NY) run by
  `xauval/sp2.py` on GBPUSD 15-minute candles with the 17:00–18:00 New York rollover hour removed (so the gold engine's
  day, 18:00 → 17:00, applies unchanged); cost 0.9 pip. Reported also without the time window.
Labels measured on S1–S4 (never gates unless they pass the gate rule): **consistent** = ER(12) ≥ 0.30 at entry,
**fast** = the last 3 candles' range ≥ 1.5·ATR, **squeeze before** (Q1 in the last 12 candles), **London + NY window**
(02:00–12:00 NY), **near a round number** (entry within 3 pips of a 00 / 50 level against the trade).
Gate rule (same as Addendum P): a label becomes a gate if mean R with it ≥ mean R without it + 0.05 in both periods
and it keeps ≥ 40 % of the trades.

**Random baseline.** For each setup, random 5-minute candles in the same H1 trend state, the same sessions and the
same side, with the setup's own stop distances drawn in ATR units from its trades, the same target / time stop and
cost (20 random trades per real trade, fixed seed 20261208). Welch t of the setup against its baseline per period.

**Decision rule (frozen).** A setup becomes a **SIGNAL** (on by default in the Signals script) only if, at 0.9 pip
cost, its mean R > 0 in **both** periods with ≥ 100 trades in each, its t against random ≥ 2.0 in the check period,
and its mean R at 1.5-pip cost is ≥ 0 over the whole sample. A setup that fails is shown, if at all, as a grey
**PRACTICE** mark (off by default) carrying its tested numbers. A target / time-stop variant replaces the default
only if it raises mean R by ≥ 0.05 in both periods. If no setup passes, the Signals script says so in its table and
shows practice marks only; nothing is tuned after the results to make something pass.

**Q3 The $5–10 an hour check.** From Q0 and Q2: the share of London + NY hours in which even a perfect trade made
≥ 12.5 / 25 pips; the setups' actual net $ per hour of that window at 0.04 lot; the lot size each passing setup
would need for $5 an hour on average, and its worst drawdown in $ at that size against a $60 balance.

**Map content (not backtested, labelled so).** Sessions in PHT, the Asian range box, previous day high / low, round
numbers 00 / 50, 24-candle high / low, the squeeze warning (only if Q1 passes), the H1 trend, a speed / consistency
meter (ATR in pips, ER(12)), and the fakeout rates from Q0 as text. No signals in the map.

## Addendum R — GBPUSD wider search: fade scalps, day trades, time-of-day effects, close-the-trade warnings, and an untouched 2010–2020 test (frozen 2026-12-08, before any outcome statistic of this addendum)

Addendum Q found no 5-minute setup that made money after costs. The user asks for a wider search ("scalping and day
trading … until you find a profitable setup") and for a warning to close an open trade when the setup is invalidated
or the target looks unlikely. Searching many ideas on the same data until one looks good would find luck, not an
edge, so this addendum fixes the whole search in advance and adds a **test period nobody has looked at**.

**Data and periods.** Discovery = the Addendum Q data (Twelve Data, design 2020-04-01 → 2023-06-30, check
2023-07-01 → 2026-12-08); already seen in Q, used here to choose. **Holdout = Oanda GBP/USD 2010-01-01 → 2020-03-18**
(`data/gbpusd_oanda_m5_utc.csv`, see data/README.md; only range statistics were computed on it before this was
written). 2009 and earlier are used only to warm indicators up. The holdout is run **once**, after every choice below
has been made on discovery data and written into the report.

**Common rules.** As Addendum Q: entry at the signal candle's close; stop never closer than 3 pips; stop counted
first if stop and target fall in the same candle; no entry in the last hour before the Friday close; one trade at a
time per family and side; cost 0.9 pip a trade (stress 1.5 pip), applied to holdout trades too (today's Razor costs).
H1 trend as in Q. **H4 trend:** 4-hour candles of the forex day (blocks starting 17:00, 21:00, 01:00, 05:00, 09:00,
13:00 New York) from the 5-minute candles, EMA20 / EMA50 of their closes, up = close > EMA50 and EMA20 > EMA50; a
closed H4 candle counts from the 5-minute candle that ends it. All families run on 5-minute candles; long rules
shown, shorts mirrored.

**Families.**
* **R1 FADE (scalp, 02:00–12:00 NY).** Watched levels above price: the 2-hour high (highest high of the previous 24
  candles), the day's Asian high (from 02:00 NY), the previous forex day's high, and a round 00 / 50 level. Break = a
  candle closes above the level (for a round level: the previous close was below it). Fake = within the next 6
  candles a candle closes back below that level → **short** at that close (first time per break). Stop = highest high
  from the break candle to the entry candle + 0.1·ATR. If several levels signal on the same candle: one trade, stop
  from the earliest of those breaks. Time stop 12 candles. Variants: target 1R / 1.5R / 2R × {any H1 state, H1 trend
  in the trade's direction}.
* **R2 BAND FADE (scalp).** Previous candle closed below the lower Bollinger band (20, 2), this candle closes back
  above it → long. Stop = lowest low of the last 3 candles − 0.1·ATR. Time stop 12 candles. Variants: target = the
  middle band at entry (trade skipped if that is less than 0.5R away) / 1R / 1.5R × session {Asia 19:00–01:00 NY,
  London + NY 02:00–12:00 NY}.
* **R3 TREND PULLBACK DAY TRADE.** H4 up and H1 up; the candle's low ≤ the H1 EMA20 (value of the last closed H1
  candle) and it closes above it, close > open; 02:00–11:00 NY; first signal per day and side. Stop = lowest low of
  the last 12 candles − 0.1·ATR. Exit at target or the 16:55 NY candle's close. Variants: target 1.5R / 2R / 3R.
* **R4 PREVIOUS-DAY BREAKOUT DAY TRADE.** H4 up; the first close above the previous forex day's high between 02:00 and
  11:00 NY. Stop = lowest low of the last 12 candles − 0.1·ATR. Exit at target or 16:55 NY. Variants: 1.5R / 2R / 3R.
* **R5 LONDON MOVE → NEW YORK (day, time-based).** London move = close of the 07:55 candle − open of the 02:00 candle
  (NY). If |move| ≥ 20 pips, enter at the 07:55 candle's close; stop 20 pips; no target; exit at the close of the
  candle before X. Variants: direction {same as London, opposite} × X {10:00, 12:00, 16:00 NY}.
* **R6 HOUR DRIFT (time-based).** For each New York hour, the mean of (hour close − hour open) in pips with its t,
  per discovery period. Hours with |t| ≥ 2.5 in both design and check, same sign, are traded: enter at the previous
  candle's close, exit at the hour's last close, direction = that sign, stop 15 pips, no target. One variant per
  qualifying hour; no qualifying hour = no candidate.
* **R7 FIX FLOWS (time-based, from the cited papers: the US dollar tends to strengthen in the hours before the big
  fixings and weaken after them).** Legs (each a variant): GBPUSD short in the 1 h / 2 h before the 16:00 London fix;
  long in the 1 h / 2 h after it; short in the hour before the Tokyo fix (09:55 Tokyo), long in the hour after it.
  Stop 10 pips, no target, exit at the leg's end.
* **Info only (cannot become signals here):** Q's S1–S6 (adopted versions) and S7 (SN1 port) are also run on the
  holdout and reported.

**Random baseline** (R1–R4): as Q (same side, trend state the family uses, session, period; stop sizes drawn in ATR
units from the trades; same exits; 20 per trade; seed 20261208). Time-based families (R5–R7) are judged against zero.

**Choice of variant (discovery only, before the holdout).** Per family, the variant with the highest
min(design mean R, check mean R) at 0.9 pip; ties → the first listed. R6 takes every qualifying hour.

**Discovery pass.** Mean R > 0 at 0.9 pip in design and in check, with ≥ 100 trades in each (≥ 60 for R3, R4, R5,
R6, R7); check-period t ≥ 2 against random (R1–R4) or against zero (R5–R7); discovery mean R ≥ 0 at 1.5 pip.

**Holdout pass (run once).** Mean R > 0 at 0.9 pip with **t against zero ≥ 2.6** (stricter because about ten
candidates go to the holdout); mean R ≥ 0 at 1.5 pip; mean R > 0 in at least 6 of the 10 years 2010–2019.

**Decision.** **SIGNAL** = discovery pass **and** holdout pass → a BUY / SELL in the Signals script, on by default,
with its tested numbers. Everything else stays a grey practice mark, off by default. Nothing is re-tuned after the
holdout; if nothing passes, the report and the script say so.

**Close-the-trade warnings (tested on every trade of R1–R4's chosen variants and S1–S6, pooled, per period:
design, check, holdout).** While a trade is open, the first candle on which:
* **W1 H1 FLIP** — the closed-H1 trend state turns against the trade (down for a long);
* **W2 SIGNAL CANDLE BROKEN** — a close below the signal candle's low;
* **W3 STRONG CANDLE AGAINST** — a candle closes down with body ≥ 1·ATR;
* **W4 NO PROGRESS** — after 6 candles (scalps) or 12 candles (R3, R4) the best price so far is below entry + 0.5R;
* **W5 GAVE BACK** — price had reached + 1R and a candle closes at or below entry.
For each warning: mean R of closing at that candle's close minus mean R of holding to the normal exit, over trades
where it fired before the exit, and the share of those trades that still reached the target. A warning becomes
**CLOSE NOW** if closing beats holding by ≥ 0.05 R in design, check **and** holdout with ≥ 200 warned trades in each;
otherwise it is shown as **WATCH** with its measured "still reached the target" %.

**$ check.** For any SIGNAL: trades a day, net $ a day and per London + NY hour at 0.04 lot, the lot needed for $5 an
hour, and its worst drawdown in $ at that lot against a $60 balance.

## Addendum S — GBPUSD on other timeframes: 1-minute, 15-minute, 30-minute, 1-hour, 4-hour, daily (frozen 2026-12-08, before any outcome statistic of this addendum)

The user asks not to limit the search to 5 minutes. The same kinds of setups are written once, in bars, and run on
every timeframe; each timeframe has its own untouched holdout, used once.

**Timeframes and periods.**
* **1 m** — Oanda 1-minute candles only (Twelve Data's 1-minute history starts 2020-04-07 and would take about 500
  requests): design 2010-01-01 → 2014-12-31, check 2015-01-01 → 2017-12-31, **holdout 2018-01-01 → 2020-03-18**.
* **15 m, 30 m, 1 h** — from 5-minute candles: discovery = Twelve Data (design 2020-04-01 → 2023-06-30, check
  2023-07-01 → 2026-12-08), **holdout = Oanda 2010-01-01 → 2020-03-18** (as Addendum R).
* **4 h, 1 D** — from one continuous 5-minute series (Oanda to 2020-03-18 15:00 UTC, Twelve Data after, so long
  indicators warm up): design 2006-01-01 → 2012-12-31, check 2013-01-01 → 2020-03-18, **holdout = Twelve Data
  2020-04-01 → 2026-12-08**. 4-hour and daily candles follow the forex day (4-hour blocks from 17:00 New York; the
  day 17:00 → 17:00 New York); 15 m / 30 m / 1 h are clock candles.
**Higher timeframe for the trend filter:** 1 m → 15 m, 15 m → 1 h, 30 m → 4 h, 1 h → 4 h, 4 h → 1 D, 1 D → weekly
(week from Sunday 17:00 New York). Trend up = higher-timeframe close > EMA50 and EMA20 > EMA50, closed candles only.

**Costs.** 0.9 pip a trade plus an **overnight swap of 0.5 pip per rollover held (three on Wednesday)**, both
directions (assumed: Pepperstone's live GBPUSD swap could not be read; a comparison site listed −0.17 / −0.34). Stress:
1.5 pip a trade and 1.0 pip a night.

**Common rules.** Entry at the signal candle's close; stop never closer than 3 pips; stop counted first; one trade at
a time per family and side. Timeframes up to 1 h: no entry on candles opening 16:00–19:00 New York or on Friday from
15:00 New York; trades are closed at the last candle before a gap of more than 2 hours (weekend). 4 h and 1 D: trades
may be held over weekends (closed only before a gap of more than 4 days).

**Families (long rules; shorts mirrored).**
* **T1 PULLBACK** — higher-timeframe trend up; EMA21 > EMA50; a low ≤ EMA21 within the last 3 candles; close > the
  previous candle's high and > EMA21. Stop = lowest low of 4 candles − 0.1·ATR(14). Target 1.5R or 2R; time stop 12 candles.
* **T2 DONCHIAN BREAKOUT (trend following)** — higher-timeframe trend up; close > highest high of the previous 20
  candles. Stop = entry − 2·ATR. Exit variants: (a) trailing: the first close below the lowest low of the previous
  10 candles (maximum 200 candles); (b) target 3R, time stop 50 candles.
* **T3 FAKEOUT FADE** — a close above the previous 20-candle high, then within 3 candles a close back below that
  level → short. Stop = highest high since the break + 0.1·ATR. Target 1.5R or 2R; time stop 12 candles.
* **T4 BAND FADE** — previous close below the lower Bollinger band (20, 2), this close back above it → long. Stop =
  lowest low of 3 candles − 0.1·ATR. Target = the middle band (skipped if less than 0.5R away); time stop 12 candles.
* **T5 MOVING-AVERAGE CROSS (1 h, 4 h, 1 D only)** — EMA50 crosses above EMA200 → long. Stop = 3·ATR. Exit at the
  close when EMA50 crosses back below EMA200 (maximum 500 candles).

**Random baseline:** random candles in the same period, session, side and (T1, T2) trend state; stops in ATR units
and targets in R drawn from the family's own trades; the same exit rule; 20 per trade; seed 20261208.

**Choice of variant (discovery only):** per family and timeframe, the variant with the highest min(design, check)
mean R at base cost; ties → the first listed.

**Discovery pass:** mean R > 0 in design and in check with at least 100 trades each (4 h: 50; 1 D: 25); check t
against random ≥ 2.0; discovery mean R ≥ 0 at stress cost.

**Holdout pass (once):** mean R > 0 with t against zero ≥ 2.6; mean R ≥ 0 at stress cost; mean R > 0 in at least
60 % of the calendar years in the holdout that have trades.

**Decision:** SIGNAL = discovery pass and holdout pass. A SIGNAL is built into a script for its own timeframe, with
its lot shown against the $60 balance (0.01 lot = $0.10 a pip is the smallest size); everything else is reported
and stays out of the scripts (or practice only). Nothing is re-tuned after the holdout.

## Addendum T — GBPUSD confluence search: every setup the user listed, alone and with confluences, on 5 m, 15 m, 1 h, 4 h (frozen 2026-12-08, before any outcome statistic of this addendum)

The user lists support / resistance, trendlines and counter-trendlines, channels, candlestick patterns, EMA 9 / 50,
Bollinger bands, MACD, RSI divergence, overbought / oversold, breakouts, reversal patterns, FVG, order blocks, volume
profile / POC, session volume, Wyckoff, liquidity sweeps and break-and-retest, and asks to combine and improve them.
Each is written below as an exact rule. Every entry trigger is tested alone, with one confluence and with two, with
four exits — about 66,000 combinations. Because the best of that many will look good by luck, the search has three
stages and only the last, untouched one decides.

**Timeframes.** 5 m, 15 m, 1 h, 4 h. Higher timeframe for the trend confluence: 5 m and 15 m → 1 h; 1 h → 4 h;
4 h → 1 D (as Addendum S). 1 m is left out (Addendum S: costs alone are about 0.25 R a trade at 3–4-pip stops); daily
is left out (about one trade a month — too few for combinations).

**Data and periods.**
* *Price track, 5 m / 15 m / 1 h:* design Twelve Data 2020-04-01 → 2023-06-30, check 2023-07-01 → 2026-12-08,
  holdout Oanda 2010-01-01 → 2020-03-18.
* *Price track, 4 h:* Oanda to 2020-03-18 then Twelve Data; design 2006 → 2012, check 2013 → 2020-03-18, holdout
  2020-04-01 → 2026-12-08.
* *Volume track (anything using tick volume or the volume profile), all four timeframes:* Oanda only (Twelve Data has
  no forex volume): design 2010 → 2014, check 2015 → 2017, holdout 2018-01-01 → 2020-03-18.
* These holdouts were also the holdouts of Addenda R / S (for other rules). Nothing in this addendum was chosen from
  those results; a pass here is still read with that in mind.

**Common rules** (as Addendum S): entry at the signal candle's close; stop never closer than 3 pips; stop first on
the same candle; a stop fills at the candle's open when price gaps beyond it; one trade at a time per combination and
side; shorts are the exact mirror of longs. 5 m / 15 m / 1 h: no entry on candles opening 16:00–19:00 New York or on
Friday from 15:00; trades closed at the last candle before a gap of more than 2 hours. 4 h: held over weekends.
Costs 0.9 pip a trade + 0.5 pip a night (Wednesday ×3); stress 1.5 pip + 1.0 pip a night.

**Indicators.** EMA 9 / 21 / 50 / 200; RSI 14 (Wilder); MACD 12 / 26 / 9; Bollinger 20, 2; ATR 14; ADX 14; pivots =
3-candle fractals (a low lower than the 3 candles on each side), usable 3 candles after the pivot; tick volume and
its 20-candle average; previous forex day's volume profile from Oanda 5-minute candles (each candle's tick volume
spread evenly over 1-pip bins from its low to its high; POC = the fullest bin; value area = 70 % of the volume,
grown from the POC towards the fuller neighbour).

**Entry triggers (long; shorts mirrored).** Stop = the rule's own structure − 0.1·ATR.
1. RSI_OS — RSI crosses back above 30. Stop: lowest low of 5.
2. RSI_DIV — a pivot low lower than the previous pivot low 5–50 candles earlier, with a higher RSI, RSI at the new
   pivot < 40; entry when the pivot is confirmed. Stop: the pivot low.
3. MACD_X — MACD line crosses above its signal line. Stop: lowest low of 5.
4. MACD_DIV — as RSI_DIV with the MACD line (MACD < 0 at the new pivot). Stop: the pivot low.
5. EMA9_50 — EMA 9 crosses above EMA 50. Stop: lowest low of 10.
6. ENGULF — bearish candle then a bullish candle that opens at or below its close and closes at or above its open,
   with a bigger body. Stop: lower of the two lows.
7. PINBAR — lower wick ≥ 2 × body and ≥ 60 % of the range, close in the top third, range ≥ 0.5·ATR, low = lowest of
   5. Stop: its low.
8. INSIDE_BO — an inside candle, then a close above the mother candle's high. Stop: the mother candle's low.
9. MORNSTAR — bearish candle with body ≥ 0.5·ATR, a small candle (body ≤ 0.3 × that body), then a bullish close
   above the middle of the first body. Stop: lowest low of the three.
10. BB_REENTRY — previous close below the lower band, this close above it. Stop: lowest low of 3.
11. BB_SQUEEZE_BO — band width (previous candle) in the lowest 20 % of the last 120 candles, close above the upper
    band. Stop: the middle band.
12. DONCH_BO — close above the highest high of the previous 20 candles. Stop: lowest low of 5.
13. BREAK_RETEST — close above the latest confirmed pivot high; within 12 candles a low at or below that level
    + 0.2·ATR and a close above it. Stop: the retest candle's low.
14. SWEEP — low below the latest confirmed pivot low (no older than 50 candles), close back above it. Stop: its low.
15. SPRING (Wyckoff) — the previous 40 candles' range ≤ 8·ATR; low below that range's low, close back inside.
    Stop: its low.
16. FVG_RET — a bullish gap (low > the high two candles earlier, gap ≥ 0.3·ATR); within 30 candles the first candle
    that trades into the gap: if it closes above the gap's bottom and is bullish → long; if it closes below → the gap
    is void. Latest gap only. Stop: the lower of its low and the gap bottom.
17. OB_RET — a displacement (close − the open 3 candles earlier ≥ 2·ATR) that closes above the latest pivot high;
    order block = the last bearish candle in the 5 candles before the displacement; within 50 candles the first
    candle that trades into the block: closes above the block's low and bullish → long; closes below → void. Stop:
    the lower of its low and the block's low.
18. SR_BOUNCE — support = the last 5 confirmed pivot lows (within 200 candles) and the previous day's low; low within
    0.15·ATR of a support, close above it by 0.1·ATR, bullish candle. Stop: its low.
19. TL_BOUNCE — rising line through the last two confirmed pivot lows (second higher, at most 60 candles ago); low
    within 0.1·ATR of the line (or below it), close above it, bullish candle. Stop: its low.
20. TL_BREAK (counter-trendline) — falling line through the last two confirmed pivot highs (second lower); close
    crosses above it. Stop: lowest low of 10.
21. CHANNEL — 50-candle linear regression of closes rising; low at or below the line − 2 standard errors, close back
    above that lower channel line. Stop: its low.
22. DOUBLE_BOTTOM — two confirmed pivot lows 10–60 candles apart within 0.3·ATR of each other; first close above the
    highest high between them, within 30 candles of the second. Stop: the lower pivot.
*Volume track:*
23. POC_BOUNCE — low within 0.1·ATR of the previous day's POC (not more than 0.5·ATR below), close above it, bullish.
    Stop: its low.
24. VAL_BOUNCE — the same at the previous day's value-area low (shorts: value-area high).
25. VA_REENTRY (80 % rule) — the forex day opened below the previous value-area low; the first close back above it
    between 02:00 and 12:00 New York. Stop: lowest low since the day's open.
26. VOL_BO — DONCH_BO with tick volume ≥ 2 × its previous 20-candle average. Stop: lowest low of 5.
27. VOL_CLIMAX — tick volume ≥ 3 × average, lower wick ≥ 50 % of the range, close in the upper half, low = lowest of
    20. Stop: its low.

**Confluences (true at the signal candle, long view).** F1 higher-timeframe trend up; F2 close > EMA 50; F3 EMA 9 >
EMA 50; F4 close > EMA 200; F5 RSI ≤ 40 on one of the last 3 candles; F6 RSI ≥ 50; F7 MACD histogram rising; F8 a
support (F18's list or a 00 / 50 round number) within 0.5·ATR below the low, or touched in the last 3 candles; F9 low
touched the lower band in the last 3 candles; F10 bullish candle closing in the top 40 % of its range; F11 02:00–12:00
New York; F12 an RSI_DIV signal in the last 10 candles; F13 inside a live bullish FVG or order block (triggers 16 / 17
definitions); F14 ADX ≥ 25; F15 ADX < 20; F16 a SWEEP in the last 10 candles. *Volume track only:* F17 tick volume ≥
1.5 × its 20-candle average.

**Exits.** X1 1.5R, X2 2R, X3 3R — each with a 24-candle time stop; X4 trailing: the first close below the lowest low
of the previous 10 candles (maximum 100 candles).

**Combinations.** Price track: each of triggers 1–22 × (no confluence, any one of F1–F16, any two) × 4 exits. Volume
track: triggers 23–27 × (none, one or two of F1–F17) × 4 exits, and triggers 1–22 × F17 × (none or one of F1–F16) ×
4 exits.

**Combined models** (per timeframe, price track, all trigger events pooled, exit X2):
* *Confluence count* — trade an event only when at least k of F1–F16 agree; k ∈ {4, …, 10}, chosen as the highest
  design t with at least the minimum trades.
* *Ridge score* — linear ridge regression (features standardised on design; α = 100) of the net R on F1–F16, RSI / 100,
  MACD histogram / ATR, (close − EMA 50) / ATR, (close − EMA 200) / ATR, ADX / 100, %B, ATR / its 100-candle average,
  stop / ATR, sine and cosine of the New York hour, and the trigger (one-hot). Trade an event when its score is at or
  above the 90th percentile of the design period's out-of-fold scores (5 consecutive blocks). Model fitted on design
  only and never refitted.

**Stage 1 — design.** Minimum trades: 5 m 300, 15 m 200, 1 h 100, 4 h 50. Among combinations with at least that many
design trades and a mean R > 0, the 50 with the highest design t (against zero) per timeframe and track go on.

**Stage 2 — check.** At least the minimum trades; mean R > 0; t against zero ≥ 2.0; design + check mean R ≥ 0 at
stress cost; t against random entries ≥ 2.0 (random candles where the same confluences hold, same period, session and
side, with stops in ATR units and exits drawn from the combination's trades, 20 per trade; for the models, random
picks of the same number of events from all pooled events). Models need the same.

**Stage 3 — holdout, once.** At most the 10 stage-2 survivors with the highest check t, plus any model that passed
stage 2: mean R > 0, t ≥ 2.6, stress mean R ≥ 0, mean R > 0 in at least 60 % of the holdout's years.

**Decision.** SIGNAL = passes all three stages; it is then built into a GBPUSD script with its lot against the $60
balance. Everything else is reported (including how many of the stage-1 best stayed positive in check — a luck
gauge) and stays out of the scripts. Nothing is re-tuned after the holdout.
