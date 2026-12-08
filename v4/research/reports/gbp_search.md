# GBPUSD wider search (Addendum R): fade scalps, day trades, time-of-day effects, close-the-trade warnings

Rules frozen in `prereg_v4.md` Addendum R before any result. **Discovery** = Twelve Data GBP/USD 5-minute candles, design 2020-04-01 → 2023-07-01, check 2023-07-01 → today (already used in Addendum Q, used here to choose). **Holdout** = Oanda GBP/USD 5-minute candles 2010-01-01 → 2020-03-19, never looked at before, run **once** after the choices were fixed. Cost 0.9 pip a trade (Pepperstone Razor), stress 1.5 pip. Mean R = average result per trade in units of the stop distance, after cost. t = how far the result is from chance (≥ 2 needed in discovery, ≥ 2.6 in the holdout).

## Verdict

**Nothing passed both tests.** No family's chosen version made money in both discovery periods *and* in the untouched 2010–2020 data at the frozen thresholds, so the Signals script keeps practice marks only.

Passed discovery: none. Passed the holdout: none.

## Discovery (2020–2026): every variant

| family | variant | design trades | design mean R | check trades | check mean R | check t | mean R at 1.5 pip | passes | chosen |
|---|---|---|---|---|---|---|---|---|---|
| R1 FADE | 1R · any H1 | 9,728 | -0.111 | 9,620 | -0.150 | +0.2 (vs random) | -0.213 | no |  |
| R1 FADE | 1R · H1 with the trade | 3,396 | -0.141 | 3,352 | -0.154 | +0.2 (vs random) | -0.231 | no |  |
| R1 FADE | 1.5R · any H1 | 9,443 | -0.095 | 9,339 | -0.140 | +0.0 (vs random) | -0.200 | no |  |
| R1 FADE | 1.5R · H1 with the trade | 3,335 | -0.124 | 3,276 | -0.156 | -0.5 (vs random) | -0.223 | no |  |
| R1 FADE | 2R · any H1 | 9,287 | -0.089 | 9,217 | -0.129 | +0.2 (vs random) | -0.192 | no | ◀ |
| R1 FADE | 2R · H1 with the trade | 3,289 | -0.138 | 3,248 | -0.141 | -0.5 (vs random) | -0.223 | no |  |
| R2 BAND FADE | middle band · Asia 19-01 NY | 3,227 | -0.250 | 3,254 | -0.272 | -0.4 (vs random) | -0.434 | no |  |
| R2 BAND FADE | middle band · London+NY 02-12 NY | 5,886 | -0.123 | 6,183 | -0.176 | -0.1 (vs random) | -0.269 | no | ◀ |
| R2 BAND FADE | 1R · Asia 19-01 NY | 3,675 | -0.233 | 3,701 | -0.271 | -1.5 (vs random) | -0.419 | no |  |
| R2 BAND FADE | 1R · London+NY 02-12 NY | 6,520 | -0.150 | 6,896 | -0.199 | -0.9 (vs random) | -0.289 | no |  |
| R2 BAND FADE | 1.5R · Asia 19-01 NY | 3,663 | -0.235 | 3,687 | -0.249 | -0.4 (vs random) | -0.409 | no |  |
| R2 BAND FADE | 1.5R · London+NY 02-12 NY | 6,505 | -0.126 | 6,875 | -0.179 | +0.0 (vs random) | -0.267 | no |  |
| R3 TREND PULLBACK (day) | 1.5R, day end | 432 | -0.183 | 467 | -0.128 | -0.5 (vs random) | -0.227 | no |  |
| R3 TREND PULLBACK (day) | 2R, day end | 432 | -0.159 | 467 | -0.094 | +0.8 (vs random) | -0.198 | no |  |
| R3 TREND PULLBACK (day) | 3R, day end | 432 | -0.093 | 467 | -0.056 | +0.6 (vs random) | -0.146 | no | ◀ |
| R4 PREV-DAY BREAKOUT (day) | 1.5R, day end | 376 | -0.038 | 371 | -0.022 | +0.9 (vs random) | -0.072 | no |  |
| R4 PREV-DAY BREAKOUT (day) | 2R, day end | 376 | +0.005 | 371 | -0.012 | +0.9 (vs random) | -0.046 | no |  |
| R4 PREV-DAY BREAKOUT (day) | 3R, day end | 376 | +0.091 | 371 | +0.006 | +0.6 (vs random) | +0.007 | no | ◀ |
| R5 LONDON MOVE -> NY | same as London, exit 10:00 NY | 506 | -0.107 | 419 | -0.032 | -0.7 (vs 0) | -0.103 | no |  |
| R5 LONDON MOVE -> NY | same as London, exit 12:00 NY | 498 | -0.142 | 418 | -0.046 | -0.8 (vs 0) | -0.129 | no |  |
| R5 LONDON MOVE -> NY | same as London, exit 16:00 NY | 492 | -0.153 | 414 | +0.009 | +0.1 (vs 0) | -0.109 | no |  |
| R5 LONDON MOVE -> NY | opposite as London, exit 10:00 NY | 506 | +0.012 | 419 | -0.013 | -0.2 (vs 0) | -0.030 | no | ◀ |
| R5 LONDON MOVE -> NY | opposite as London, exit 12:00 NY | 498 | +0.049 | 418 | -0.027 | -0.4 (vs 0) | -0.016 | no |  |
| R5 LONDON MOVE -> NY | opposite as London, exit 16:00 NY | 492 | +0.085 | 414 | -0.068 | -0.9 (vs 0) | -0.015 | no |  |
| R7 FIX FLOWS | London pre-fix 1 h (short) | 829 | +0.090 | 888 | -0.081 | -1.8 (vs 0) | -0.059 | no |  |
| R7 FIX FLOWS | London pre-fix 2 h (short) | 827 | -0.029 | 888 | -0.120 | -2.2 (vs 0) | -0.136 | no |  |
| R7 FIX FLOWS | London post-fix 1 h (long) | 829 | -0.071 | 887 | -0.070 | -1.8 (vs 0) | -0.130 | no |  |
| R7 FIX FLOWS | London post-fix 2 h (long) | 829 | -0.121 | 887 | -0.061 | -1.3 (vs 0) | -0.150 | no |  |
| R7 FIX FLOWS | Tokyo pre-fix 1 h (short) | 838 | +0.048 | 886 | -0.043 | -1.6 (vs 0) | -0.059 | no | ◀ |
| R7 FIX FLOWS | Tokyo post-fix 1 h (long) | 839 | -0.007 | 891 | -0.086 | -3.5 (vs 0) | -0.108 | no |  |

