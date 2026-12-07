# SP2 re-test and the sniper study (Addenda O and P)

Frozen rules: `v4/research/prereg_v4.md`, Addendum O (SP2 coded from its text and run unchanged) and Addendum P (pullback types, traps, entries, CLOSE NOW exits, confluence modules, final model). Both were committed before any result was computed. Code: `v4/research/xauval/sp2.py` (state machine and trade simulation) and `v4/research/run_sp2.py` (every row); this file is written by `v4/research/report_sp2.py`.

* **Data.** Kaggle XAUUSD (tick volume, broker clock New York + 7 h) 2004-06-11 → 2026-01-30 on 15 m, 5 m and 1 m; Twelve Data XAU/USD 5 m 2023-12-12 → 2026-12-04 (no volume). **TD-new = 2026-02-02 → 2026-12-04** is the only stretch SP2 never saw. The user's Pepperstone MT5 export is not in yet; the same rules will be re-run on it.
* **Costs.** Pepperstone Razor about $0.30 an ounce per round trip (raw spread about $0.23 + $0.07 commission), except where a row or heading says "bp" or "1 bp": SP2's 1 basis point of the price, used in section 1 (O_BUILD, O_E, O_SESS, O_TGT, O_MGMT, O_RAND, O_ROB) only to compare with SP2. Stop counted first when a candle touches stop and target. One trade at a time per side.
* **Design / check.** Decisions use design = 2008–2016 and check = 2017 → Jan 2026; both must agree.
* **Rows tested: 706.** With that many rows, some will look good by luck; the both-periods rule is the guard, and the random-entry comparisons show how far each model is from chance.
* **What a result means.** Mean R is the average result per trade in units of the risk taken (−1 = a full stop). The 95 % range is mean ± 1.96 standard errors. None of this is a promise about future trades.

## 1. Addendum O — SP2 re-tested exactly as written

**Verdict (frozen rule): reproduced.** SP2 reported +0.375 R on 249 trades for SP2-A (15 m) with 1 bp costs; this independent code gets +0.343 R on 288 trades (+0.18 … +0.50), 6 of 6 eras positive. The trade count differs because SP2 shared no code; the rules were coded from its text. Reproducing SP2 on the same data only checks the arithmetic: SP2 chose its time window and gates on these same years.

| model | trades | win | mean R | 95 % range | PF | worst DD (R) | longest losing run | trades / week | median stop (whole period) | median stop at today's ATR | eras > 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| SP2-A 15 m (bp) | 288 | 50 % | +0.343 | +0.18 … +0.50 | 1.86 | 6.9 | 6 | 0.25 | $6.91 | $44.6 | 6/6 |
| SP2-A 15 m (Razor) | 288 | 50 % | +0.313 | +0.15 … +0.47 | 1.75 | 7.3 | 6 | 0.25 | $6.91 | $44.6 | 6/6 |
| SP2-B 5 m (bp) | 608 | 40 % | +0.163 | +0.04 … +0.28 | 1.29 | 17.7 | 16 | 0.54 | $5.06 | $29.7 | 6/6 |
| SP2-B 5 m (Razor) | 608 | 40 % | +0.121 | -0.00 … +0.24 | 1.20 | 20.9 | 16 | 0.54 | $5.06 | $29.7 | 6/6 |
| same rules 1 m (bp) | 2143 | 28 % | -0.025 | -0.10 … +0.05 | 0.97 | 109.3 | 17 | 1.89 | $2.37 | — | 2/6 |
| same rules 1 m (Razor) | 2143 | 27 % | -0.102 | -0.17 … -0.03 | 0.88 | 231.2 | 17 | 1.89 | $2.37 | — | 2/6 |

"Median stop at today's ATR" = median stop in ATR × the median ATR(14) of 5 Nov → 4 Dec 2026 (15 m ATR $8.77, 5 m ATR $4.73). 1 m has no today's-ATR figure (no 1 m feed for 2026).

**By era (Razor cost, mean R · trades):**

| timeframe | 2004-2007 | 2008-2011 | 2012-2015 | 2016-2019 | 2020-2023 | 2024-2026 |
|---|---|---|---|---|---|---|
| 15 m | +0.386 · 37 | +0.348 · 55 | +0.222 · 43 | +0.268 · 59 | +0.296 · 68 | +0.437 · 26 |
| 5 m | +0.014 · 68 | +0.025 · 110 | +0.298 · 85 | +0.017 · 131 | +0.247 · 137 | +0.110 · 77 |
| 1 m | -0.208 · 70 | +0.004 · 380 | -0.243 · 409 | +0.033 · 462 | -0.160 · 531 | -0.124 · 291 |

**Design vs check (Razor):** 15 m design 115 · +0.310 (+0.05 … +0.57), check 136 · +0.296 (+0.07 … +0.53); 5 m design 222 · +0.151 (-0.05 … +0.35), check 318 · +0.123 (-0.05 … +0.30); 1 m design 899 · -0.103 (-0.22 … +0.01), check 1174 · -0.095 (-0.19 … +0.00)

**Long vs short (Razor):** 15 m long +0.349 (174), short +0.259 (114); 5 m long +0.040 (371), short +0.247 (237); 1 m long -0.140 (1277), short -0.046 (866)

**Exits (Razor):** 15 m {'day end': 154, 'stop': 101, 'target': 33}; 5 m {'stop': 321, 'day end': 186, 'target': 101}; 1 m {'stop': 1533, 'target': 520, 'day end': 90}

### O_BUILD — how each SP2 gate changes the result (SP2's 1 bp cost, 3R)

| step | 15 m | 5 m | 1 m |
|---|---|---|---|
| E3 all setups | 1175 · +0.132 (+0.07 … +0.20) | 2695 · +0.070 (+0.02 … +0.12) | 10775 · -0.045 (-0.07 … -0.02) |
| + H4 agrees | 834 · +0.173 (+0.09 … +0.25) | 1921 · +0.086 (+0.03 … +0.15) | 7613 · -0.036 (-0.07 … -0.00) |
| + not a dead market | 660 · +0.166 (+0.08 … +0.25) | 1596 · +0.083 (+0.02 … +0.15) | 6217 · -0.041 (-0.08 … -0.00) |
| + EMA 9>21>50 at BOS | 468 · +0.197 (+0.09 … +0.30) | 1008 · +0.111 (+0.03 … +0.19) | 3608 · -0.043 (-0.09 … +0.01) |
| + time window = A | 288 · +0.343 (+0.18 … +0.50) | 608 · +0.163 (+0.04 … +0.28) | 2143 · -0.025 (-0.10 … +0.05) |

### O_E — entry type, all setups (H1 trend only), 2R, 1 bp cost

| entry | 15 m | 5 m | 1 m |
|---|---|---|---|
| E0 | 8374 · -0.019 (-0.05 … +0.01), 1/6 eras | 18025 · -0.073 (-0.09 … -0.05), 1/6 eras | 76294 · -0.209 (-0.22 … -0.20), 0/6 eras |
| E1 | 3897 · +0.026 (-0.01 … +0.06), 4/6 eras | 7084 · +0.010 (-0.02 … +0.04), 2/6 eras | 28274 · -0.111 (-0.13 … -0.09), 0/6 eras |
| E3 | 1183 · +0.113 (+0.06 … +0.17), 6/6 eras | 2763 · +0.043 (+0.00 … +0.09), 6/6 eras | 11526 · -0.051 (-0.07 … -0.03), 2/6 eras |

