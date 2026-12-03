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
