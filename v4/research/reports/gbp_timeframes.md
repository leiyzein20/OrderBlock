# GBPUSD on other timeframes — 1 m, 15 m, 30 m, 1 h, 4 h, daily (Addendum S)

Rules frozen in `research/prereg_v4.md` → Addendum S and pushed before any result was computed. Five kinds of setup, written once in candles, run on every timeframe: **T1** pullback in the trend, **T2** 20-candle breakout (trend following), **T3** fakeout fade, **T4** Bollinger-band fade, **T5** EMA50/200 cross (1 h, 4 h, daily). Costs: 0.9 pip a trade plus 0.5 pip for every night held (Wednesday ×3); stress test 1.5 pip + 1.0 pip a night. R = the trade's risk (entry to stop); +0.10 R means a tenth of the risk won per trade on average, after costs.

## Answer

**No setup on any timeframe passed both tests.** Nothing is added to the scripts as a signal.

* Setups that passed discovery: 0 of 45 .
* Chosen setups that passed the holdout on their own: 0 of 27.

## Untouched holdout — the one run of each chosen setup

| Timeframe | Setup (variant chosen in discovery) | Trades | Mean R | t | Stress R | Years > 0 | Passed discovery | Holdout | SIGNAL |
|---|---|---|---|---|---|---|---|---|---|
| 1m | T1 PULLBACK (2R) | 16170 | -0.235 | -28.2 | -0.384 | 0/3 | no | fail | – |
| 1m | T2 DONCHIAN BREAKOUT (3R / 50 candles) | 11391 | -0.269 | -18.4 | -0.416 | 0/3 | no | fail | – |
| 1m | T3 FAKEOUT FADE (2R) | 31617 | -0.227 | -36.1 | -0.393 | 0/3 | no | fail | – |
| 1m | T4 BAND FADE (middle band) | 30427 | -0.234 | -36.3 | -0.414 | 0/3 | no | fail | – |
| 15m | T1 PULLBACK (1.5R) | 8055 | -0.104 | -9.1 | -0.154 | 1/11 | no | fail | – |
| 15m | T2 DONCHIAN BREAKOUT (3R / 50 candles) | 4600 | -0.075 | -3.3 | -0.115 | 3/11 | no | fail | – |
| 15m | T3 FAKEOUT FADE (2R) | 10724 | -0.057 | -4.7 | -0.117 | 1/11 | no | fail | – |
| 15m | T4 BAND FADE (middle band) | 12173 | -0.098 | -8.0 | -0.176 | 0/11 | no | fail | – |
| 30m | T1 PULLBACK (1.5R) | 3418 | -0.054 | -3.1 | -0.089 | 2/11 | no | fail | – |
| 30m | T2 DONCHIAN BREAKOUT (trailing 10-candle low) | 2041 | -0.014 | -0.4 | -0.046 | 6/11 | no | fail | – |
| 30m | T3 FAKEOUT FADE (1.5R) | 5473 | -0.031 | -2.1 | -0.073 | 2/11 | no | fail | – |
| 30m | T4 BAND FADE (middle band) | 6372 | -0.032 | -1.8 | -0.089 | 3/11 | no | fail | – |
| 1h | T1 PULLBACK (2R) | 1969 | -0.037 | -1.5 | -0.063 | 6/11 | no | fail | – |
| 1h | T2 DONCHIAN BREAKOUT (3R / 50 candles) | 1128 | +0.034 | +0.8 | +0.007 | 6/11 | no | fail | – |
| 1h | T3 FAKEOUT FADE (1.5R) | 2472 | -0.045 | -2.2 | -0.077 | 2/11 | no | fail | – |
| 1h | T4 BAND FADE (middle band) | 3149 | -0.065 | -3.0 | -0.108 | 2/11 | no | fail | – |
| 1h | T5 EMA50/200 CROSS (until the cross back) | 349 | +0.032 | +0.4 | +0.007 | 5/11 | no | fail | – |
| 4h | T1 PULLBACK (2R) | 305 | -0.023 | -0.3 | -0.045 | 4/7 | no | fail | – |
| 4h | T2 DONCHIAN BREAKOUT (trailing 10-candle low) | 173 | -0.110 | -1.1 | -0.146 | 2/7 | no | fail | – |
| 4h | T3 FAKEOUT FADE (2R) | 487 | -0.095 | -1.7 | -0.124 | 0/7 | no | fail | – |
| 4h | T4 BAND FADE (middle band) | 545 | -0.011 | -0.1 | -0.048 | 4/7 | no | fail | – |
| 4h | T5 EMA50/200 CROSS (until the cross back) | 64 | -0.086 | -0.3 | -0.213 | 4/7 | no | fail | – |
| 1D | T1 PULLBACK (2R) | 50 | +0.185 | +1.0 | +0.152 | 4/7 | no | fail | – |
| 1D | T2 DONCHIAN BREAKOUT (trailing 10-candle low) | 34 | -0.399 | -2.4 | -0.463 | 1/7 | no | fail | – |
| 1D | T3 FAKEOUT FADE (1.5R) | 107 | -0.028 | -0.3 | -0.060 | 4/7 | no | fail | – |
| 1D | T4 BAND FADE (middle band) | 96 | +0.055 | +0.4 | +0.018 | 4/7 | no | fail | – |
| 1D | T5 EMA50/200 CROSS (until the cross back) | 14 | -0.615 | -2.0 | -0.826 | 2/6 | no | fail | – |