E0 = first bullish candle after the sweep (before any BOS); E1 = the BOS candle's close; E3 = SP2's trigger (BOS, then a higher low, then a close above the BOS high).

### O_SESS — by session of the trigger (H4 + RV + EMA gates, no time window; 1 bp cost; New York time)

| session | 15 m | 5 m | 1 m |
|---|---|---|---|
| Asia 18-02 | 114 · +0.315 (+0.04 … +0.59) | 280 · +0.148 (-0.05 … +0.34) | 1152 · -0.049 (-0.15 … +0.05) |
| London 02-08 | 174 · +0.361 (+0.17 … +0.56) | 328 · +0.175 (+0.02 … +0.33) | 991 · +0.003 (-0.10 … +0.11) |
| NY 08-12 | 112 · -0.020 (-0.13 … +0.09) | 248 · +0.044 (-0.06 … +0.15) | 793 · -0.014 (-0.10 … +0.07) |
| NY 12-17 | 68 · -0.062 (-0.14 … +0.02) | 152 · +0.012 (-0.06 … +0.08) | 672 · -0.135 (-0.21 … -0.06) |

New York 18:00–02:00 = 07:00–15:00 Philippine time in the northern winter (06:00–14:00 in summer); 02:00–08:00 = 15:00–21:00 PHT winter (14:00–20:00 summer); 08:00–12:00 = 21:00–01:00 PHT winter; 12:00–17:00 = 01:00–06:00 PHT winter.

### O_TGT and O_MGMT — targets and SP2's management rules (SP2-A / SP2-B, 1 bp cost)

| target | 15 m | 5 m | 1 m |
|---|---|---|---|
| 2.0R | +0.298 (+0.16 … +0.44) | +0.136 (+0.03 … +0.24) | -0.020 (-0.08 … +0.04) |
| 3.0R | +0.343 (+0.18 … +0.50) | +0.163 (+0.04 … +0.28) | -0.025 (-0.10 … +0.05) |
| 4.0R | +0.339 (+0.17 … +0.50) | +0.170 (+0.04 … +0.30) | -0.013 (-0.10 … +0.07) |
| no target (day end) | +0.318 (+0.15 … +0.49) | +0.137 (-0.02 … +0.29) | +0.131 (-0.02 … +0.29) |

| management | 15 m | 5 m | 1 m |
|---|---|---|---|
| hold | +0.343 (+0.18 … +0.50) | +0.163 (+0.04 … +0.28) | -0.025 (-0.10 … +0.05) |
| breakeven after +1.5R | +0.325 (+0.17 … +0.48) | +0.185 (+0.07 … +0.30) | +0.012 (-0.06 … +0.08) |
| half at 1R | +0.290 (+0.17 … +0.41) | +0.120 (+0.03 … +0.21) | -0.031 (-0.08 … +0.02) |
| exit at liquidity revisit (X + 0.25R) | +0.282 (+0.13 … +0.43) | +0.056 (-0.05 … +0.16) | -0.066 (-0.13 … -0.00) |
| exit on opposite CHoCH | +0.180 (+0.05 … +0.31) | +0.029 (-0.06 … +0.11) | -0.054 (-0.10 … -0.01) |
| exit at 12:00 NY | +0.310 (+0.16 … +0.46) | +0.133 (+0.02 … +0.25) | -0.023 (-0.10 … +0.05) |
| exit at 10:00 NY | +0.250 (+0.12 … +0.38) | +0.131 (+0.02 … +0.24) | -0.015 (-0.09 … +0.06) |
| exit after 8 hours | +0.274 (+0.14 … +0.41) | +0.144 (+0.03 … +0.25) | -0.011 (-0.08 … +0.06) |

### O_RAND — against random entries (same year, side, stop size in ATR, target and day-end exit; 1 bp cost)

| timeframe | baseline | random mean R | SP2 − random | Welch t |
|---|---|---|---|---|
| 15 m | B1 any candle in the H1 trend | +0.026 | +0.317 | 3.86 |
| 15 m | B2 candles that also pass H4, EMA, RV and the time window | +0.066 | +0.277 | 3.35 |
| 5 m | B1 any candle in the H1 trend | +0.010 | +0.152 | 2.40 |
| 5 m | B2 candles that also pass H4, EMA, RV and the time window | +0.051 | +0.112 | 1.75 |
| 1 m | B1 any candle in the H1 trend | -0.027 | +0.002 | 0.05 |
| 1 m | B2 candles that also pass H4, EMA, RV and the time window | +0.002 | -0.027 | -0.70 |

### O_ROB — SP2's own robustness changes (1 bp cost)

| timeframe | change | trades | mean R | 95 % range | eras > 0 |
|---|---|---|---|---|---|
| 15 m | k = 3 | 174 | +0.358 | +0.16 … +0.55 | 6/6 |
| 15 m | windows x 1.5 | 361 | +0.285 | +0.15 … +0.42 | 6/6 |
| 15 m | windows x 0.67 | 196 | +0.327 | +0.13 … +0.52 | 6/6 |
| 15 m | reclaim + 1 | 292 | +0.331 | +0.17 … +0.49 | 6/6 |
| 5 m | k = 4 | 429 | +0.203 | +0.06 … +0.35 | 5/6 |
| 5 m | windows x 1.5 | 712 | +0.161 | +0.05 … +0.27 | 6/6 |
| 5 m | windows x 0.67 | 489 | +0.186 | +0.04 … +0.33 | 6/6 |
| 5 m | reclaim + 1 | 613 | +0.168 | +0.05 … +0.29 | 6/6 |

### O_TD — the months SP2 never saw (Twelve Data, no volume so no RV gate)

| timeframe | data | trades | mean R | 95 % range |
|---|---|---|---|---|
| 15 m | TD-new 2026-02-02 → 12-04 | 15 | +0.405 | -0.19 … +1.00 |
| 15 m | TD 2023-12-12 → 2026-01-30 | 32 | +0.200 | -0.29 … +0.69 |
| 15 m | Kaggle, same dates (feed check) | 31 | +0.289 | -0.22 … +0.80 |
| 5 m | TD-new 2026-02-02 → 12-04 | 37 | +0.360 | -0.14 … +0.86 |
| 5 m | TD 2023-12-12 → 2026-01-30 | 94 | +0.358 | +0.03 … +0.69 |
| 5 m | Kaggle, same dates (feed check) | 92 | +0.155 | -0.16 … +0.47 |

Both TD-new ranges include zero: too few trades to confirm or reject SP2 on new data. The feed check shows two price feeds give different trades on the same dates (swing points and ATR differ by a few cents).

## 2. Addendum P — the wider study

CORE = SP2's setups with only the H1 trend (G1), E3 entry, 3R. A15 / B5 = SP2-A / SP2-B. All rows Razor cost.

### P1 — pullback types (cut-offs fixed on design-period setups)

**15 m** (fast = speed ≥ 0.348 ATR a candle, slow = ≤ 0.204, choppy = overlap ≥ 0.652; 7868 design setups):