### R6 hour drift (mean pips from the hour's open to its close, t in brackets)

| NY hour | design | check | holdout 2010–2020 |
|---|---|---|---|
| 00:00 | -0.07 (-0.3) | -0.02 (-0.1) | -0.08 (-0.5) |
| 01:00 | +0.47 (+1.2) | +0.00 (+0.0) | -0.02 (-0.1) |
| 02:00 | -0.04 (-0.1) | -0.06 (-0.1) | -1.10 (-3.4) |
| 03:00 | -0.03 (-0.0) | -0.20 (-0.4) | -0.30 (-0.7) |
| 04:00 | +0.21 (+0.3) | +0.43 (+1.0) | -0.30 (-0.6) |
| 05:00 | +0.27 (+0.5) | +0.62 (+1.7) | -0.02 (-0.1) |
| 06:00 | -0.90 (-1.5) | -0.78 (-2.0) | -0.15 (-0.4) |
| 07:00 | -0.32 (-0.5) | +0.08 (+0.2) | -0.79 (-2.1) |
| 08:00 | +0.04 (+0.0) | +0.58 (+0.8) | +0.22 (+0.5) |
| 09:00 | +0.27 (+0.3) | -0.01 (-0.0) | -0.33 (-0.8) |
| 10:00 | -0.00 (-0.0) | +0.29 (+0.5) | -0.23 (-0.5) |
| 11:00 | +0.87 (+1.3) | -0.08 (-0.2) | +0.57 (+1.5) |
| 12:00 | -1.02 (-2.1) | +0.00 (+0.0) | +0.38 (+1.2) |
| 13:00 | +0.19 (+0.4) | +0.17 (+0.5) | +0.26 (+1.0) |
| 14:00 | +0.46 (+0.9) | +0.11 (+0.3) | +0.08 (+0.3) |
| 15:00 | +0.57 (+1.5) | -0.08 (-0.3) | +0.52 (+2.4) |
| 16:00 | +0.31 (+1.2) | +0.82 (+4.1) | +0.21 (+1.1) |
| 17:00 | -0.00 (-0.0) | -0.16 (-0.9) | -0.34 (-1.2) |
| 18:00 | +0.51 (+1.8) | +0.04 (+0.2) | +0.31 (+1.4) |
| 19:00 | -0.51 (-1.5) | +0.02 (+0.1) | -0.54 (-2.1) |
| 20:00 | -0.54 (-0.9) | +0.49 (+1.9) | -0.23 (-1.0) |
| 21:00 | +0.20 (+0.5) | -0.42 (-1.5) | +0.52 (+2.6) |
| 22:00 | -0.25 (-0.8) | -0.07 (-0.3) | +0.21 (+0.6) |
| 23:00 | -0.18 (-0.7) | -0.03 (-0.2) | +0.04 (+0.3) |