Holdout pass = mean R > 0, t ≥ 2.6, stress mean R ≥ 0, and mean R > 0 in at least 60 % of its years.

## Before and after costs (holdout)

Before costs = the price move alone, in R. Costs = spread + commission (0.9 pip) + swap, in R of each trade's own stop. A small stop makes the same 0.9 pip a bigger share of the risk.

| Timeframe | Setup | Median stop (pips) | Before costs (R) | Costs (R) | After costs (R) |
|---|---|---|---|---|---|
| 1m | T1 PULLBACK | 3.7 | -0.010 | -0.224 | -0.235 |
| 1m | T2 DONCHIAN BREAKOUT | 4.0 | -0.048 | -0.221 | -0.269 |
| 1m | T3 FAKEOUT FADE | 3.0 | +0.022 | -0.249 | -0.227 |
| 1m | T4 BAND FADE | 3.0 | +0.035 | -0.269 | -0.234 |
| 15m | T1 PULLBACK | 15.5 | -0.029 | -0.075 | -0.104 |
| 15m | T2 DONCHIAN BREAKOUT | 19.1 | -0.016 | -0.058 | -0.075 |
| 15m | T3 FAKEOUT FADE | 13.0 | +0.033 | -0.090 | -0.057 |
| 15m | T4 BAND FADE | 10.1 | +0.018 | -0.116 | -0.098 |
| 30m | T1 PULLBACK | 23.8 | -0.004 | -0.050 | -0.054 |
| 30m | T2 DONCHIAN BREAKOUT | 27.3 | +0.030 | -0.044 | -0.014 |
| 30m | T3 FAKEOUT FADE | 19.5 | +0.030 | -0.061 | -0.031 |
| 30m | T4 BAND FADE | 14.8 | +0.051 | -0.083 | -0.032 |
| 1h | T1 PULLBACK | 35.8 | -0.001 | -0.036 | -0.037 |
| 1h | T2 DONCHIAN BREAKOUT | 42.5 | +0.068 | -0.034 | +0.034 |
| 1h | T3 FAKEOUT FADE | 29.0 | -0.001 | -0.044 | -0.045 |
| 1h | T4 BAND FADE | 22.5 | -0.006 | -0.059 | -0.065 |
| 1h | T5 EMA50/200 CROSS | 65.0 | +0.062 | -0.030 | +0.032 |
| 4h | T1 PULLBACK | 65.0 | +0.005 | -0.028 | -0.023 |
| 4h | T2 DONCHIAN BREAKOUT | 71.0 | -0.069 | -0.040 | -0.110 |
| 4h | T3 FAKEOUT FADE | 42.4 | -0.059 | -0.037 | -0.095 |
| 4h | T4 BAND FADE | 28.3 | +0.040 | -0.051 | -0.011 |
| 4h | T5 EMA50/200 CROSS | 100.1 | +0.043 | -0.130 | -0.086 |
| 1D | T1 PULLBACK | 167.4 | +0.221 | -0.036 | +0.185 |
| 1D | T2 DONCHIAN BREAKOUT | 187.1 | -0.334 | -0.065 | -0.399 |
| 1D | T3 FAKEOUT FADE | 114.2 | +0.007 | -0.035 | -0.028 |
| 1D | T4 BAND FADE | 81.1 | +0.097 | -0.042 | +0.055 |
| 1D | T5 EMA50/200 CROSS | 266.8 | -0.403 | -0.212 | -0.615 |