| entry | pullback type | design: trades · mean R (range) | check |
|---|---|---|---|
| E0 | fast | 1222 · -0.117 (-0.20 … -0.04) | 1247 · -0.005 (-0.09 … +0.08) |
| E0 | medium | 1220 · -0.031 (-0.12 … +0.06) | 1150 · -0.140 (-0.23 … -0.05) |
| E0 | slow | 1193 · -0.092 (-0.18 … -0.00) | 1196 · -0.036 (-0.13 … +0.06) |
| E0 | choppy | 1250 · -0.078 (-0.16 … +0.01) | 1277 · -0.041 (-0.13 … +0.05) |
| E0 | all | 3635 · -0.080 (-0.13 … -0.03) | 3593 · -0.059 (-0.11 … -0.01) |
| E1 | fast | 446 · +0.002 (-0.12 … +0.12) | 482 · +0.119 (-0.00 … +0.24) |
| E1 | medium | 582 · -0.045 (-0.16 … +0.07) | 532 · -0.087 (-0.21 … +0.03) |
| E1 | slow | 625 · +0.040 (-0.08 … +0.16) | 679 · -0.024 (-0.14 … +0.09) |
| E1 | choppy | 598 · -0.015 (-0.13 … +0.10) | 642 · +0.011 (-0.11 … +0.13) |
| E1 | all | 1653 · -0.000 (-0.07 … +0.07) | 1693 · -0.003 (-0.07 … +0.07) |
| E3 | fast | 127 · +0.035 (-0.11 … +0.18) | 154 · +0.116 (-0.04 … +0.27) |
| E3 | medium | 171 · +0.068 (-0.10 … +0.23) | 165 · +0.101 (-0.09 … +0.29) |
| E3 | slow | 202 · +0.222 (+0.04 … +0.40) | 213 · +0.045 (-0.11 … +0.20) |
| E3 | choppy | 164 · -0.067 (-0.23 … +0.10) | 202 · +0.051 (-0.11 … +0.22) |
| E3 | all | 500 · +0.122 (+0.02 … +0.22) | 532 · +0.083 (-0.01 … +0.18) |

Breakdowns (setups deleted after 2 closes below the swept level): 9998; 56 % went on to 2 ATR below the level before closing back above it that day (a breakout, not a reversal). An E0 entry on those setups averaged -1.107 R.

**5 m** (fast = speed ≥ 0.303 ATR a candle, slow = ≤ 0.182, choppy = overlap ≥ 0.626; 17287 design setups):

| entry | pullback type | design: trades · mean R (range) | check |
|---|---|---|---|
| E0 | fast | 2483 · -0.225 (-0.29 … -0.16) | 2666 · -0.130 (-0.19 … -0.07) |
| E0 | medium | 2619 · -0.130 (-0.19 … -0.07) | 2532 · -0.207 (-0.27 … -0.14) |
| E0 | slow | 2589 · -0.145 (-0.21 … -0.08) | 2721 · -0.219 (-0.28 … -0.16) |
| E0 | choppy | 2621 · -0.170 (-0.23 … -0.11) | 3211 · -0.175 (-0.23 … -0.12) |
| E0 | all | 7691 · -0.166 (-0.20 … -0.13) | 7919 · -0.185 (-0.22 … -0.15) |
| E1 | fast | 724 · -0.044 (-0.16 … +0.07) | 855 · -0.031 (-0.13 … +0.07) |
| E1 | medium | 1039 · +0.039 (-0.06 … +0.14) | 984 · -0.130 (-0.22 … -0.04) |
| E1 | slow | 1202 · +0.018 (-0.07 … +0.11) | 1328 · -0.054 (-0.14 … +0.03) |
| E1 | choppy | 1097 · +0.034 (-0.06 … +0.13) | 1336 · -0.017 (-0.10 … +0.07) |
| E1 | all | 2965 · +0.010 (-0.05 … +0.07) | 3167 · -0.071 (-0.12 … -0.02) |
| E3 | fast | 290 · +0.117 (-0.03 … +0.26) | 340 · +0.115 (-0.03 … +0.26) |
| E3 | medium | 416 · +0.022 (-0.11 … +0.15) | 398 · -0.025 (-0.15 … +0.10) |
| E3 | slow | 457 · +0.034 (-0.09 … +0.16) | 516 · +0.029 (-0.09 … +0.15) |
| E3 | choppy | 415 · +0.008 (-0.12 … +0.14) | 533 · +0.077 (-0.04 … +0.19) |
| E3 | all | 1163 · +0.050 (-0.03 … +0.13) | 1254 · +0.035 (-0.04 … +0.11) |

Breakdowns (setups deleted after 2 closes below the swept level): 26339; 59 % went on to 2 ATR below the level before closing back above it that day (a breakout, not a reversal). An E0 entry on those setups averaged -1.196 R.

**1 m** (fast = speed ≥ 0.313 ATR a candle, slow = ≤ 0.194, choppy = overlap ≥ 0.583; 85371 design setups):

| entry | pullback type | design: trades · mean R (range) | check |
|---|---|---|---|
| E0 | fast | 10108 · -0.514 (-0.55 … -0.48) | 10959 · -0.460 (-0.49 … -0.43) |
| E0 | medium | 10932 · -0.455 (-0.49 … -0.42) | 11562 · -0.474 (-0.51 … -0.44) |
| E0 | slow | 10574 · -0.482 (-0.52 … -0.45) | 12511 · -0.447 (-0.48 … -0.42) |
| E0 | choppy | 11069 · -0.470 (-0.50 … -0.44) | 17540 · -0.433 (-0.46 … -0.41) |
| E0 | all | 31614 · -0.483 (-0.50 … -0.46) | 35032 · -0.460 (-0.48 … -0.44) |
| E1 | fast | 2917 · -0.259 (-0.32 … -0.20) | 3104 · -0.216 (-0.27 … -0.16) |
| E1 | medium | 3984 · -0.198 (-0.25 … -0.15) | 4029 · -0.228 (-0.28 … -0.18) |
| E1 | slow | 4650 · -0.178 (-0.23 … -0.13) | 5462 · -0.279 (-0.32 … -0.24) |
| E1 | choppy | 4187 · -0.193 (-0.24 … -0.14) | 6665 · -0.234 (-0.27 … -0.19) |
| E1 | all | 11551 · -0.205 (-0.24 … -0.17) | 12595 · -0.247 (-0.28 … -0.22) |
| E3 | fast — **caution** | 1157 · -0.165 (-0.25 … -0.08) | 1267 · -0.066 (-0.15 … +0.02) |
| E3 | medium — **caution** | 1633 · -0.149 (-0.22 … -0.07) | 1725 · -0.154 (-0.23 … -0.08) |
| E3 | slow — **caution** | 2019 · -0.066 (-0.14 … +0.00) | 2310 · -0.173 (-0.23 … -0.11) |
| E3 | choppy — **caution** | 1681 · -0.147 (-0.22 … -0.07) | 2811 · -0.142 (-0.20 … -0.09) |
| E3 | all | 4809 · -0.118 (-0.16 … -0.07) | 5302 · -0.141 (-0.18 … -0.10) |

Breakdowns (setups deleted after 2 closes below the swept level): 131536; 62 % went on to 2 ATR below the level before closing back above it that day (a breakout, not a reversal). An E0 entry on those setups averaged -1.508 R.

### P2 — traps per timeframe