Hours that qualified (|t| ≥ 2.5 in both discovery periods, same sign): none.

## Holdout (Oanda 2010-01-01 → 2020-03-18, run once): the chosen version of each family

| family | variant | trades | win % | mean R [95 % range] | t vs 0 | mean R at 1.5 pip | years > 0 (of 10) | holdout | decision |
|---|---|---|---|---|---|---|---|---|---|
| R1 FADE | 2R · any H1 | 28,507 | 39 | -0.088 [-0.10, -0.07] | -12.2 | -0.157 | 0 | fail | PRACTICE |
| R2 BAND FADE | middle band · London+NY 02-12 NY | 18,580 | 39 | -0.110 [-0.13, -0.09] | -10.4 | -0.204 | 0 | fail | PRACTICE |
| R3 TREND PULLBACK (day) | 3R, day end | 1,463 | 29 | -0.053 [-0.14, +0.03] | -1.2 | -0.115 | 4 | fail | PRACTICE |
| R4 PREV-DAY BREAKOUT (day) | 3R, day end | 1,143 | 39 | +0.033 [-0.05, +0.12] | +0.8 | -0.004 | 5 | fail | PRACTICE |
| R5 LONDON MOVE -> NY | opposite as London, exit 10:00 NY | 1,689 | 41 | -0.070 [-0.13, -0.01] | -2.4 | -0.100 | 4 | fail | PRACTICE |
| R7 FIX FLOWS | Tokyo pre-fix 1 h (short) | 2,619 | 46 | -0.019 [-0.06, +0.02] | -1.0 | -0.079 | 5 | fail | PRACTICE |

### Holdout by year (mean R of the chosen versions)

| family · variant | 2010 | 2011 | 2012 | 2013 | 2014 | 2015 | 2016 | 2017 | 2018 | 2019 | 2020 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| R1 FADE · 2R · any H1 | -0.03 | -0.04 | -0.12 | -0.11 | -0.12 | -0.08 | -0.08 | -0.08 | -0.13 | -0.10 | -0.12 |
| R2 BAND FADE · middle band · London+NY 02-12 NY | -0.04 | -0.04 | -0.11 | -0.16 | -0.16 | -0.09 | -0.09 | -0.12 | -0.17 | -0.08 | -0.28 |
| R3 TREND PULLBACK (day) · 3R, day end | +0.13 | -0.14 | -0.23 | -0.01 | -0.14 | +0.00 | -0.16 | +0.04 | -0.02 | +0.07 | -0.33 |
| R4 PREV-DAY BREAKOUT (day) · 3R, day end | -0.09 | +0.08 | -0.16 | +0.08 | -0.01 | -0.10 | -0.03 | +0.01 | +0.29 | +0.20 | +0.31 |
| R5 LONDON MOVE -> NY · opposite as London, exit 10:00 NY | +0.13 | -0.23 | -0.22 | -0.14 | +0.09 | +0.02 | -0.13 | -0.08 | +0.00 | -0.14 | -0.23 |
| R7 FIX FLOWS · Tokyo pre-fix 1 h (short) | +0.05 | +0.02 | +0.07 | -0.00 | -0.03 | -0.12 | +0.00 | -0.09 | -0.14 | +0.00 | +0.26 |