## What this means in plain words

* **1-minute scalping:** every setup lost about 0.23–0.27 R a trade in 2018–2020. Before costs they were close to zero (-0.01, -0.05, +0.02, +0.03 R); the 0.9-pip cost is about a quarter of a 3–4 pip stop, so costs alone sink it.
* **15-minute to 1-hour:** smaller losses, still not an edge. The best holdout result was the 1-hour breakout with a 3R target (+0.034 R, t +0.8) — a result that size happens by luck often.
* **4-hour:** the breakout with a trailing exit looked good in discovery (+0.095 R and +0.303 R) but it did not beat random entries clearly enough (t +1.4, needs 2.0) and in 2020–2026 it lost (-0.110 R).
* **Daily:** too few trades to tell (about 1 a month or fewer), and the median stops are 81–267 pips.
* **Money:** on 1-hour candles and above, one trade at the smallest lot (0.01) risks 3.7–44.5 % of a $60 account. 1 % risk would need a lot smaller than 0.01, which the broker does not allow.

## Discovery — every variant

Cells: trades · mean R. Random t = the check period against random entries with the same stops, targets, exits, session and trend state (needs ≥ 2.0). Stress = design + check at 1.5 pip + 1.0 pip a night. ✓ = the variant chosen for the holdout (best of design and check, the worse of the two counts).

### 1m — discovery: Oanda 1-minute; holdout: Oanda 1-minute

| Setup | Variant | Design | Check | Random t (check) | Stress R | Trades a month | Median stop (pips) | Nights held | Pass |
|---|---|---|---|---|---|---|---|---|---|
| T1 PULLBACK | 1.5R | 36392 · -0.221 | 22362 · -0.242 | -6.3 | -0.366 | 621.1 | 4.4 | 0.00 | – |
| T1 PULLBACK | ✓ 2R | 35875 · -0.212 | 22065 · -0.233 | -5.4 | -0.357 | 612.8 | 4.4 | 0.00 | – |
| T2 DONCHIAN BREAKOUT | trailing 10-candle low | 25317 · -0.270 | 14963 · -0.265 | -2.7 | -0.408 | 415.6 | 4.4 | 0.00 | – |
| T2 DONCHIAN BREAKOUT | ✓ 3R / 50 candles | 26452 · -0.265 | 15572 · -0.264 | -4.9 | -0.401 | 432.5 | 4.6 | 0.00 | – |
| T3 FAKEOUT FADE | 1.5R | 70991 · -0.176 | 43412 · -0.207 | +0.5 | -0.343 | 1205.7 | 3.3 | 0.00 | – |
| T3 FAKEOUT FADE | ✓ 2R | 70927 · -0.164 | 43361 · -0.199 | +1.5 | -0.332 | 1204.3 | 3.3 | 0.00 | – |
| T4 BAND FADE | ✓ middle band | 72584 · -0.174 | 42878 · -0.200 | +5.6 | -0.356 | 1190.9 | 3.0 | 0.00 | – |

### 15m — discovery: Twelve Data; holdout: Oanda