| timeframe | reclaimed setups | Trap A: second sweep before BOS | setups reaching BOS | Trap B: consolidation after reclaim | HL broken and reset (share of BOS) | stopped trades whose 2R came later that day (E0 / E1 / E3) |
|---|---|---|---|---|---|---|
| 15 m | 13082 | 65 % | 4180 | 33 % | 37 % | E0 37 % / E1 21 % / E3 9 % |
| 5 m | 27418 | 69 % | 7926 | 34 % | 42 % | E0 51 % / E1 33 % / E3 15 % |
| 1 m | 119467 | 68 % | 36471 | 34 % | 45 % | E0 69 % / E1 52 % / E3 38 % |

| timeframe | model | condition | design | check |
|---|---|---|---|---|
| 15 m | CORE E3 | with second sweep | 173 · +0.091 (-0.07 … +0.25) | 198 · -0.012 (-0.17 … +0.15) |
| 15 m | CORE E3 | without | 327 · +0.138 (+0.01 … +0.26) | 334 · +0.139 (+0.02 … +0.26) |
| 15 m | A15/B5 E3 | with second sweep | 37 · +0.226 (-0.22 … +0.67) | 47 · -0.109 (-0.48 … +0.26) |
| 15 m | A15/B5 E3 | without | 78 · +0.349 (+0.04 … +0.66) | 89 · +0.511 (+0.22 … +0.80) |
| 15 m | E1 | consolidation | 648 · -0.087 (-0.19 … +0.01) | 597 · +0.081 (-0.03 … +0.19) |
| 15 m | E3 | consolidation | 166 · +0.087 (-0.11 … +0.28) | 158 · +0.126 (-0.07 … +0.32) |
| 15 m | E1 | reset | 653 · -0.145 (-0.25 … -0.04) | 608 · -0.233 (-0.34 … -0.13) |
| 15 m | E3 | reset | 116 · +0.158 (-0.05 … +0.36) | 85 · -0.140 (-0.34 … +0.06) |
| 15 m | E1 | stopped before the E3 trigger | 521 setups | 2 % |
| 5 m | CORE E3 | with second sweep | 359 · +0.023 (-0.11 … +0.16) | 436 · -0.005 (-0.13 … +0.12) |
| 5 m | CORE E3 | without | 804 · +0.062 (-0.03 … +0.16) | 818 · +0.056 (-0.04 … +0.15) |
| 5 m | A15/B5 E3 | with second sweep | 64 · +0.190 (-0.19 … +0.57) | 113 · +0.164 (-0.12 … +0.45) |
| 5 m | A15/B5 E3 | without | 158 · +0.135 (-0.10 … +0.37) | 205 · +0.100 (-0.12 … +0.32) |
| 5 m | E1 | consolidation | 1446 · +0.008 (-0.07 … +0.08) | 1351 · -0.052 (-0.13 … +0.02) |
| 5 m | E3 | consolidation | 501 · +0.062 (-0.06 … +0.18) | 503 · -0.001 (-0.12 … +0.12) |
| 5 m | E1 | reset | 1358 · -0.229 (-0.31 … -0.15) | 1262 · -0.309 (-0.39 … -0.23) |
| 5 m | E3 | reset | 312 · +0.014 (-0.13 … +0.15) | 262 · +0.006 (-0.16 … +0.17) |
| 5 m | E1 | stopped before the E3 trigger | 1473 setups | 2 % |
| 1 m | CORE E3 | with second sweep | 1264 · -0.099 (-0.19 … -0.01) | 1641 · -0.085 (-0.16 … -0.01) |
| 1 m | CORE E3 | without | 3545 · -0.125 (-0.18 … -0.07) | 3661 · -0.167 (-0.22 … -0.12) |
| 1 m | A15/B5 E3 | with second sweep | 254 · -0.095 (-0.31 … +0.12) | 347 · -0.106 (-0.28 … +0.07) |
| 1 m | A15/B5 E3 | without | 645 · -0.106 (-0.24 … +0.03) | 827 · -0.090 (-0.21 … +0.03) |
| 1 m | E1 | consolidation | 6598 · -0.195 (-0.24 … -0.16) | 6189 · -0.225 (-0.27 … -0.18) |
| 1 m | E3 | consolidation | 2630 · -0.113 (-0.17 … -0.05) | 2519 · -0.149 (-0.21 … -0.09) |
| 1 m | E1 | reset | 5307 · -0.378 (-0.42 … -0.34) | 5559 · -0.432 (-0.47 … -0.39) |
| 1 m | E3 | reset | 1216 · -0.173 (-0.26 … -0.09) | 1282 · -0.079 (-0.16 … +0.01) |
| 1 m | E1 | stopped before the E3 trigger | 6943 setups | 1 % |

### P3 — entry models with SP2's gates (Razor, 3R)

| timeframe | entry | trades | mean R | 95 % range | eras > 0 | design | check |
|---|---|---|---|---|---|---|---|
| 15 m | E0 | 1443 | +0.016 | -0.08 … +0.11 | 4/6 | 610 · +0.024 (-0.12 … +0.16) | 653 · -0.029 (-0.16 … +0.11) |
| 15 m | E1 | 1065 | +0.081 | -0.02 … +0.18 | 5/6 | 429 · +0.030 (-0.12 … +0.18) | 486 · +0.122 (-0.02 … +0.27) |
| 15 m | E3 | 288 | +0.313 | +0.15 … +0.47 | 6/6 | 115 · +0.310 (+0.05 … +0.57) | 136 · +0.296 (+0.07 … +0.53) |
| 5 m | E0 | 1877 | -0.140 | -0.22 … -0.06 | 0/6 | 774 · -0.120 (-0.25 … +0.01) | 918 · -0.179 (-0.29 … -0.07) |
| 5 m | E1 | 1649 | +0.056 | -0.03 … +0.14 | 3/6 | 622 · +0.128 (-0.01 … +0.27) | 826 · +0.024 (-0.09 … +0.14) |
| 5 m | E3 | 608 | +0.121 | -0.00 … +0.24 | 6/6 | 222 · +0.151 (-0.05 … +0.35) | 318 · +0.123 (-0.05 … +0.30) |
| 1 m | E0 | 6052 | -0.480 | -0.53 … -0.43 | 0/6 | 2614 · -0.503 (-0.57 … -0.43) | 3253 · -0.454 (-0.52 … -0.39) |
| 1 m | E1 | 5169 | -0.211 | -0.26 … -0.16 | 0/6 | 2212 · -0.206 (-0.28 … -0.13) | 2759 · -0.219 (-0.28 … -0.15) |
| 1 m | E3 | 2143 | -0.102 | -0.17 … -0.03 | 2/6 | 899 · -0.103 (-0.22 … +0.01) | 1174 · -0.095 (-0.19 … +0.00) |

### P4 — CLOSE NOW exits (automatic exit vs holding; frozen rule: +0.02R in both periods on 15 m, not lower on 5 m)

**A15 / B5:**

