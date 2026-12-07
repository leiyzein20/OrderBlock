# XAUUSD Sniper Rulebook SN1 — sweep → reclaim → BOS → higher low → trigger

Version SN1, 7 December 2026. Built for: Pepperstone MT5 **Razor** account, TradingView **Essential** (5 indicators,
10,000 candles), Philippine time (PHT), minimum 0.01 lot, **maximum risk 1 % per trade**, balance an input (today
**$60**).

Everything marked **TESTED** was backtested with rules written down and committed *before* any result was computed
(`research/prereg_v4.md`, Addenda O and P). Full tables: `research/reports/sp2_retest.md` (706 result rows).
Everything marked **NOT TESTED** is a display or safety rule; it is labelled as such every time.

---

## 0. The honest summary (read this first)

1. **SP2 re-checked.** Your SP2 document's main model (SP2-A, 15 minutes) was coded again from its text alone and run
   on the same 21 years of gold. It came out at **+0.343 R a trade** (288 trades; SP2 said +0.375 R on 249) with
   SP2's cost, and **+0.313 R** at Razor cost, positive in all 6 four-year eras. So SP2's arithmetic holds up. That
   is *not* an independent test: SP2 picked its time window and filters by looking at these same years.
2. **What the frozen rules kept.** Each SP2 filter had to earn its place in two separate periods (2008–2016 and
   2017–Jan 2026). Only the **entry time window** (trigger between 18:00 and 08:00 New York = 07:00–21:00 PHT now)
   did. H4 agreement and the EMA stack became **labels** (shown on the signal, not required). The relative-volume
   filter was dropped (it lowered results in 2008–2016).
3. **The default model, SN-15** (15-minute chart, H1 trend, time window): **745 trades over 21 years, +0.182 R a
   trade after Razor costs** (95 % range +0.09 … +0.28), 47 % winners, about **3 signals a month**, worst drawdown
   15.7 R, longest losing run 9. Both test periods positive (+0.204 and +0.158 R). Random entries at the same hours
   averaged about 0 R (t = 3.6).
4. **On the 10 months SP2 never saw** (Feb–Dec 2026): SN-15 had 32 trades averaging +0.29 R, but the 95 % range
   (−0.15 … +0.73) includes zero — too few trades to confirm anything, and no sign of a collapse either.
5. **5 minutes and 1 minute.** 5 minutes averaged +0.065 R with a range that includes zero, and turned negative at
   $0.60 cost. **1 minute lost** (−0.11 R a trade, 6 trades a week, drawdown 878 R). No 1-minute signals.
6. **Your account.** Today's typical 15-minute stop is about **$39–44 per 0.01 lot** (0.01 lot = 1 ounce). 1 % of
   $60 is $0.60. **Every signal prints SKIP at $60.** At 1 % risk the median signal needs about **$3,900–4,400**.
   Use the signals for paper trading or a demo until the balance fits; never raise the risk or shrink the stop to
   make a trade fit (SP2 reported that a tighter stop did worse; not re-run here).