| Setup | Variant | Design | Check | Random t (check) | Stress R | Trades a month | Median stop (pips) | Nights held | Pass |
|---|---|---|---|---|---|---|---|---|---|
| T1 PULLBACK | ✓ 1.5R | 2391 · -0.090 | 2569 · -0.116 | -0.6 | -0.158 | 62.2 | 11.9 | 0.08 | – |
| T1 PULLBACK | 2R | 2347 · -0.093 | 2523 · -0.116 | -0.6 | -0.160 | 61.1 | 11.9 | 0.09 | – |
| T2 DONCHIAN BREAKOUT | trailing 10-candle low | 1444 · -0.165 | 1488 · -0.078 | +0.3 | -0.167 | 36.0 | 13.6 | 0.22 | – |
| T2 DONCHIAN BREAKOUT | ✓ 3R / 50 candles | 1507 · -0.142 | 1619 · -0.096 | -0.4 | -0.164 | 39.2 | 14.1 | 0.26 | – |
| T3 FAKEOUT FADE | 1.5R | 3738 · -0.061 | 4038 · -0.125 | +0.0 | -0.165 | 97.8 | 9.0 | 0.04 | – |
| T3 FAKEOUT FADE | ✓ 2R | 3737 · -0.044 | 4038 · -0.120 | +0.1 | -0.154 | 97.8 | 9.0 | 0.05 | – |
| T4 BAND FADE | ✓ middle band | 4059 · -0.106 | 4307 · -0.162 | +0.1 | -0.231 | 104.3 | 6.4 | 0.03 | – |

### 30m — discovery: Twelve Data; holdout: Oanda

| Setup | Variant | Design | Check | Random t (check) | Stress R | Trades a month | Median stop (pips) | Nights held | Pass |
|---|---|---|---|---|---|---|---|---|---|
| T1 PULLBACK | ✓ 1.5R | 1091 · -0.042 | 1131 · -0.082 | -0.6 | -0.100 | 27.4 | 17.3 | 0.14 | – |
| T1 PULLBACK | 2R | 1072 · -0.028 | 1106 · -0.084 | -0.7 | -0.095 | 26.8 | 17.3 | 0.16 | – |
| T2 DONCHIAN BREAKOUT | ✓ trailing 10-candle low | 709 · -0.096 | 697 · +0.072 | +1.2 | -0.050 | 16.9 | 19.7 | 0.48 | – |
| T2 DONCHIAN BREAKOUT | 3R / 50 candles | 714 · -0.109 | 746 · +0.012 | +0.9 | -0.082 | 18.1 | 20.1 | 0.42 | – |
| T3 FAKEOUT FADE | ✓ 1.5R | 2020 · -0.068 | 2038 · -0.102 | -0.1 | -0.135 | 49.4 | 13.2 | 0.13 | – |
| T3 FAKEOUT FADE | 2R | 2020 · -0.057 | 2038 · -0.116 | -0.8 | -0.137 | 49.4 | 13.2 | 0.14 | – |
| T4 BAND FADE | ✓ middle band | 2216 · -0.109 | 2300 · -0.144 | -0.9 | -0.198 | 55.7 | 9.7 | 0.12 | – |

### 1h — discovery: Twelve Data; holdout: Oanda

| Setup | Variant | Design | Check | Random t (check) | Stress R | Trades a month | Median stop (pips) | Nights held | Pass |
|---|---|---|---|---|---|---|---|---|---|
| T1 PULLBACK | 1.5R | 609 · -0.038 | 687 · -0.076 | -1.0 | -0.087 | 16.6 | 24.7 | 0.38 | – |
| T1 PULLBACK | ✓ 2R | 596 · -0.040 | 675 · -0.073 | -0.6 | -0.087 | 16.3 | 24.6 | 0.41 | – |
| T2 DONCHIAN BREAKOUT | trailing 10-candle low | 386 · -0.021 | 389 · +0.052 | +0.9 | -0.017 | 9.4 | 29.8 | 0.98 | – |
| T2 DONCHIAN BREAKOUT | ✓ 3R / 50 candles | 390 · -0.008 | 410 · -0.005 | +0.7 | -0.037 | 9.9 | 30.0 | 0.91 | – |
| T3 FAKEOUT FADE | ✓ 1.5R | 876 · -0.024 | 909 · -0.007 | +2.1 | -0.054 | 22.0 | 20.7 | 0.43 | – |
| T3 FAKEOUT FADE | 2R | 876 · -0.053 | 909 · -0.005 | +1.6 | -0.069 | 22.0 | 20.7 | 0.49 | – |
| T4 BAND FADE | ✓ middle band | 1016 · -0.025 | 1047 · -0.061 | +0.8 | -0.099 | 25.4 | 15.6 | 0.39 | – |
| T5 EMA50/200 CROSS | ✓ until the cross back | 123 · -0.098 | 125 · -0.017 | -0.2 | -0.085 | 3.0 | 47.5 | 1.76 | – |