| exit rule | 15 m change vs hold (design / check) | 5 m change (design / check) | 15 m: share of trades where it fires | …of those, still hit 3R | …their final R if held | decision |
|---|---|---|---|---|---|---|
| X1 opposite CHoCH | -0.07 / -0.22 | -0.12 / -0.13 | 56 % | 6 % | +0.00 | warning |
| X2 close below HL | -0.00 / -0.09 | -0.04 / -0.07 | 33 % | 2 % | -0.52 | warning |
| X3 liquidity revisit (close) | -0.02 / -0.06 | -0.08 / -0.10 | 38 % | 5 % | -0.60 | warning |
| X4 H1 trend flips | +0.00 / -0.00 | -0.00 / -0.01 | 1 % | 0 % | -0.73 | warning |
| X5 gave back after +1R | +0.05 / -0.03 | -0.00 / -0.02 | 18 % | 8 % | -0.09 | warning |
| X6 RSI < 40 | -0.02 / -0.08 | -0.09 / -0.07 | 45 % | 2 % | -0.31 | warning |
| X7 stall | -0.13 / -0.23 | -0.02 / -0.09 | 84 % | 11 % | +0.40 | warning |
| X8 time running out | -0.00 / -0.00 | -0.00 / -0.01 | 49 % | 0 % | +0.55 | warning |
| X9 12:00 NY sleep close | -0.01 / -0.05 | -0.04 / -0.03 | 60 % | 5 % | +0.63 | warning |
| X10 news | +0.00 / -0.04 | +0.00 / -0.00 | 3 % | 0 % | +0.46 | warning |

**CORE15 / CORE5:**

| exit rule | 15 m change vs hold (design / check) | 5 m change (design / check) | 15 m: share of trades where it fires | …of those, still hit 3R | …their final R if held | decision |
|---|---|---|---|---|---|---|
| X1 opposite CHoCH | -0.03 / -0.12 | -0.06 / -0.07 | 45 % | 5 % | -0.17 | — |
| X2 close below HL | -0.01 / -0.03 | -0.04 / -0.03 | 25 % | 3 % | -0.61 | — |
| X3 liquidity revisit (close) | -0.01 / -0.04 | -0.04 / -0.05 | 31 % | 4 % | -0.60 | — |
| X4 H1 trend flips | +0.00 / +0.00 | +0.00 / -0.00 | 2 % | 0 % | -0.83 | — |
| X5 gave back after +1R | +0.03 / -0.02 | -0.01 / -0.03 | 12 % | 5 % | -0.11 | — |
| X6 RSI < 40 | -0.01 / -0.04 | -0.06 / -0.08 | 31 % | 3 % | -0.42 | — |
| X7 stall | -0.04 / -0.12 | -0.03 / -0.07 | 81 % | 6 % | +0.15 | — |
| X8 time running out | -0.00 / -0.00 | -0.00 / +0.00 | 61 % | 0 % | +0.28 | — |
| X9 12:00 NY sleep close | +0.01 / -0.02 | -0.01 / -0.00 | 57 % | 2 % | +0.37 | — |
| X10 news | +0.00 / -0.02 | +0.00 / -0.01 | 2 % | 10 % | +0.32 | — |

X10 news (2023 → Jan 2026, 43 A15 trades): exit before news +0.260 vs hold +0.372 — too few trades to decide; descriptive only.

**TP probability (CORE trades): share that still reach 3R before day end, from each state.** Cells are shown only with ≥ 30 trades in both periods and design/check within 10 points (frozen rule); others are marked.

15 m:

| R still to go \ hours left in the gold day | <=1h | 1-3h | 3-6h | >6h |
|---|---|---|---|---|
| <=1R to go | not shown (n 14/13) | not shown (n 16/15) | not shown (n 23/32) | **63 %** (n 82) |
| 1-2R to go | **0 %** (n 92) | **2 %** (n 142) | **8 %** (n 163) | **26 %** (n 233) |
| >2R to go | **0 %** (n 455) | **0 %** (n 575) | **1 %** (n 606) | **8 %** (n 839) |

5 m:

| R still to go \ hours left in the gold day | <=1h | 1-3h | 3-6h | >6h |
|---|---|---|---|---|
| <=1R to go | not shown (n 19/34) | not shown (n 26/48) | **33 %** (n 114) | **70 %** (n 358) |
| 1-2R to go | **0 %** (n 162) | **1 %** (n 251) | **8 %** (n 311) | **39 %** (n 725) |
| >2R to go | **0 %** (n 765) | **0 %** (n 949) | **1 %** (n 980) | **14 %** (n 2011) |

### P5 — confluence modules

**Alone, as their own signals** (H1 trend, stop 1.5 ATR, 2R, day-end exit; signal only if mean R > 0 in both periods and t ≥ 2 against random):

| timeframe | module | trades | mean R | 95 % range | design | check | t vs random | decision |
|---|---|---|---|---|---|---|---|---|
| 15 m | S1 EMA9/21 cross | 8437 | -0.153 | -0.18 … -0.12 | -0.142 | -0.115 | -1.14 | not a signal |
| 15 m | S2 real cross | 4814 | -0.156 | -0.19 … -0.12 | -0.143 | -0.122 | -2.09 | not a signal |
| 15 m | S3a RSI up 30 | 1224 | -0.149 | -0.22 … -0.07 | -0.121 | -0.140 | -0.61 | not a signal |
| 15 m | S3b RSI up 40 | 7554 | -0.166 | -0.20 … -0.14 | -0.130 | -0.141 | -2.75 | not a signal |
| 15 m | S3c RSI above 70 | 6229 | -0.103 | -0.14 … -0.07 | -0.083 | -0.057 | 0.65 | not a signal |
| 15 m | S4 MACD hist > 0 | 12817 | -0.142 | -0.16 … -0.12 | -0.136 | -0.097 | -1.52 | not a signal |
| 15 m | S5 BB wick re-entry | 12849 | -0.145 | -0.17 … -0.12 | -0.086 | -0.131 | -1.20 | not a signal |
| 15 m | S6 squeeze breakout | 4909 | -0.177 | -0.22 … -0.14 | -0.128 | -0.137 | -2.49 | not a signal |
| 15 m | S7 volume spike | 9763 | -0.147 | -0.18 … -0.12 | -0.064 | -0.126 | -0.64 | not a signal |
| 15 m | S8 VWAP bounce | 15776 | -0.168 | -0.19 … -0.15 | -0.158 | -0.113 | -4.27 | not a signal |
| 5 m | S1 EMA9/21 cross | 24055 | -0.297 | -0.31 … -0.28 | -0.259 | -0.245 | -2.74 | not a signal |
| 5 m | S2 real cross | 11207 | -0.264 | -0.29 … -0.24 | -0.225 | -0.206 | 0.49 | not a signal |
| 5 m | S3a RSI up 30 | 9811 | -0.236 | -0.26 … -0.21 | -0.171 | -0.222 | 1.61 | not a signal |
| 5 m | S3b RSI up 40 | 29725 | -0.274 | -0.29 … -0.26 | -0.224 | -0.227 | -1.32 | not a signal |
| 5 m | S3c RSI above 70 | 13822 | -0.233 | -0.26 … -0.21 | -0.211 | -0.180 | 2.40 | not a signal |
| 5 m | S4 MACD hist > 0 | 37262 | -0.260 | -0.27 … -0.25 | -0.213 | -0.206 | 1.64 | not a signal |
| 5 m | S5 BB wick re-entry | 38895 | -0.257 | -0.27 … -0.24 | -0.212 | -0.212 | 0.79 | not a signal |
| 5 m | S6 squeeze breakout | 11681 | -0.329 | -0.35 … -0.30 | -0.255 | -0.262 | -4.81 | not a signal |
| 5 m | S7 volume spike | 21331 | -0.332 | -0.35 … -0.31 | -0.259 | -0.265 | -2.12 | not a signal |
| 5 m | S8 VWAP bounce | 28033 | -0.314 | -0.33 … -0.30 | -0.286 | -0.242 | -5.37 | not a signal |