7. **"CLOSE NOW."** Nine early-exit rules were tested. **None beat simply holding to stop, 3 R or the day's end.**
   They become **warnings** that tell you the measured chance that the target is still hit (for example, "TP
   unlikely: 0 % of trades in this state reached 3 R"). The only forced close is the end of the gold day.
8. **What failed** is listed in §13: entering on the first green candle after a sweep, entering on the BOS candle,
   every indicator used alone (EMA cross, RSI, MACD, Bollinger, volume spike, VWAP), RSI/MACD/VWAP/volume-profile/
   ADX filters, New York-session entries, and every timeframe below 15 minutes.

Nothing here is a promise. A positive past average can stop working; the outside check (2026) is small.

---

## 1. Rule index

| Range | Topic | Section |
|---|---|---|
| SN1-001 … 009 | The setup on one page | §2 |
| SN1-010 … 019 | Structure per timeframe | §3 |
| SN1-020 … 029 | Pullback types | §4 |
| SN1-030 … 039 | Liquidity, Trap A and Trap B | §5 |
| SN1-040 … 049 | Entry sequence | §6 |
| SN1-050 … 059 | Stop, target, management | §7 |
| SN1-060 … 069 | Warnings, TP probability, CLOSE NOW | §8 |
| SN1-070 … 079 | Confluence modules: gate / label / ignore | §9 |
| SN1-080 … 089 | Sessions and time (PHT) | §10 |
| SN1-090 … 099 | Risk sizing and SKIP | §11 |
| SN1-100 … 109 | State machine and removal | §12 |
| — | What failed | §13 |
| — | Test results | §14 |
| SN1-110 … 119 | Drawings (NOT TESTED) | §15 |
| SN1-120 … 139 | Pine Script v6 specification | §16 |
| SN1-140 … 149 | Checklists and forward test | §17 |

Status words: **GATE** (required, passed the frozen rule), **LABEL** (shown, not required), **IGNORE** (tested, not
used), **FAILED** (tested, lost or no better than random), **NOT TESTED** (display / safety only).

---

## 2. The setup on one page (long side; short side is the exact mirror)

```
H1 trend up (closed H1 candle: EMA20 > EMA50 and close > EMA50)
   │
   ▼
1. SWEEP      price trades below a confirmed 15m swing low (a "pool") that is ≤ 32 candles old
   │          — and a confirmed swing high (LH) exists above the close
   ▼
2. RECLAIM    a candle CLOSES back above the swept level within 2 candles (the sweep candle counts)
   │          (2 closes in a row below level − 0.3 ATR → deleted: it is a breakdown, not a sweep)
   ▼
3. BOS        a candle CLOSES above LH within 16 candles of the sweep
   ▼
4. HIGHER LOW a new swing low is confirmed after the BOS, above the sweep low X
   ▼
5. TRIGGER    a candle CLOSES above the highest high since the BOS (within 24 candles of the BOS)
   │
   ├── trigger candle opened 18:00–08:00 New York (07:00–21:00 PHT Nov–Mar, 06:00–20:00 Apr–Oct)?  GATE
   ├── no trade already open on this side?
   ├── 0.01 lot ≤ 1 % of balance?  else SKIP
   ▼
ENTRY at the trigger close · STOP = X − 0.25·ATR(at sweep) · TARGET = entry + 3R · EXIT at the gold day's end
```

| ID | Rule | Status |
|---|---|---|
| SN1-001 | Trade only in the H1 trend (G1). Longs when H1 is bull, shorts when bear, nothing when neutral. | TESTED (SP2 core; every tested model uses it) |
| SN1-002 | Signals only on the 15-minute chart (SN-15). 5-minute signals are a practice mode (SN-5, §14). No 1-minute signals. | TESTED |
| SN1-003 | The five steps above, in order, each on a **closed** candle. | TESTED |
| SN1-004 | Entry = trigger candle's close (E3). | TESTED (best entry on every timeframe, §6) |
| SN1-005 | The trigger candle must open 18:00–08:00 New York (G6). | TESTED — GATE |
| SN1-006 | Stop = sweep low X − 0.25 × ATR(14) measured at the sweep. Target = 3R. Time exit = the gold day's last candle (17:00 New York close). | TESTED |
| SN1-007 | One trade at a time per side. | TESTED |
| SN1-008 | Labels on every signal: H4 agrees, D1 agrees, A+ (no second sweep), clean pullback, EMA stack, not choppy, sweep below lower Bollinger band — with their measured effect (§9). | TESTED — LABELS |
| SN1-009 | Conservative mode (optional): show only signals where **H4 agrees and EMA 9 > 21 > 50 at the BOS** (= SP2-A without its volume filter). Fewer trades (about 1 a month). | TESTED (numbers in §14.2) |

---

## 3. Structure per timeframe (SN1-010 … 019)

**Swing points.** A swing high at candle p: its high is above each of the k highs before it and at least each of the
k highs after it. It is known only k candles later (at the close of candle p + k). Swing lows are the mirror. A
swing low that has not been traded through is a **pool** (resting sell stops).

**Trend state of a higher timeframe** (built from the chart's own candles, in New York time): bull = that
timeframe's last *closed* candle closed above its EMA50 and its EMA20 is above its EMA50; bear = the mirror; anything
else = neutral. H1 candles start on the hour, H4 candles at 18:00, 22:00, 02:00, 06:00, 10:00, 14:00 New York, the D1
candle at 18:00 New York (the gold day).

| ID | Timeframe | Role | Swing k | Status and evidence |
|---|---|---|---|---|
| SN1-010 | D1 | Label "D1 agrees" at the trigger; previous-day high/low drawn | — | LABEL. SN-15 trades with D1 agreeing: +0.266 / +0.256 R (design / check) vs +0.122 / +0.062 without. |
| SN1-011 | H4 | Label "H4 agrees" at the BOS | — | LABEL. With: +0.281 / +0.231 R; without: −0.036 / +0.018 R. Strongest single label, but failed the gate rule (added only +0.04 R in 2008–2016). |
| SN1-012 | 3H, 2H | Not used | — | IGNORE. Tested as the bias timeframe instead of H1: no gain by the rule. |
| SN1-013 | H1 | Bias (required) | — | GATE (SP2 core). |
| SN1-014 | 15m | Setup and entry | 2 | Main timeframe: +0.182 R, both periods positive. |
| SN1-015 | 5m | Practice only (labelled "SN-5 practice") | 3 | +0.065 R, range −0.01 … +0.14, negative at $0.60 cost. |
| SN1-016 | 1m | No signals | 3 | FAILED: −0.110 R, 2 of 6 eras positive. |
| SN1-017 | — | **BOS** = a candle *close* above the LH that existed at the sweep. A wick through it is not a BOS. | | TESTED (as part of the setup) |
| SN1-018 | — | **Opposite CHoCH** (for an open long) = a close below the first swing low confirmed after entry. A warning, not an exit (§8). | | TESTED — warning |
| SN1-019 | — | Higher-timeframe values are used only after their candle has closed (no repainting). | | Required for the backtest to match |

Profiles (tested values, change nothing): **15m**: pivot k 2, pool age 32 candles, reclaim within 2, BOS within 16
of the sweep, higher low + trigger within 24 of the BOS, pullback look-back 32. **5m**: 3, 48, 3, 24, 48, 48.

---

## 4. Pullback types (SN1-020 … 029)

Measured at the sweep. P0 = highest high of the 32 candles before the sweep (15m).
* **depth** = (P0 − sweep low) ÷ ATR. **speed** = (P0 − sweep-candle low) ÷ ATR ÷ candles since P0.
* **overlap** = average share of each candle's range that overlaps the previous candle (0 = clean, 1 = choppy).
* Cut-offs fixed on 2008–2016 setups (15m): **fast** = speed ≥ 0.348 ATR a candle, **slow** = ≤ 0.204,
  **choppy** = overlap ≥ 0.652. A **liquidity pullback** is every setup here (it swept a pool and reclaimed it).

E3 entries (H1 trend only, 3R, Razor), mean R in 2008–2016 / 2017–2026:

| Type | 15m | 5m | 1m |
|---|---|---|---|
| fast | +0.035 / +0.116 | +0.117 / +0.115 | −0.165 / −0.066 |
| medium | +0.068 / +0.101 | +0.022 / −0.025 | −0.149 / −0.154 |
| slow | +0.222 / +0.045 | +0.034 / +0.029 | −0.066 / −0.173 |
| choppy | −0.067 / +0.051 | +0.008 / +0.077 | −0.147 / −0.142 |
| all | +0.122 / +0.083 | +0.050 / +0.035 | −0.118 / −0.141 |

| ID | Rule | Status |
|---|---|---|
| SN1-020 | Show the pullback type (fast / medium / slow / choppy) on the signal. No type blocks a trade on 15m or 5m: none was negative in both periods. | TESTED — info only |
| SN1-021 | "Clean pullback" label (overlap below the choppy cut-off). SN-15: with +0.299 / +0.184 R, without +0.006 / +0.118 R. | TESTED — LABEL |
| SN1-022 | **Breakdown ≠ pullback.** Two closes in a row below the swept level − 0.3 ATR delete the setup. 56 % of these (15m) went on another 2 ATR down the same day; buying them on the first green candle averaged −1.1 R. | TESTED |
| SN1-023 | Do not buy a pullback before it has swept liquidity and reclaimed it. Every "early" entry lost or broke even (§6). | TESTED |

---

## 5. Liquidity, Trap A and Trap B (SN1-030 … 039)

**Pools** = confirmed swing lows (for longs) not yet traded through, at most 32 candles old (15m). When price trades
through several on one candle, the lowest one is "the swept level". A pool can be swept only once.

**Trap A — "they come back for the first buyers' stops"** (a second sweep below the first sweep low before the BOS).
**Trap B — post-sweep consolidation** (≥ 4 candles in a row inside 1 ATR after the reclaim) and **HL reset** (the
higher low breaks but price stays above X).

How often, per timeframe (all setups, 2004 → Jan 2026):

| | 15m | 5m | 1m |
|---|---|---|---|
| Reclaimed setups | 13,082 | 27,418 | 119,467 |
| Trap A: second sweep before the BOS | **65 %** | 69 % | 68 % |
| Setups that reach a BOS | 4,180 | 7,926 | 36,471 |
| Trap B: consolidation after the reclaim | 33 % | 34 % | 34 % |
| HL broken and reset (share of BOS setups) | 37 % | 42 % | 45 % |
| Stopped trades whose 2R target was reached later the same day — E0 / E1 / E3 | 37 % / 21 % / **9 %** | 51 % / 33 % / 15 % | 69 % / 52 % / 38 % |

What the traps cost (mean R, 2008–2016 / 2017–2026):

| | 15m | 5m | 1m |
|---|---|---|---|
| E1 (BOS-close entry) on setups whose HL later reset | −0.145 / −0.233 | −0.229 / −0.309 | −0.378 / −0.432 |
| E3 (trigger entry) on the same setups | +0.158 / −0.140 | +0.014 / +0.006 | −0.173 / −0.079 |
| E3 (SP2-A gates), with a second sweep | +0.226 / −0.109 | +0.190 / +0.164 | −0.095 / −0.106 |
| E3 (SP2-A gates), no second sweep (A+) | +0.349 / +0.511 | +0.135 / +0.100 | −0.106 / −0.090 |

| ID | Rule | Status |
|---|---|---|
| SN1-030 | Wait for the full sequence. Early entries are where the Trap A stop-runs land: 37 % of stopped E0 trades on 15m would have reached 2R later that day, against 9 % for E3. | TESTED |
| SN1-031 | A new low after the reclaim (Trap A) moves X down; the setup continues. The signal then shows "2nd sweep" instead of "A+". | TESTED — LABEL ("A+": SN-15 with +0.237 / +0.221 R, without +0.141 / +0.045 R) |
| SN1-032 | HL broken with close ≥ X (Trap B reset): go back to waiting for a new higher low. Close < X: delete the setup. | TESTED |
| SN1-033 | Consolidation after the reclaim needs no special rule: E3 waits through it (E3 on those setups: +0.087 / +0.126 R on 15m). | TESTED |
| SN1-034 | "External liquidity" (the pool sits at the prior-day low, the Asia low or a $10 round number) is **not** better: A15 change −0.05 / −0.05 R. | TESTED — IGNORE |

---

## 6. Entry sequence compared with earlier entries (SN1-040 … 049)

| Entry | Definition | 15m | 5m | 1m |
|---|---|---|---|---|
| E0 | First bullish candle after the sweep that closes above the previous high and above the level, before any BOS; stop below the lowest low since the sweep | **−0.019** R (8,374 trades, 1/6 eras) | −0.073 | −0.209 |
| E1 | The BOS candle's close | +0.026 (3,897, 4/6) | +0.010 | −0.111 |
| E3 | Trigger after the higher low (this rulebook) | **+0.113** (1,183, 6/6) | +0.043 | −0.051 |

All setups, H1 trend only, 2R, SP2's 1 basis-point cost (Addendum O compares with SP2 on its own cost). With SP2-A's filters (3R, Razor cost): 15m E0 +0.016, E1 +0.081, **E3 +0.313**; 5m E0
−0.140, E1 +0.056, E3 +0.121; 1m E0 −0.480, E1 −0.211, E3 −0.102.

| ID | Rule | Status |
|---|---|---|
| SN1-040 | Enter only at E3 (the trigger close). Waiting cuts trades by about 85 % against E0 and is the only entry positive in all six eras. | TESTED |
| SN1-041 | A single green candle after a sweep is never an entry (E0). | TESTED — FAILED as an entry |
| SN1-042 | The BOS candle itself is not an entry (E1): about zero on average, and it takes the HL-reset losses of §5. | TESTED — FAILED |
| SN1-043 | Enter at the close (market order). No limit orders below the swept level: 12 versions were tested in Addendum H (5m, Dec 2023 → Dec 2026) and all lost (−0.18 … −0.51 R). | TESTED (earlier study) |

---

## 7. Stop, target and management (SN1-050 … 059)

| ID | Rule | Status and evidence (SN-15 unless stated) |
|---|---|---|
| SN1-050 | Stop = X − 0.25·ATR(at sweep). Never move it closer. | TESTED. Median stop = 5.0 ATR ≈ **$44 at today's 15m ATR ($8.77)**. |
| SN1-051 | Target = 3R. | TESTED. 2R +0.156, **3R +0.182**, 4R +0.201, no target +0.208. 3R is SP2's value and was kept (targets were not a decision row; the differences are small). |
| SN1-052 | Time exit: close at the gold day's last candle (17:00 New York = **06:00 PHT** now, 05:00 Apr–Oct). No overnight or weekend holds, so no swap. | TESTED. Exits: 50 % day end, 40 % stop, 10 % target. |
| SN1-053 | Breakeven after +1.5R: optional, off. | TESTED: +0.179 vs +0.182 holding (no gain). |
| SN1-054 | "Sleep close" at 12:00 New York (01:00 PHT): optional, off. | TESTED: +0.177 vs +0.182 (close to the same; use it if you need to sleep). |
| SN1-055 | Half off at 1R, exit on liquidity revisit, exit on opposite CHoCH, exit after 8 hours, exit at 10:00 New York (SP2 §12): **not used**. | TESTED on SP2-A (SP2's 1 bp cost): all lower (+0.18 … +0.29 vs +0.34 holding). |

---

## 8. Warnings, TP probability and CLOSE NOW (SN1-060 … 069)

You asked to be warned when the target will not be hit. Each rule below was tested as an automatic exit and none
raised the average by the frozen rule (+0.02R in both periods on 15m, not lower on 5m). So they are **warnings**: the
indicator shows how often the target was still reached after the warning fired, and what holding vs closing
averaged.

SN-15 trades, 2004 → Jan 2026:

| ID | Warning | Fires on | Still hit 3R after it | Final R if held | R if closed at the warning |
|---|---|---|---|---|---|
| SN1-060 | **W-TIME "TP unlikely today"**: 16:00 New York (05:00 PHT) and target > 1R away | 46 % of trades | **0 %** | +0.53 | +0.52 |
| SN1-061 | W-NOON: 12:00 New York (01:00 PHT) | 56 % | 3 % | +0.57 | +0.56 |
| SN1-062 | W-HL: a close below the higher low | 32 % | 3 % | −0.61 | −0.68 |
| SN1-063 | W-LIQ: price back within 0.25R of the sweep low | 42 % | 5 % | −0.57 | −0.69 |
| SN1-064 | W-CHOCH: close below the first swing low after entry | 53 % | 6 % | −0.15 | −0.36 |
| SN1-065 | W-RSI: RSI(14) closes below 40 | 44 % | 3 % | −0.39 | −0.51 |
| SN1-066 | W-STALL: no new high for 8 candles | 85 % | 9 % | +0.23 | +0.10 |
| SN1-067 | W-GAVE: reached +1R, then closed ≤ entry + 0.2R | 18 % | 5 % | −0.12 | −0.03 |
| SN1-068 | W-H1: the H1 trend turns off | 2 % | 0 % | −0.84 | −0.75 (only 18 trades) |

How to read it: after W-HL fires, the target was reached only 3 % of the time — but **closing there averaged worse
(−0.68 R) than letting the stop or the day's end decide (−0.61 R)**. A warning tells you the target is unlikely; it
does not tell you that closing saves money.

**SN1-069 TP-probability table.** Share of trades that still reached 3R before the day's end, from each state (15m,
all H1-trend setups; only cells with ≥ 30 trades in both periods and within 10 points of each other are shown):

| R still to go \ hours left | ≤ 1 h | 1–3 h | 3–6 h | > 6 h |
|---|---|---|---|---|
| ≤ 1R | not enough data | not enough data | not enough data | **63 %** |
| 1–2R | **0 %** | **2 %** | **8 %** | **26 %** |
| > 2R | **0 %** | **0 %** | **1 %** | **8 %** |

(5m: ≤ 1R with 3–6 h left 33 %, > 6 h 70 %; 1–2R: 0 / 1 / 8 / 39 %; > 2R: 0 / 0 / 1 / 14 %.)

**CLOSE NOW** is printed only at the day's end (SN1-052), at the stop, or at the target. Everything else is a
warning with the numbers above.

---

## 9. Confluence modules: gate, label or ignore (SN1-070 … 079)

Decision rule (frozen): **gate** = adding it raises the average by ≥ +0.05 R in *both* periods on 15m, keeps ≥ 40 %
of trades, and is not worse by > 0.05 R on 5m; **label** = raises both periods but fails another condition;
**ignore** = otherwise. Each was added to SP2-A as one extra filter; SP2's own filters were removed one at a time.

| ID | Module | What was tested | Change (2008–16 / 2017–26) | Decision |
|---|---|---|---|---|
| SN1-070 | Time window (G6) | trigger 18:00–08:00 New York | +0.14 / +0.14 | **GATE** |
| SN1-071 | H4 trend (G2) | H4 agrees at the BOS | +0.04 / +0.12 | LABEL |
| | EMA stack (G4) | EMA 9 > 21 > 50 at the BOS | +0.03 / +0.05 | LABEL |
| | EMA | EMA21 held / EMA50 held during the pullback; stack at the trigger | +0.02 / −0.19; +0.00 / −0.15; 0 / 0 | IGNORE |
| | EMA cross alone | 9/21 cross as a signal | −0.153 R; 44 % of crosses reversed within 10 candles | FAILED |
| SN1-072 | RSI | < 30 at the sweep; bullish divergence; ≥ 50 at the trigger | no trades kept; −0.26 / −0.09; 0 / 0 | IGNORE |
| SN1-073 | MACD | histogram > 0 at the trigger | −0.06 / +0.05 | IGNORE |
| SN1-074 | Bollinger | sweep below the lower band | +0.04 / +0.05 | LABEL (weak: no difference on SN-15 trades) |
| | Bollinger | squeeze at the BOS | −0.05 / +0.02 | IGNORE |
| SN1-075 | Volume (tick) | relative volume ≥ 0.7 at the sweep (G3) | −0.03 / +0.04 | IGNORE (dropped) |
| | Volume | sweep candle ≥ 1.5× its 20-candle mean; RV ≥ 1 at the trigger | −0.08 / +0.06; −0.03 / +0.02 | IGNORE |
| SN1-076 | Volume profile | sweep at/below prior-day VAL; trigger above prior-day POC | −1.05 / +0.38 (4 % kept); 0 / 0 | IGNORE |
| SN1-077 | VWAP | sweep candle closes above VWAP; trigger above VWAP | −0.22 / −0.22; 0 / 0 | IGNORE |
| SN1-078 | Trend strength / chop | ADX ≥ 20; Choppiness ≤ 61.8 | −0.16 / −0.12; +0.03 / +0.08 | ADX IGNORE; CHOP LABEL (weak: no difference on SN-15 trades) |
| | Daily trend | D1 agrees | +0.06 / +0.12 | LABEL (failed on 5m) |
| | A+ | no second sweep | +0.04 / +0.20 | LABEL |
| | Clean pullback | overlap below the choppy cut-off | +0.00 / +0.04 | LABEL |
| SN1-079 | Standalone modules | EMA cross, "real" cross, RSI up 30/40/above 70, MACD turn, Bollinger re-entry, squeeze breakout, volume spike, VWAP bounce — each as its own signal | **all negative**: −0.10 … −0.18 R (15m), −0.23 … −0.33 R (5m) | FAILED |

Labels measured on SN-15's own trades (with / without, 2008–16 and 2017–26):

| Label | Share | With | Without |
|---|---|---|---|
| H4 agrees | 70 % | +0.281 / +0.231 | −0.036 / +0.018 |
| D1 agrees | 54 % | +0.266 / +0.256 | +0.122 / +0.062 |
| A+ (no second sweep) | 67 % | +0.237 / +0.221 | +0.141 / +0.045 |
| Clean pullback | 66 % | +0.299 / +0.184 | +0.006 / +0.118 |
| EMA 9 > 21 > 50 at the BOS | 70 % | +0.257 / +0.153 | +0.083 / +0.171 |
| Not choppy (CHOP ≤ 61.8) | 81 % | +0.202 / +0.156 | +0.213 / +0.167 |
| Sweep below lower Bollinger band | 33 % | +0.228 / +0.150 | +0.194 / +0.162 |

The label combinations (for example "H4 + D1 + A+") were **not** tested as their own models; with ~100 trades each
they would be too small to judge. Treat more ticks as "more like the better half of past trades", not as a grade with
a known result.

---

## 10. Sessions and time in Philippine time (SN1-080 … 089)

The Philippines has no daylight saving; New York and London do. **Now (until Sunday 14 March 2027)** the "winter"
column applies; from 14 March to 7 November 2027 every New York-based time is one hour earlier in PHT.

| Event | New York | PHT Nov–Mar (now) | PHT Mar–Nov |
|---|---|---|---|
| Gold day opens (setups reset) | 18:00 | 07:00 | 06:00 |
| **Entry window** (SN1-005) | 18:00–08:00 | **07:00–21:00** | 06:00–20:00 |
| Sleep close (optional) | 12:00 | 01:00 | 00:00 |
| W-TIME "TP unlikely today" | 16:00 | 05:00 | 04:00 |
| Last 15m candle / day-end exit | 16:45–17:00 | 05:45–06:00 | 04:45–05:00 |
| Daily break (no trading, wide spreads) | 17:00–18:00 | 06:00–07:00 | 05:00–06:00 |

Your sessions (PHT, Nov–Mar): Asia 08:00–17:00 · Asia/London overlap 16:00–17:00 · London 16:00–01:00 ·
London/New York overlap 21:00–01:00 · New York 21:00–06:00. **The entry window covers Asia and London until the New
York open; no new entries during the London/New York overlap or New York.** Open trades may run into New York until
the day's end.

Results by the session of the trigger (15m, SP2-A filters without the window; SP2's 1 bp cost):

| Trigger session (New York) | PHT Nov–Mar | Trades | Mean R | 95 % range |
|---|---|---|---|---|
| Asia 18:00–02:00 | 07:00–15:00 | 114 | +0.315 | +0.04 … +0.59 |
| London 02:00–08:00 | 15:00–21:00 | 174 | +0.361 | +0.17 … +0.56 |
| New York morning 08:00–12:00 | 21:00–01:00 | 112 | −0.020 | −0.13 … +0.09 |
| New York afternoon 12:00–17:00 | 01:00–06:00 | 68 | −0.062 | −0.14 … +0.02 |

| ID | Rule | Status |
|---|---|---|
| SN1-080 | Use New York time inside the indicator (`"America/New_York"`), show PHT on screen. | Required |
| SN1-081 | Entry window 18:00–08:00 New York (G6). | TESTED — GATE. Caution: SP2 chose this window on the same years; the outside check (2026) is small. |
| SN1-082 | News: an optional manual block (no new entries from 15 minutes before to 30 minutes after a release you enter). | NOT TESTED as a block. Exiting before US news was tested on 43 trades (2023–Jan 2026): exit +0.26 R vs hold +0.37 R — too few to decide. |
| SN1-083 | Friday: the day-end exit closes everything before the weekend (Saturday 06:00 PHT now). | TESTED (part of the day-end exit) |

---

## 11. Risk sizing and SKIP (SN1-090 … 099)

0.01 lot of XAUUSD = 1 ounce, so **each $1 of stop distance = $1 of risk per 0.01 lot.** Razor cost ≈ $0.30 an ounce
per round trip (raw spread about $0.23 plus $3.50 per lot per side commission = $0.07 an ounce; see
[Pepperstone gold on Razor](https://pepperstone.com/en/go/trade-gold-on-razor) and
[Pepperstone spreads, swaps and commissions](https://pepperstone.com/en-gb/trading/spreads-swaps-commissions/)).

```
risk $          = balance × risk %                       ($60 × 1 % = $0.60)
risk per 0.01   = stop distance $ + 0.30
lots            = floor( risk $ ÷ risk per 0.01 ) × 0.01
if lots < 0.01  → SKIP, and show: "needs balance ≥ 100 × (stop $ + 0.30)" at 1 %
```

| ID | Rule | Status |
|---|---|---|
| SN1-090 | Balance is an input (default **60**). Risk % input default **1**, maximum allowed 1. | — |
| SN1-091 | If 0.01 lot risks more than 1 %, the signal prints **SKIP** (grey), with the stop in $ and the balance it needs. No BUY / SELL arrow. | — |
| SN1-092 | Never shrink the stop or raise the risk to make a trade fit. | SP2's own test (a tighter stop did worse); not re-run here |
| SN1-093 | Optional "paper" switch (on by default while SKIP): draw skipped signals in grey with entry, stop, target and result in R, so you can forward-test without money. | NOT TESTED (display) |
| SN1-094 | Daily loss limit −2R, weekly −4R (blocks new arrows). | NOT TESTED (safety) |

Stops of real signals and which balances fit 0.01 lot at 1 %:

| Signals | Stop $ (10th / median / 90th percentile) | Balance for the median stop | Fit at $60 | $1,000 | $2,000 | $5,000 |
|---|---|---|---|---|---|---|
| SN-15, Kaggle 2024 → Jan 2026 (66) | 6.9 / 14.7 / 33.6 | $1,501 | 0 % | 15 % | 70 % | 95 % |
| **SN-15, Feb → Dec 2026 (32)** | **27.6 / 39.1 / 71.6** | **$3,941** | **0 %** | 0 % | 0 % | 69 % |
| Conservative mode, Feb → Dec 2026 (15) | 33.7 / 48.0 / 92.9 | $4,831 | 0 % | 0 % | 0 % | 53 % |
| SN-5 practice, Feb → Dec 2026 (92) | 16.7 / 25.3 / 44.5 | $2,557 | 0 % | 0 % | 22 % | 93 % |

At $60, **0 % of signals fit** in any period. A 15m stop would have to be $0.30 or less, which never happens.

What this means in account terms (if it fits one day): at 1 % risk, the 21-year SN-15 average of +0.18 R a trade
and about 3 trades a month correspond to roughly +0.5 % of the balance a month, with past drawdowns up to about
−16 % (15.7 R) and runs of 9 losses. Past averages are not a forecast.

---

## 12. State machine and removal rules (SN1-100 … 109)

One machine per side. The short side runs the same code on mirrored prices (every price × −1, H1 bear instead of
bull), so both sides follow identical rules. 15m values shown.

```
IDLE
 └─ H1 bull, a pool (confirmed swing low ≤ 32 candles old) traded through, and a confirmed swing high above
    the close ─────────────────────────────────────────────────────────────────────► SWEPT
       record L = swept level (lowest pool hit on that candle), X = low, LH = last swing high, ATR, sweep bar
SWEPT
 ├─ close > L (within 2 candles; the sweep candle counts) ───────────────────────► RECLAIMED (+ BOS test now)
 ├─ 2 closes in a row < L − 0.3·ATR ──────────────────────────────────────────────► DELETE "breakdown"
 └─ no reclaim after 2 candles ───────────────────────────────────────────────────► DELETE "no reclaim"
RECLAIMED   (a new low moves X down and marks "2nd sweep")
 ├─ close > LH within 16 candles of the sweep ───────► BOS (record H4 and EMA-stack labels, HH = high)
 ├─ 2 closes in a row < L − 0.3·ATR ──────────────────────────────────────────────► DELETE "breakdown"
 └─ 16 candles passed ────────────────────────────────────────────────────────────► DELETE "no BOS"
BOS / HL_FORMED
 ├─ close < X ────────────────────────────────────────────────────────────────────► DELETE "failed"
 ├─ more than 24 candles since the BOS ───────────────────────────────────────────► DELETE "expired"
 ├─ HL_FORMED: low < HL (close ≥ X) ──────────────────────────────────────────────► back to BOS "HL reset"
 ├─ HL_FORMED: close > HH of earlier candles, from the candle after the HL is confirmed ──► TRIGGER
 └─ BOS: a swing low confirmed now, pivot after the BOS candle, above X ──────────► HL_FORMED
    then HH = max(HH, high)
TRIGGER (the setup always returns to IDLE)
 ├─ window OK, no open trade this side, 0.01 lot ≤ 1 % ────────────────► BUY  (entry, stop, 3R target drawn)
 ├─ window OK, no open trade, risk too big ─────────────────────────────► SKIP (grey; paper trade if on)
 └─ outside the window, or a trade already open ────────────────────────► END, no signal ("time" / "busy")
TRADE: stop first (low ≤ stop) → target (high ≥ target) → day's last candle → CLOSE NOW "day end"
```

| ID | Rule |
|---|---|
| SN1-100 | Order inside one candle: (1) new gold day → delete unfinished setups; (2) confirm new swing points; (3) drop pools older than 32 candles, consume every pool traded through; (4) start a setup; (5) SWEPT / RECLAIMED checks; (6) BOS / HL_FORMED checks in the order above. This is the order the backtest used. |
| SN1-101 | On DELETE, remove that setup's drawings on the same candle; optionally leave a small grey "×" with the reason for 3 candles. |
| SN1-102 | One live setup per side. Labels and the window never stop the machine; they only decide what is shown at the trigger. |
| SN1-103 | Pools are consumed whenever price trades through them, setup or not. |
| SN1-104 | Everything resets at 18:00 New York. No setup carries into the next gold day. |
| SN1-105 | The BUY / SELL / SKIP mark appears only at the trigger candle's close and never moves afterwards. |
| SN1-106 | A closed trade's drawing stays until the day's end with its result in R, then goes to the history table. |

---

## 13. What failed (tested and not used)

| What | Result (Razor cost unless marked 1 bp) | Where |
|---|---|---|
| Any signal on 1 minute | SN-1 −0.110 R (6,941 trades), SP2 rules −0.102 R; drawdown up to 878 R | §14 |
| 5 minutes as a real-money signal | +0.065 R, range includes zero; −0.012 R at $0.60 cost; 14-loss runs | §14 |
| E0: first strong candle after the sweep | −0.019 R (15m), −0.073 (5m), −0.209 (1m) at 1 bp; with SP2's filters at Razor +0.016 / −0.140 / −0.480; 37–69 % of its stop-outs reached 2R later | §6 |
| E1: entering at the BOS close | about 0 R on 15m and 5m, −0.111 R on 1m (1 bp); worst on HL resets | §6 |
| Buying breakdowns | −1.1 R on average; 56 % continued 2 ATR lower | §4 |
| Entries in the New York session | −0.020 R (morning), −0.062 R (afternoon), 1 bp | §10 |
| Relative-volume filter (SP2's G3) | lowered 2008–2016 by 0.03 R | §9 |
| H4 and EMA stack as required filters | did not add +0.05 R in both periods (kept as labels) | §9 |
| RSI (< 30, divergence, ≥ 50), MACD, Bollinger squeeze, volume spike, RV ≥ 1, volume profile VAL/POC, VWAP, ADX, EMA21/50 hold, external liquidity | no gain in both periods, several clearly worse (ADX −0.16 / −0.12, VWAP −0.22 / −0.22) | §9 |
| Every indicator alone as a signal (8 modules) | all negative: −0.10 … −0.33 R | §9 |
| H2 or H3 as the trend timeframe instead of H1; D1 instead of H4 | no gain by the rule | §3 |
| Automatic early exits (CHoCH, HL break, liquidity revisit, RSI < 40, stall, gave back, H1 flip, time, news) | none raised the average in both periods; CHoCH exit −0.07 / −0.22, stall exit −0.13 / −0.23 | §8 |
| SP2's management (half at 1R, exit at 10:00, after 8 hours, CHoCH, liquidity revisit) | all lower than holding (1 bp) | §7 |
| A $60 account at 1 % | 0 % of signals fit | §11 |

---

## 14. Test results (all after costs, stop counted first)

Method: Kaggle XAUUSD 15m / 5m / 1m with tick volume, June 2004 → 30 Jan 2026 (the dataset SP2 used, very
probably); Twelve Data 5m to 4 Dec 2026 (15m built from it) for the months after. Long and short. One trade at a
time per side. Fills exactly at stop / target (no slippage — real stops can fill worse, mostly around news). Costs
$0.30 an ounce unless stated. Random baselines: for every real trade, 20 random candles from the same year and side
with the same stop size in ATR, target and day-end exit. 706 result rows in total; decisions needed both periods.

### 14.1 Default models

| Model | Trades | Win | Mean R | 95 % range | PF | Worst DD | Losing run | Trades / week | Median stop now | Eras > 0 |
|---|---|---|---|---|---|---|---|---|---|---|
| **SN-15** | 745 | 47 % | **+0.182** | +0.09 … +0.28 | 1.39 | 15.7 R | 9 | 0.66 | $43.8 | 6/6 |
| SN-5 (practice) | 1,778 | 37 % | +0.065 | −0.01 … +0.14 | 1.10 | 47.2 R | 14 | 1.57 | $28.9 | 5/6 |
| SN-1 (not used) | 6,941 | 28 % | −0.110 | −0.15 … −0.07 | 0.87 | 877.8 R | 21 | 6.12 | — | 2/6 |

| Model | 2008–2016 | 2017–Jan 2026 | Cost 1 bp | Cost $0.15 | Cost $0.60 | t vs random (H1 trend) | t vs random (same hours) |
|---|---|---|---|---|---|---|---|
| SN-15 | +0.204 (317) | +0.158 (339) | +0.213 | +0.208 | +0.128 | 3.76 | 3.63 |
| SN-5 | +0.091 (769) | +0.068 (834) | +0.109 | +0.103 | −0.012 | 2.19 | 1.88 |
| SN-1 | −0.086 | −0.151 | −0.022 | −0.026 | −0.276 | −0.08 | −0.43 |

SN-15 by era: 2004–07 +0.191 · 2008–11 +0.238 · 2012–15 +0.084 · 2016–19 +0.210 · 2020–23 +0.131 · 2024–26 +0.277.
Longs +0.203 (420 trades), shorts +0.155 (325).

### 14.2 SP2-A and conservative mode (15m)

| Model | Trades | Win | Mean R | 95 % range | PF | Worst DD | Losing run | Trades / week | 2008–16 / 2017–26 |
|---|---|---|---|---|---|---|---|---|---|
| SP2-A as written (H4 + EMA + RV + window) | 288 | 50 % | +0.313 | +0.15 … +0.47 | 1.75 | 7.3 R | 6 | 0.25 | +0.310 / +0.296 |
| **Conservative mode** (H4 + EMA + window, no RV) | — | — | — | — | — | — | — | ≈ 0.3 | +0.336 (164) / +0.257 (156) |
| SP2-B 5m as written | 608 | 40 % | +0.121 | −0.00 … +0.24 | 1.20 | 20.9 R | 16 | 0.54 | +0.151 / +0.123 |

Random entries (SP2's 1 bp cost): SP2-A beat random candles in the H1 trend by +0.32 R (t 3.86) and random candles with all of SP2's
filters and hours by +0.28 R (t 3.35).

### 14.3 The months after the backtest data (Twelve Data, 2 Feb → 4 Dec 2026)

| Model | Trades | Win | Mean R | 95 % range | Trades / week | Median stop |
|---|---|---|---|---|---|---|
| SN-15 | 32 | 53 % | +0.290 | −0.15 … +0.73 | 0.73 | $39.1 |
| SN-5 | 92 | 40 % | +0.090 | −0.21 … +0.39 | 2.09 | $25.3 |
| SP2-A without RV (conservative) | 15 | — | +0.405 | −0.19 … +1.00 | 0.34 | $48.0 |

Feed check (same dates, Dec 2023 → Jan 2026): SN-15 Twelve Data 70 trades +0.195 R vs Kaggle 67 trades +0.258 R —
two feeds give somewhat different trades, so your Pepperstone chart will not match these trades one for one.

**Pepperstone check (pending).** When you upload the MT5 export, the same frozen rules run on it unchanged, with
each candle's spread + $0.07 as the cost. In MT5: *View → Symbols* (Ctrl+U) → *Bars* tab → XAUUSD → timeframe M15
(then M1) → pick the longest date range → *Request* → *Export bars*. Set *Tools → Options → Charts → Max bars in
chart* to the largest value first so the history is not cut short.

---

## 15. Drawings (SN1-110 … 119) — NOT TESTED

Drawings help you read the chart; **none of them is a signal and none was backtested.** One rule for all: draw only
from confirmed swing points, delete a drawing when it becomes invalid.

| ID | Drawing | Rule |
|---|---|---|
| SN1-110 | Liquidity pools | Grey line at each live pool (confirmed swing low / high ≤ 32 candles old on 15m). Pools within 0.15 ATR merge into one "equal lows / highs" box (yellow). Removed when traded through. |
| SN1-111 | Setup drawings | Sweep box (pool level → sweep low), "BOS" line from the LH to the BOS candle, HL marker, dashed trigger line at the highest high since the BOS (moves up). On a signal: entry, stop, target lines with $ and R. |
| SN1-112 | Reference levels | Previous gold day's high / low (blue dashed), Asia high / low (18:00–02:00 New York), today's 18:00 open, $10 round numbers (thin), $50 (thicker). |
| SN1-113 | Support / resistance zones | Clusters of ≥ 2 confirmed swing points within 0.25 × H1 ATR over the last 300 candles; zone = cluster span ± 0.1 ATR; show the 3 strongest above and below; delete after 2 closes beyond the zone. |
| SN1-114 | Trendlines | Through the two most recent rising swing lows (falling swing highs); valid until a close beyond it by > 0.2 ATR; at most 2 per side. |
| SN1-115 | Channels | Trendline + parallel line through the extreme opposite swing point between its anchors; or linear regression of the last 100 closes ± 2 standard deviations. Channel position shown as a number only. |
| SN1-116 | Colours | Long green / teal, short red / maroon, deleted or expired grey, warnings orange, SKIP grey. |
| SN1-117 | Object budget | Pine allows 500 lines, 500 labels and 500 boxes per script: keep each kind in an array and delete the oldest first. |

---

## 16. Pine Script v6 specification (SN1-120 … 139)

**Written (7 Dec 2026):** `dist/essential/XAU_SN1_Sniper.pine`, *XAU SN1 · Sniper v1.0-r1*. The specification
below is kept as written; §16.6 lists the limits it was built to and §16.7 the few places where the script differs.

### 16.1 Where it fits on TradingView Essential

| ID | Rule |
|---|---|
| SN1-120 | One indicator, `XAU SN1 · Sniper`, `indicator(overlay = true, max_lines_count = 500, max_labels_count = 500, max_boxes_count = 500)`. Your five slots are full (v4 Signals, Map, Sessions, Scalper, Volume & Zones), so SN1 **replaces one of them** — your choice; the Scalper is the natural candidate because its 1m / 5m signals are a different system. |
| SN1-121 | No volume needed (the volume filter was dropped), so it reads any XAUUSD feed the same way. Pepperstone's XAUUSD chart on TradingView is the closest to your MT5 prices. |
| SN1-122 | 10,000 candles = about 108 trading days on 15m (enough: H1 EMA50 needs 2 days, D1 EMA50 needs 50 days) and about 36 days on 5m (the D1 label shows "n/a" there). |
| SN1-123 | Signals only when the chart is 15m (SN-15) or 5m (SN-5, labelled "practice"). Other timeframes: drawings and info table only. |

### 16.2 Inputs (defaults = tested values)

```
group "Account"
  balance      = 60.0        // editable; your balance in $
  riskPct      = 1.0         // maximum 1.0
  costUsd      = 0.30        // Razor: spread ≈ 0.23 + commission 0.07 per oz round trip
  ozPerLot     = 100, minLot = 0.01, lotStep = 0.01
  paperSkips   = true        // draw SKIP signals as grey paper trades
  dayLossR = 2, weekLossR = 4   // NOT TESTED safety brakes
group "Signals"
  conservative = false       // true: only signals with H4 agrees AND EMA 9>21>50 at the BOS
  useWindow    = true        // 18:00–08:00 New York (tested gate; turning it off = untested)
  sleepClose   = false       // close at 12:00 New York (01:00 PHT now)
  breakevenAt  = 0 (off)     // 1.5 = move stop to entry after +1.5R (tested: no gain)
  newsBlock    = ""          // optional "HH:MM" PHT of today's release; NOT TESTED
group "Profile (do not change)"
  15m: k 2, poolAge 32, reclaim 2, bosWin 16, hlWin 24, pbLook 32, stall 8
  5m:  k 3, poolAge 48, reclaim 3, bosWin 24, hlWin 48, pbLook 48, stall 24
  slBufATR 0.25, tpR 3.0, breakdownATR 0.3
group "Display"
  showPools, showSR, showTrend, showChannels, showRefLevels, showDeletedX, showWarnings, tablePos
```

### 16.3 Calculations (closed candles only)

| ID | Rule |
|---|---|
| SN1-124 | `atr = ta.atr(14)` (Wilder, as the backtest). EMAs with `ta.ema`. RSI(14), Bollinger(20, 2), Choppiness(14) only for labels / warnings. |
| SN1-125 | **Higher timeframes built inside the script**, not with `request.security`: keep running H1, H4 (from 18:00 New York) and D1 (gold day) candles from the chart's candles; on the chart candle whose close ends an H1 / H4 / D1 candle, update that timeframe's EMA20 / EMA50 and its bull / bear state. This copies the backtest exactly (a higher-timeframe candle counts from the close of the chart candle that ends it) and cannot repaint. |
| SN1-126 | **Swing points by hand** (not `ta.pivothigh`): swing high at p if `high[p]` > each of the k highs before it and ≥ each of the k highs after it; evaluated at candle p + k. Lows mirrored. |
| SN1-127 | Pools: arrays of (level, pivot bar); on each candle drop pools older than poolAge; collect all with `low < level`, remove them, keep the lowest as `swept`. |
| SN1-128 | Pullback type at the sweep: depth, speed and overlap as in §4 with the fixed cut-offs (15m: 0.348 / 0.204 / 0.652; 5m: 0.303 / 0.182 / 0.626). |
| SN1-129 | New York time via `hour(time, "America/New_York")` and `minute(...)`; the gold day starts at the first candle at or after 18:00 New York. PHT for display = UTC + 8. |

### 16.4 State machine

| ID | Rule |
|---|---|
| SN1-130 | A user-defined type `Setup` (state, i0, L, X, LH, atr0, downCnt, second, bosBar, g2, g4, HH, HL, hlBar, type) and one `Trade` per side (E, SL, TP, R, side, open bar, warnings fired). |
| SN1-131 | One function `step(Setup s, sign)` runs §12 with prices `p' = sign × p` (and highs / lows swapped for sign −1); the same function serves both sides. Run it only when `barstate.isconfirmed`. |
| SN1-132 | Trigger: if `useWindow` and the trigger candle opened outside 18:00–08:00 New York → end, no mark. If a trade is open on that side → end ("busy"). If `conservative` and not (g2 and g4) → end. Else compute stop, lots; lots < minLot → SKIP mark (+ paper trade if `paperSkips`); else BUY / SELL mark, trade lines, alert. |
| SN1-133 | Trade exits from the next candle: `low ≤ SL` → "STOP" (first, even if the target is also touched); `high ≥ TP` → "TARGET"; the gold day's last candle (or 12:00 New York if `sleepClose`) → "CLOSE NOW: day end". Result in R = (exit − E) ÷ R − costUsd ÷ R. |
| SN1-134 | Warnings W-TIME, W-NOON, W-HL, W-LIQ, W-CHOCH, W-RSI, W-STALL, W-GAVE, W-H1 (§8) appear as small orange tags on the candle that fires them, with "TP after this: x %" from §8, and as one line in the info table. W-TIME text: "TP unlikely today (0 % in tests) — closing or holding to the day's end averaged the same". |
| SN1-135 | Live TP-probability: in the info table, from R still to go and hours left, show the §8 table cell (or "not enough data"). |

### 16.5 Info table, alerts, repainting

| ID | Rule |
|---|---|
| SN1-136 | Info table (top right): **Trend** H1 / H4 / D1 · **Time** PHT now, session, "window open / closed", time to day end · **Long setup** state, labels · **Short setup** the same · **Trade** side, entry, stop, target, R now, warnings, TP probability · **Risk** stop $, lots or "SKIP — needs $X", today's R, week's R. |
| SN1-137 | Alerts with `alert(..., alert.freq_once_per_bar_close)`, one per event: SN1 BUY / SELL, SN1 SKIP, SN1 STOP / TARGET / CLOSE NOW, SN1 warning (optional), SN1 watching (BOS reached, optional). One TradingView alert ("any alert() function call") covers them all. |
| SN1-138 | Repainting test (must pass): signals are created only at candle close; no `request.security`, no `varip`, no intrabar logic; swing points used only after confirmation. Put it on a chart, note the marks, reload and scroll back: nothing may move or disappear except deleted setups' drawings. |
| SN1-139 | Verification: replay 3–5 of the Feb–Dec 2026 trades in §14.3 (dates in `research/reports/sp2_retest.md`) on a 15m chart and check each state change against §12. TradingView's feed differs from the backtest feeds, so a few trades will differ; the logic must not. |

### 16.6 Limits it was built to (TradingView Essential and Pine Script)

| Limit | Value | SN1 |
|---|---|---|
| Indicators per chart (Essential) | 5 | Uses 1. Your 5 are full, so SN1 **replaces one**: the Scalper is the natural one to remove (its 1m / 5m signals are a different system and lost money on the 2010–2023 check). Keep the Map: it already draws PDH / PDL, round numbers, S/R and sessions, so SN1 does not repeat them (that saves tokens and drawings). |
| Charts per layout (Essential) | 2 | Nothing needed: SN1 builds H1 / H4 / D1 itself, so one 15m chart is enough. |
| Historical candles (Essential) | 10,000 | 15m ≈ 108 trading days, 5m ≈ 36. H1 trend needs ~2 days, H4 ~9 days, D1 50 days (shows "n/a" before that, always on 5m). |
| Alerts (Essential) | 20 price + 20 technical | SN1 needs **one** alert: condition "Any alert() function call" (messages start with `SN1`). |
| Compiled tokens (error CE10117) | 100,256 | Estimate ≈ 16,600 (repo tool `build/tools/est.py`, calibrated at 1.73 × the inlined count). |
| Main-body size (error CE10295) | failed near 23k tokens in an earlier script | 1,575 tokens (`build/tools/mainbody.py`). |
| Lines / labels / boxes | 500 / 500 / 500 max | Declared 500 / 500 / 50; trade lines keep the last 30 trades; old labels drop off automatically. |
| `request.*` calls | 40 | 0 (higher timeframes built from the chart's candles). |
| History look-back | `max_bars_back` | 150 (the pullback measure looks back up to 49 candles). |

### 16.7 Where the script differs from this specification

| Spec | Script | Why |
|---|---|---|
| `dayLossR = 2, weekLossR = 4` | 0 = off by default (NOT TESTED either way) | "Defaults = tested values": the tests ran without brakes. Type 2 / 4 to use them; they count every signal, paper included. |
| Display: showSR, showTrend, showChannels, showRefLevels | not included | Drawn by the Map already (§15 drawings were never tested). |
| `max_boxes_count = 500` | 50 | Only the live sweep box is drawn. |
| News block | input "US news today, PHT HH:MM" | Today only, −15 / +30 minutes, NOT TESTED. |
| Holiday days (no 17:00 New York candle) | the open trade is closed at the previous candle's close when the next day's first candle closes | Same price as the backtest; the alert comes at the next open. |

Offline checks (7 Dec 2026): syntax parse (pynescript), names in scope, arguments, return types, shadowing, global
assignment in functions, table indices, member names — all pass. **Not compiled**: TradingView's editor is the only
compiler. Logic check: `research/sn1_port_check.py` runs a line-by-line Python copy of the script's per-candle logic
(clock, in-script H1 / H4 / D1, swing points, pools, state machine, trigger reasons, exits) on the Twelve Data candles
(Dec 2023 → 4 Dec 2026) and compares it with the engine's final model: **15m 102 / 102 trades identical, 5m 308 / 308
identical**, H1 / H4 states and day boundaries equal on every candle. This checks the logic as written, not the
compiled script on TradingView's feed (SN1-139 still applies).

---

## 17. Checklists and forward test (SN1-140 … 149)

### SN1-140 Before a trade (every item ✓)

1. Chart is 15m. H1 trend is up for a BUY (down for a SELL) on the last *closed* H1 candle.
2. A confirmed 15m swing low (high) was swept — a pool, not just any wick.
3. A candle **closed** back above the level within 2 candles, and there were not 2 closes below level − 0.3 ATR.
4. BOS: a candle **closed** above the lower high within 16 candles.
5. A higher low formed above the sweep low, then a candle **closed** above the highest high since the BOS.
6. The trigger candle opened between **07:00 and 21:00 PHT** (06:00–20:00 from 14 March).
7. No trade already open on this side.
8. Stop = sweep low − 0.25 ATR; 0.01 lot risks ≤ 1 % of the balance. Otherwise **SKIP** (paper trade it).
9. Read the labels (H4, D1, A+, clean). They are information, not permission.

### SN1-141 During the trade

* Don't move the stop closer. Don't add.
* Warnings are information: read the "TP after this" number. Closing on a warning did not raise the average.
* Hard exits only: stop, 3R target, the day's end (06:00 PHT now).

### SN1-142 After the trade

Log: date and time (PHT), side, labels, pullback type, warnings fired, exit reason, result in R, and whether it
was SKIP / paper.

### SN1-143 Forward test (decision rule written now)

1. Weeks 1–2: logic check on a 15m chart; compare each setup step with §12.
2. Paper / demo: take every SN-15 signal (about 3 a month) with no discretion; log SN-5 practice signals separately.
3. After 30 SN-15 trades: if the average is below 0 R, stop and review; if it is between about +0.05 and +0.35 R, it
   is in line with the tests. Thirty trades is still a small sample (one bad month can swing it).
4. Never add a rule because of one loss. Write it down and test it on the 21 years first.

---

*Sources of every number: `research/reports/sp2_retest.md` / `.json` (Addenda O and P), engine
`research/xauval/sp2.py`, runner `research/run_sp2.py`. Rules frozen before the runs in `research/prereg_v4.md`.*