### 4h — discovery: Oanda + Twelve Data; holdout: Oanda + Twelve Data

| Setup | Variant | Design | Check | Random t (check) | Stress R | Trades a month | Median stop (pips) | Nights held | Pass |
|---|---|---|---|---|---|---|---|---|---|
| T1 PULLBACK | 1.5R | 290 · -0.028 | 271 · -0.109 | -1.2 | -0.084 | 3.1 | 70.3 | 1.68 | – |
| T1 PULLBACK | ✓ 2R | 284 · -0.012 | 269 · -0.063 | -0.2 | -0.055 | 3.1 | 71.1 | 1.79 | – |
| T2 DONCHIAN BREAKOUT | ✓ trailing 10-candle low | 167 · +0.095 | 171 · +0.303 | +1.4 | +0.165 | 2.0 | 79.6 | 5.34 | – |
| T2 DONCHIAN BREAKOUT | 3R / 50 candles | 182 · -0.039 | 195 · +0.134 | +1.4 | +0.018 | 2.3 | 80.0 | 5.00 | – |
| T3 FAKEOUT FADE | 1.5R | 473 · +0.051 | 449 · -0.082 | -0.9 | -0.034 | 5.2 | 48.1 | 0.99 | – |
| T3 FAKEOUT FADE | ✓ 2R | 473 · +0.084 | 449 · -0.065 | -0.4 | -0.010 | 5.2 | 48.1 | 1.12 | – |
| T4 BAND FADE | ✓ middle band | 583 · -0.085 | 609 · -0.111 | -1.1 | -0.126 | 7.0 | 31.4 | 0.75 | – |
| T5 EMA50/200 CROSS | ✓ until the cross back | 75 · -0.011 | 79 · -0.115 | -0.1 | -0.158 | 0.9 | 126.6 | 23.00 | – |

### 1D — discovery: Oanda + Twelve Data; holdout: Oanda + Twelve Data

| Setup | Variant | Design | Check | Random t (check) | Stress R | Trades a month | Median stop (pips) | Nights held | Pass |
|---|---|---|---|---|---|---|---|---|---|
| T1 PULLBACK | 1.5R | 61 · -0.226 | 69 · -0.034 | -0.3 | -0.149 | 0.8 | 186.6 | 9.26 | – |
| T1 PULLBACK | ✓ 2R | 60 · -0.195 | 68 · +0.011 | +0.2 | -0.113 | 0.8 | 185.7 | 10.22 | – |
| T2 DONCHIAN BREAKOUT | ✓ trailing 10-candle low | 26 · +0.006 | 38 · -0.377 | -1.4 | -0.279 | 0.4 | 222.8 | 23.97 | – |
| T2 DONCHIAN BREAKOUT | 3R / 50 candles | 27 · +0.112 | 38 · -0.418 | -1.7 | -0.261 | 0.4 | 219.9 | 26.82 | – |
| T3 FAKEOUT FADE | ✓ 1.5R | 83 · +0.009 | 107 · +0.086 | +1.1 | +0.026 | 1.2 | 114.9 | 6.35 | – |
| T3 FAKEOUT FADE | 2R | 83 · -0.034 | 107 · +0.089 | +0.9 | +0.004 | 1.2 | 114.9 | 7.49 | – |
| T4 BAND FADE | ✓ middle band | 87 · -0.218 | 112 · +0.119 | +1.0 | -0.061 | 1.3 | 87.7 | 4.29 | – |
| T5 EMA50/200 CROSS | ✓ until the cross back | 9 · -0.890 | 11 · +0.332 | +1.2 | -0.465 | 0.1 | 295.1 | 217.00 | – |