EMA 9/21 crosses on 15 m: 44 % of all crosses crossed back within 10 candles ("real" crosses: 29 %); follow-through (+1 ATR before −1 ATR) 47 % vs 46 %.
EMA 9/21 crosses on 5 m: 42 % of all crosses crossed back within 10 candles ("real" crosses: 28 %); follow-through (+1 ATR before −1 ATR) 47 % vs 49 %.

**Inside the setup, as one extra filter on A15** (decision by the frozen rule: gate = +0.05R in both periods on 15 m, keeps ≥ 40 % of trades, 5 m not worse by > 0.05; label = raises both periods otherwise):

| id | filter | A15 trades kept | A15 change (design / check) | B5 change | CORE15 change | decision |
|---|---|---|---|---|---|---|
| F1 | EMA21 held (no close below EMA21 from the pullback's start to the sweep) | 26 % | +0.02 / -0.19 | +0.00 / +0.02 | -0.00 / +0.01 | ignore |
| F2 | EMA50 held | 65 % | +0.00 / -0.15 | -0.08 / -0.09 | +0.00 / -0.04 | ignore |
| F3 | EMA 9 > 21 > 50 at the trigger | 100 % | +0.00 / +0.00 | +0.00 / +0.00 | +0.03 / -0.01 | ignore |
| F4 | RSI(14) < 30 at the sweep | 0 % | — / — | +0.97 / -0.26 | -0.10 / -0.50 | ignore |
| F5 | RSI bullish divergence at the sweep | 17 % | -0.26 / -0.09 | -0.57 / -0.35 | -0.02 / -0.07 | ignore |
| F6 | RSI >= 50 at the trigger | 100 % | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 | ignore |
| F7 | MACD histogram > 0 at the trigger | 90 % | -0.06 / +0.05 | -0.01 / -0.04 | -0.02 / +0.01 | ignore |
| F8 | sweep candle's low below the lower Bollinger band | 31 % | +0.04 / +0.05 | +0.12 / -0.12 | -0.07 / -0.04 | label |
| F9 | Bollinger squeeze at the BOS | 45 % | -0.05 / +0.02 | -0.13 / -0.18 | -0.07 / +0.06 | ignore |
| F10 | sweep-candle volume >= 1.5x its 20-candle mean | 30 % | -0.08 / +0.06 | +0.26 / +0.05 | -0.07 / -0.04 | ignore |
| F11 | relative volume at the trigger >= 1.0 | 77 % | -0.03 / +0.02 | +0.07 / -0.10 | +0.04 / +0.04 | ignore |
| F12 | sweep at or below the prior day's VAL (volume profile) | 4 % | -1.05 / +0.38 | +0.18 / +0.36 | -0.14 / +0.04 | ignore |
| F13 | trigger above the prior day's POC | 99 % | +0.00 / +0.00 | -0.01 / -0.04 | +0.01 / +0.01 | ignore |
| F14 | sweep candle closes above VWAP | 30 % | -0.22 / -0.22 | +0.01 / -0.25 | +0.13 / -0.03 | ignore |
| F15 | trigger above VWAP | 100 % | +0.00 / +0.00 | +0.00 / +0.00 | +0.00 / +0.00 | ignore |
| F16 | ADX(14) >= 20 at the sweep | 50 % | -0.16 / -0.12 | -0.08 / -0.10 | -0.11 / -0.03 | ignore |
| F17 | Choppiness Index(14) <= 61.8 at the sweep (not choppy) | 81 % | +0.03 / +0.08 | +0.03 / +0.03 | -0.01 / -0.00 | label |
| F18 | clean pullback (candle overlap below the choppy cut-off) | 68 % | +0.00 / +0.04 | +0.14 / +0.05 | +0.08 / +0.02 | label |
| F19 | D1 trend agrees | 67 % | +0.06 / +0.12 | +0.06 / -0.06 | +0.06 / +0.07 | label |
| F20 | swept low is external liquidity (prior-day low, Asia low or a $10 round number) | 34 % | -0.05 / -0.05 | +0.76 / +0.02 | -0.06 / +0.12 | ignore |
| F21 | no second sweep before the BOS (SP2's 'A+') | 69 % | +0.04 / +0.20 | -0.02 / -0.04 | +0.02 / +0.06 | label |

**SP2's own gates, each removed from A15 in turn** (it stays a gate only by the same rule):

| gate | what | A15 without it (design / check) | trades kept by it | what it adds (design / check) | decision |
|---|---|---|---|---|---|
| G2 | H4 trend agrees at the BOS | 151 · +0.267 (+0.05 … +0.48) / 203 · +0.173 (-0.01 … +0.36) | 70 % | +0.04 / +0.12 | label |
| G3 | relative volume rv6 >= 0.7 at the sweep | 164 · +0.336 (+0.12 … +0.55) / 156 · +0.257 (+0.04 … +0.47) | 79 % | -0.03 / +0.04 | ignore |
| G4 | EMA 9 > 21 > 50 at the BOS | 166 · +0.279 (+0.07 … +0.49) / 195 · +0.247 (+0.05 … +0.44) | 70 % | +0.03 / +0.05 | label |
| G6 | trigger opens 18:00-08:00 New York | 186 · +0.172 (+0.01 … +0.34) / 228 · +0.157 (+0.01 … +0.30) | 62 % | +0.14 / +0.14 | GATE |

**Bias timeframe variants (15 m):** G1 on H2: A 125 · +0.237 (-0.00 … +0.48) / 139 · +0.310 (+0.08 … +0.54); G1 on H3: A 129 · +0.256 (+0.02 … +0.49) / 147 · +0.310 (+0.09 … +0.53); G2 on D1 instead of H4: A 86 · +0.307 (+0.01 … +0.61) / 112 · +0.280 (+0.02 … +0.54). None replaces H1 / H4 under the frozen rule (changes are < +0.05 in at least one period or cut too many trades).

## 3. Final model by the frozen rules

Only G6 passed the gate rule. So the final model = SP2's setup (sweep → reclaim → BOS → higher low → trigger, H1 trend) + E3 entry + the 18:00–08:00 New York trigger window, 3R target, day-end exit. H4 (G2) and the EMA stack (G4) become labels; RV (G3) is dropped.

| model | trades | win | mean R | 95 % range | PF | worst DD (R) | longest losing run | trades / week | median stop (whole period) | median stop at today's ATR | eras > 0 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| final 15 m (Razor) | 745 | 47 % | +0.182 | +0.09 … +0.28 | 1.39 | 15.7 | 9 | 0.66 | $6.71 | $43.8 | 6/6 |
| final 5 m (Razor) | 1778 | 37 % | +0.065 | -0.01 … +0.14 | 1.10 | 47.2 | 14 | 1.57 | $4.56 | $28.9 | 5/6 |
| final 1 m (Razor) | 6941 | 28 % | -0.110 | -0.15 … -0.07 | 0.87 | 877.8 | 21 | 6.12 | $2.13 | — | 2/6 |

| timeframe | design | check | cost 1 bp | cost $0.15 | cost $0.60 | t vs random (H1 trend) | t vs random (same hours) |
|---|---|---|---|---|---|---|---|
| 15 m | 317 · +0.204 (+0.06 … +0.35) | 339 · +0.158 (+0.01 … +0.30) | +0.213 | +0.208 | +0.128 | 3.76 | 3.63 |
| 5 m | 769 · +0.091 (-0.02 … +0.20) | 834 · +0.068 (-0.04 … +0.17) | +0.109 | +0.103 | -0.012 | 2.19 | 1.88 |
| 1 m | 3125 · -0.086 (-0.15 … -0.02) | 3460 · -0.151 (-0.21 … -0.09) | -0.022 | -0.026 | -0.276 | -0.08 | -0.43 |

| timeframe | 2R | 3R | 4R | no target | breakeven after +1.5R | exit 12:00 NY |
|---|---|---|---|---|---|---|
| 15 m | +0.156 | +0.182 | +0.201 | +0.208 | +0.179 | +0.177 |
| 5 m | +0.025 | +0.065 | +0.094 | +0.105 | +0.058 | +0.063 |
| 1 m | -0.121 | -0.110 | -0.100 | +0.009 | -0.090 | -0.109 |

| timeframe | 2004-2007 | 2008-2011 | 2012-2015 | 2016-2019 | 2020-2023 | 2024-2026 |
|---|---|---|---|---|---|---|
| 15 m | +0.191 · 89 | +0.238 · 162 | +0.084 · 122 | +0.210 · 141 | +0.131 · 165 | +0.277 · 66 |
| 5 m | -0.063 · 175 | +0.017 · 379 | +0.147 · 309 | +0.051 · 349 | +0.093 · 375 | +0.116 · 191 |
| 1 m | +0.082 · 356 | +0.045 · 1295 | -0.212 · 1469 | -0.098 · 1437 | -0.201 · 1598 | -0.093 · 786 |

**Median stop by year (final model, $ per ounce):** 15 m 2018: $4.6, 2019: $4.7, 2020: $11.0, 2021: $8.9, 2022: $8.2, 2023: $8.0, 2024: $13.1, 2025: $20.5, 2026: $110.8; 5 m 2018: $2.8, 2019: $3.1, 2020: $6.9, 2021: $5.6, 2022: $5.9, 2023: $5.6, 2024: $7.6, 2025: $14.3, 2026: $35.2; 1 m 2018: $1.4, 2019: $1.5, 2020: $3.2, 2021: $2.6, 2022: $2.7, 2023: $2.3, 2024: $3.2, 2025: $6.3, 2026: $11.7. 2026 = January only.

### Labels on the final model's trades (shown on the signal, not required)

| timeframe | label | share of trades with it | with: design | with: check | without: design | without: check |
|---|---|---|---|---|---|---|
| 15 m | H4 agrees (G2) | 70 % | 240 · +0.281 (+0.11 … +0.46) | 223 · +0.231 (+0.05 … +0.41) | 77 · -0.036 (-0.30 … +0.23) | 116 · +0.018 (-0.21 … +0.25) |
| 15 m | EMA 9>21>50 at BOS (G4) | 70 % | 220 · +0.257 (+0.08 … +0.44) | 235 · +0.153 (-0.02 … +0.32) | 97 · +0.083 (-0.18 … +0.35) | 104 · +0.171 (-0.10 … +0.44) |
| 15 m | RV >= 0.7 (G3) | 78 % | 212 · +0.233 (+0.05 … +0.41) | 290 · +0.174 (+0.02 … +0.33) | 105 · +0.147 (-0.11 … +0.40) | 49 · +0.067 (-0.30 … +0.44) |
| 15 m | D1 agrees | 54 % | 181 · +0.266 (+0.06 … +0.47) | 168 · +0.256 (+0.04 … +0.47) | 136 · +0.122 (-0.09 … +0.34) | 171 · +0.062 (-0.13 … +0.25) |
| 15 m | A+ no second sweep | 67 % | 208 · +0.237 (+0.05 … +0.42) | 218 · +0.221 (+0.04 … +0.40) | 109 · +0.141 (-0.10 … +0.38) | 121 · +0.045 (-0.20 … +0.29) |
| 15 m | not choppy (CHOP <= 61.8) | 81 % | 255 · +0.202 (+0.04 … +0.37) | 272 · +0.156 (-0.01 … +0.32) | 62 · +0.213 (-0.13 … +0.56) | 67 · +0.167 (-0.16 … +0.49) |
| 15 m | clean pullback | 66 % | 214 · +0.299 (+0.12 … +0.48) | 207 · +0.184 (+0.00 … +0.37) | 103 · +0.006 (-0.24 … +0.25) | 132 · +0.118 (-0.12 … +0.36) |
| 15 m | sweep below lower Bollinger band | 33 % | 92 · +0.228 (-0.06 … +0.52) | 111 · +0.150 (-0.09 … +0.39) | 225 · +0.194 (+0.02 … +0.37) | 228 · +0.162 (-0.02 … +0.34) |
| 5 m | H4 agrees (G2) | 69 % | 519 · +0.153 (+0.02 … +0.29) | 577 · +0.087 (-0.04 … +0.21) | 250 · -0.037 (-0.22 … +0.15) | 257 · +0.025 (-0.17 … +0.22) |
| 5 m | EMA 9>21>50 at BOS (G4) | 58 % | 423 · +0.114 (-0.03 … +0.26) | 498 · +0.093 (-0.04 … +0.23) | 346 · +0.063 (-0.11 … +0.23) | 336 · +0.031 (-0.14 … +0.20) |
| 5 m | RV >= 0.7 (G3) | 80 % | 558 · +0.100 (-0.03 … +0.23) | 712 · +0.074 (-0.04 … +0.19) | 211 · +0.067 (-0.15 … +0.28) | 122 · +0.030 (-0.26 … +0.32) |
| 5 m | D1 agrees | 51 % | 381 · +0.093 (-0.06 … +0.25) | 430 · +0.033 (-0.11 … +0.18) | 388 · +0.089 (-0.06 … +0.24) | 404 · +0.105 (-0.05 … +0.26) |
| 5 m | A+ no second sweep | 68 % | 531 · +0.101 (-0.03 … +0.23) | 531 · +0.092 (-0.04 … +0.23) | 238 · +0.069 (-0.13 … +0.27) | 303 · +0.025 (-0.15 … +0.20) |
| 5 m | not choppy (CHOP <= 61.8) | 85 % | 674 · +0.105 (-0.01 … +0.22) | 682 · +0.081 (-0.04 … +0.20) | 95 · -0.009 (-0.32 … +0.30) | 152 · +0.010 (-0.25 … +0.27) |
| 5 m | clean pullback | 66 % | 504 · +0.112 (-0.02 … +0.25) | 498 · +0.016 (-0.12 … +0.15) | 265 · +0.052 (-0.14 … +0.24) | 336 · +0.144 (-0.03 … +0.31) |
| 5 m | sweep below lower Bollinger band | 47 % | 367 · +0.140 (-0.02 … +0.30) | 391 · +0.079 (-0.07 … +0.23) | 402 · +0.047 (-0.11 … +0.20) | 443 · +0.058 (-0.09 … +0.21) |

### Warnings on the final model (none qualified as an automatic exit)

| timeframe | warning | fires on | still hit 3R after it | final R if held | R if closed then | trades |
|---|---|---|---|---|---|---|
| 15 m | X1 opposite CHoCH | 53 % | 6 % | -0.15 | -0.36 | 395 |
| 15 m | X2 close below HL | 32 % | 3 % | -0.61 | -0.68 | 241 |
| 15 m | X3 liquidity revisit | 42 % | 5 % | -0.57 | -0.69 | 310 |
| 15 m | X4 H1 trend flips | 2 % | 0 % | -0.84 | -0.75 | 18 |
| 15 m | X5 gave back after +1R | 18 % | 5 % | -0.12 | -0.03 | 131 |
| 15 m | X6 RSI < 40 | 44 % | 3 % | -0.39 | -0.51 | 326 |
| 15 m | X7 stall | 85 % | 9 % | +0.23 | +0.10 | 632 |
| 15 m | X8 time running out | 46 % | 0 % | +0.53 | +0.52 | 340 |
| 15 m | X9 12:00 NY | 56 % | 3 % | +0.57 | +0.56 | 415 |
| 5 m | X1 opposite CHoCH | 72 % | 10 % | -0.27 | -0.38 | 1275 |
| 5 m | X2 close below HL | 50 % | 6 % | -0.61 | -0.71 | 895 |
| 5 m | X3 liquidity revisit | 57 % | 6 % | -0.63 | -0.75 | 1005 |
| 5 m | X4 H1 trend flips | 3 % | 4 % | -0.69 | -0.68 | 46 |
| 5 m | X5 gave back after +1R | 25 % | 15 % | +0.07 | -0.05 | 447 |
| 5 m | X6 RSI < 40 | 84 % | 11 % | -0.14 | -0.26 | 1495 |
| 5 m | X7 stall | 72 % | 15 % | +0.16 | +0.06 | 1278 |
| 5 m | X8 time running out | 23 % | 0 % | +0.59 | +0.56 | 404 |
| 5 m | X9 12:00 NY | 31 % | 5 % | +0.63 | +0.62 | 559 |

### Final model on the months SP2 never saw (Twelve Data, 2026-02-02 → 12-04; runs exactly, no volume needed)

| timeframe | trades | win | mean R | 95 % range | trades / week | median stop |
|---|---|---|---|---|---|---|
| 15 m | 32 | 53 % | +0.290 | -0.15 … +0.73 | 0.73 | $39.1 |
| 5 m | 92 | 40 % | +0.090 | -0.21 … +0.39 | 2.09 | $25.3 |

15 m trades on TD-new (Philippine traders: the date is the gold day, which starts 06:00/07:00 PHT):

| date | side | R | stop $ | exit |
|---|---|---|---|---|
| 2026-02-05 | SELL | +0.56 | 110.36 | day end |
| 2026-02-11 | BUY | +0.61 | 33.55 | day end |
| 2026-02-17 | SELL | +0.22 | 99.78 | day end |
| 2026-02-18 | SELL | -1.01 | 30.78 | stop |
| 2026-02-20 | BUY | -1.01 | 37.26 | stop |
| 2026-03-16 | SELL | -0.49 | 63.70 | day end |
| 2026-03-18 | SELL | +2.99 | 33.69 | target |
| 2026-03-19 | SELL | +0.13 | 195.35 | day end |
| 2026-04-29 | SELL | +0.60 | 39.96 | day end |
| 2026-05-14 | SELL | -1.01 | 33.09 | stop |
| 2026-05-27 | SELL | +1.03 | 36.10 | day end |
| 2026-05-28 | SELL | -1.01 | 58.18 | stop |
| 2026-06-03 | SELL | +0.15 | 48.01 | day end |
| 2026-06-08 | SELL | -0.61 | 64.74 | day end |
| 2026-06-23 | SELL | +0.51 | 56.82 | day end |
| 2026-06-25 | SELL | -1.01 | 46.92 | stop |
| 2026-07-02 | BUY | +1.21 | 43.63 | day end |
| 2026-07-08 | SELL | -0.19 | 72.13 | day end |
| 2026-07-24 | SELL | -1.01 | 27.63 | stop |
| 2026-08-06 | BUY | -1.01 | 27.22 | stop |
| 2026-08-07 | BUY | +2.15 | 36.18 | day end |
| 2026-09-02 | SELL | -1.01 | 50.53 | stop |
| 2026-09-03 | BUY | +1.04 | 27.77 | day end |
| 2026-09-18 | BUY | +0.29 | 34.03 | day end |
| 2026-09-24 | SELL | -0.32 | 33.68 | day end |
| 2026-10-16 | BUY | -0.54 | 41.51 | day end |
| 2026-10-22 | SELL | +1.30 | 43.89 | day end |
| 2026-10-30 | SELL | +2.54 | 38.26 | day end |
| 2026-11-11 | SELL | +2.48 | 22.95 | day end |
| 2026-11-16 | SELL | -0.30 | 66.73 | day end |
| 2026-11-19 | SELL | +2.99 | 23.12 | target |
| 2026-11-25 | SELL | -1.01 | 36.83 | stop |

Feed check, final model 2023-12-12 → 2026-01-30: 15 m Twelve Data 70 · +0.195, Kaggle 67 · +0.258; 5 m Twelve Data 216 · +0.210, Kaggle 197 · +0.100

## 4. Risk sizing for a small account

0.01 lot = 1 ounce, so a trade risks (stop $ + $0.30 cost) per 0.01 lot. At 1 % risk the balance must be at least 100 × (stop $ + 0.30). With $60, 1 % = $0.60, which covers a stop of $0.30 — no signal in any tested year had a stop that small, so every signal prints **SKIP** at $60 and 1 %.

| timeframe | model / data | signals | stop $ (10th / median / 90th pct) | balance for the median stop | fit at $60 | $500 | $1,000 | $2,000 | $5,000 |
|---|---|---|---|---|---|---|---|---|---|
| 15 m | final K 2024 2026 | 66 | $6.9 / $14.7 / $33.6 | $1,501 | 0 % | 0 % | 15 % | 70 % | 95 % |
| 15 m | final TD new | 32 | $27.6 / $39.1 / $71.6 | $3,941 | 0 % | 0 % | 0 % | 0 % | 69 % |
| 15 m | A K 2024 2026 | 26 | $10.9 / $17.2 / $37.3 | $1,749 | 0 % | 0 % | 8 % | 62 % | 92 % |
| 15 m | A TD new | 15 | $33.7 / $48.0 / $92.9 | $4,831 | 0 % | 0 % | 0 % | 0 % | 53 % |
| 5 m | final K 2024 2026 | 191 | $4.9 / $10.4 / $27.8 | $1,073 | 0 % | 10 % | 45 % | 81 % | 97 % |
| 5 m | final TD new | 92 | $16.7 / $25.3 / $44.5 | $2,557 | 0 % | 0 % | 0 % | 22 % | 93 % |
| 5 m | A K 2024 2026 | 77 | $5.6 / $11.3 / $32.2 | $1,162 | 0 % | 9 % | 36 % | 77 % | 97 % |
| 5 m | A TD new | 37 | $16.5 / $24.4 / $41.1 | $2,473 | 0 % | 0 % | 0 % | 22 % | 95 % |

"Fit" = share of signals whose 0.01-lot risk is within 1 % of that balance.