### Info only: Addendum Q's setups on the holdout

| setup | trades | win % | mean R | t vs 0 | years > 0 |
|---|---|---|---|---|---|
| S1 PULLBACK | 7,796 | 43 | -0.075 | -6.5 | 1 |
| S2 RALLY | 6,243 | 41 | -0.116 | -8.6 | 0 |
| S3 BREAKOUT | 2,808 | 42 | -0.095 | -4.5 | 0 |
| S4 RETEST | 1,971 | 39 | -0.196 | -7.4 | 0 |
| S5 LONDON BREAKOUT | 2,718 | 39 | -0.088 | -3.8 | 2 |
| S6 ASIAN FAKEOUT | 2,386 | 43 | -0.081 | -3.2 | 2 |
| S7 SN1 (window 18:00-08:00 NY, as frozen) | 437 | 39 | -0.036 | -0.2 (vs random) | – |
| S7 SN1 without the window | 624 | 41 | -0.041 | -0.3 (vs random) | – |

## Close-the-trade warnings (all scalp and day-trade trades pooled)

For trades where the warning fired before the normal exit: the average result of closing at that candle minus the average of holding (positive = closing was better), and how many of those trades still reached the target. CLOSE NOW needs ≥ +0.05 R in design, check and holdout.

| warning | period | warned trades | close at warning (R) | hold (R) | close − hold | still hit target | result |
|---|---|---|---|---|---|---|---|
| W1 H1 FLIP | design | 317 | -0.01 | +0.06 | -0.074 | 20 % | WATCH |
| W1 H1 FLIP | check | 308 | -0.08 | -0.05 | -0.024 | 21 % | WATCH |
| W1 H1 FLIP | holdout | 866 | -0.03 | -0.05 | +0.028 | 19 % | WATCH |
| W2 SIGNAL CANDLE BROKEN | design | 4,354 | -0.71 | -0.64 | -0.071 | 8 % | WATCH |
| W2 SIGNAL CANDLE BROKEN | check | 4,968 | -0.74 | -0.68 | -0.052 | 8 % | WATCH |
| W2 SIGNAL CANDLE BROKEN | holdout | 13,523 | -0.70 | -0.65 | -0.055 | 8 % | WATCH |
| W3 STRONG CANDLE AGAINST | design | 6,224 | -0.37 | -0.31 | -0.065 | 13 % | WATCH |
| W3 STRONG CANDLE AGAINST | check | 6,524 | -0.39 | -0.32 | -0.064 | 14 % | WATCH |
| W3 STRONG CANDLE AGAINST | holdout | 18,503 | -0.39 | -0.34 | -0.052 | 13 % | WATCH |
| W4 NO PROGRESS | design | 3,230 | -0.28 | -0.26 | -0.023 | 9 % | WATCH |
| W4 NO PROGRESS | check | 3,211 | -0.30 | -0.28 | -0.011 | 10 % | WATCH |
| W4 NO PROGRESS | holdout | 10,784 | -0.28 | -0.27 | -0.015 | 9 % | WATCH |
| W5 GAVE BACK | design | 2,478 | -0.37 | -0.27 | -0.099 | 15 % | WATCH |
| W5 GAVE BACK | check | 2,614 | -0.42 | -0.38 | -0.041 | 14 % | WATCH |
| W5 GAVE BACK | holdout | 6,969 | -0.38 | -0.32 | -0.064 | 14 % | WATCH |