## Money check for the chosen setups (holdout period, $60 balance)

0.01 lot = $0.10 a pip, the smallest size. Risk at 0.01 lot uses the median stop; 1 % risk of $60 = $0.60.

| Timeframe | Setup | Trades a month | Median stop | Risk at 0.01 lot | % of $60 | Lot for 1 % risk | $ a month at 0.01 lot | Worst drawdown at 0.01 lot | Longest losing run |
|---|---|---|---|---|---|---|---|---|---|
| 1m | T1 | 609.2 | 3.7 pips | $0.37 | 0.6 % | 0.016 | $-60.64 | $1624.77 | 25 |
| 1m | T2 | 429.1 | 4.0 pips | $0.40 | 0.7 % | 0.015 | $-47.10 | $1320.25 | 21 |
| 1m | T3 | 1191.1 | 3.0 pips | $0.30 | 0.5 % | 0.020 | $-100.02 | $2668.89 | 17 |
| 1m | T4 | 1146.3 | 3.0 pips | $0.30 | 0.5 % | 0.020 | $-91.96 | $2447.96 | 17 |
| 15m | T1 | 65.7 | 15.5 pips | $1.55 | 2.6 % | 0.004 | $-9.69 | $1219.31 | 17 |
| 15m | T2 | 37.5 | 19.1 pips | $1.91 | 3.2 % | 0.003 | $-5.62 | $789.91 | 25 |
| 15m | T3 | 87.5 | 13.0 pips | $1.30 | 2.2 % | 0.005 | $-4.25 | $576.63 | 19 |
| 15m | T4 | 99.3 | 10.1 pips | $1.01 | 1.7 % | 0.006 | $-10.06 | $1267.68 | 18 |
| 30m | T1 | 27.9 | 23.8 pips | $2.38 | 4.0 % | 0.003 | $-2.59 | $406.73 | 12 |
| 30m | T2 | 16.7 | 27.3 pips | $2.73 | 4.5 % | 0.002 | $-1.72 | $426.87 | 25 |
| 30m | T3 | 44.7 | 19.5 pips | $1.95 | 3.3 % | 0.003 | $-0.73 | $185.02 | 13 |
| 30m | T4 | 52.0 | 14.8 pips | $1.48 | 2.5 % | 0.004 | $-2.12 | $291.91 | 20 |
| 1h | T1 | 16.1 | 35.8 pips | $3.58 | 6.0 % | 0.002 | $-1.60 | $413.33 | 11 |
| 1h | T2 | 9.2 | 42.5 pips | $4.25 | 7.1 % | 0.001 | $+0.72 | $267.70 | 12 |
| 1h | T3 | 20.2 | 29.0 pips | $2.90 | 4.8 % | 0.002 | $-1.70 | $273.45 | 13 |
| 1h | T4 | 25.7 | 22.5 pips | $2.25 | 3.7 % | 0.003 | $-2.91 | $357.68 | 10 |
| 1h | T5 | 2.8 | 65.0 pips | $6.50 | 10.8 % | 0.001 | $-0.23 | $166.85 | 8 |
| 4h | T1 | 3.8 | 65.0 pips | $6.50 | 10.8 % | 0.001 | $-0.40 | $182.56 | 6 |
| 4h | T2 | 2.2 | 71.0 pips | $7.10 | 11.8 % | 0.001 | $-2.33 | $203.37 | 12 |
| 4h | T3 | 6.1 | 42.4 pips | $4.24 | 7.1 % | 0.001 | $-2.81 | $252.57 | 11 |
| 4h | T4 | 6.8 | 28.3 pips | $2.83 | 4.7 % | 0.002 | $-0.16 | $90.03 | 13 |
| 4h | T5 | 0.8 | 100.1 pips | $10.01 | 16.7 % | 0.001 | $-0.72 | $182.92 | 10 |
| 1D | T1 | 0.6 | 167.4 pips | $16.74 | 27.9 % | 0.000 | $+1.80 | $94.75 | 3 |
| 1D | T2 | 0.4 | 187.1 pips | $18.71 | 31.2 % | 0.000 | $-3.14 | $271.50 | 5 |
| 1D | T3 | 1.3 | 114.2 pips | $11.42 | 19.0 % | 0.001 | $+0.02 | $159.45 | 6 |
| 1D | T4 | 1.2 | 81.1 pips | $8.11 | 13.5 % | 0.001 | $+1.57 | $78.07 | 8 |
| 1D | T5 | 0.2 | 266.8 pips | $26.68 | 44.5 % | 0.000 | $-2.98 | $251.92 | 6 |

## Data

| Timeframe | Source | Candles | First | Last | Periods |
|---|---|---|---|---|---|
| 1m | Oanda 1-minute | 3,813,760 | 2009-06-01 00:00 | 2020-05-14 07:59 | design 2010-01-01 → 2015-01-01; check 2015-01-01 → 2018-01-01; holdout 2018-01-01 → 2020-03-19 |
| 15m | Twelve Data | 166,328 | 2020-03-18 15:00 | 2026-12-08 10:30 | design 2020-04-01 → 2023-07-01; check 2023-07-01 → 2026-12-09 |
| 15m | Oanda | 282,612 | 2009-01-01 20:00 | 2020-05-14 07:45 | holdout 2010-01-01 → 2020-03-19 |
| 30m | Twelve Data | 83,214 | 2020-03-18 15:00 | 2026-12-08 10:30 | design 2020-04-01 → 2023-07-01; check 2023-07-01 → 2026-12-09 |
| 30m | Oanda | 141,335 | 2009-01-01 20:00 | 2020-05-14 07:30 | holdout 2010-01-01 → 2020-03-19 |
| 1h | Twelve Data | 41,628 | 2020-03-18 15:00 | 2026-12-08 10:00 | design 2020-04-01 → 2023-07-01; check 2023-07-01 → 2026-12-09 |
| 1h | Oanda | 70,680 | 2009-01-01 20:00 | 2020-05-14 07:00 | holdout 2010-01-01 → 2020-03-19 |
| 4h | Oanda + Twelve Data | 34,158 | 2005-01-02 22:00 | 2026-12-08 10:00 | design 2006-01-01 → 2013-01-01; check 2013-01-01 → 2020-03-19; holdout 2020-04-01 → 2026-12-09 |
| 1D | Oanda + Twelve Data | 5,706 | 2005-01-02 22:00 | 2026-12-07 22:00 | design 2006-01-01 → 2013-01-01; check 2013-01-01 → 2020-03-19; holdout 2020-04-01 → 2026-12-09 |

Period end dates are exclusive. 15 m / 30 m / 1 h: discovery on Twelve Data 2020–2026, holdout on Oanda 2010–2020 (as Addendum R). 4 h / daily: Oanda to 18 Mar 2020 then Twelve Data, so the holdout is the most recent years. 1 m: Oanda only.

## Engine checks

| Timeframe | Trades re-simulated by a plain loop | Mismatches | Higher-timeframe candle not yet closed | Swap-night mismatches | T1 / T3 entries recomputed | Differences |
|---|---|---|---|---|---|---|
| 1m | 280 | 0 | 0 / 300 | 0 | 262 / 283 | 0 / 0 |
| 15m | 280 | 0 | 0 / 300 | 0 | 436 / 284 | 0 / 0 |
| 30m | 280 | 0 | 0 / 300 | 0 | 365 / 306 | 0 / 0 |
| 1h | 320 | 0 | 0 / 300 | 0 | 309 / 257 | 0 / 0 |
| 4h | 320 | 0 | 0 / 300 | 0 | 137 / 115 | 0 / 0 |
| 1D | 316 | 0 | 0 / 300 | 0 | 233 / 151 | 0 / 0 |

Details fixed before the run (see the module docstring of `run_gbp3.py`): stops fill at the open when price gaps beyond them; T3 uses the most recent break; T4's target is the middle band at entry; T5's random entries come from its own EMA50-above-EMA200 regime; swap is charged for rollovers after entry up to the exit candle's open. The swap of 0.5 pip a night is an assumption — Pepperstone's live GBPUSD swap could not be read.
