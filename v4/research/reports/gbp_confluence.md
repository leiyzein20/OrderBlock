# GBPUSD confluence search — every listed setup, alone and combined (Addendum T)

Rules frozen in `research/prereg_v4.md` → Addendum T and pushed before any result. 27 entry triggers × (no confluence, one, or two of 17 confluences) × 4 exits on 5 m, 15 m, 1 h and 4 h — **66,528 combinations** — plus two models that use all confluences at once (a confluence count and a ridge regression). Costs: 0.9 pip a trade + 0.5 pip a night held (stress 1.5 + 1.0). R = the trade's risk.

## Answer

**Nothing passed all three stages.** No signal is added to the scripts.

* Stage 1 (design): the best 50 per timeframe and data track — 369 combinations — went on.
* Luck gauge: of those 369 best-looking combinations, **144 (39 %) were still positive in the check period** — a coin flip would give about 50 %.
* Stage 2 (check, with random entries): 2 passed.
* Stage 3 (untouched holdout, once): 2 run, 0 passed.

## Holdout runs

| Timeframe | Track | Setup | Trades | Mean R | t | Stress R | Years > 0 | Pass |
|---|---|---|---|---|---|---|---|---|
| 4h | price | PINBAR + F8 near support + F15 ADX<20 · X3 3R | 131 | -0.205 | -1.5 | -0.246 | 2/7 | fail |
| 15m | volume | RSI_OS + F8 near support + F17 volume>=1.5x · X2 2R | 302 | -0.142 | -2.0 | -0.182 | 0/3 | fail |

## Closest misses (positive in both discovery periods, best check t; one per trigger and timeframe)

| Timeframe | Track | Combination | Design | Check | t (check) | Random t | Why it stopped |
|---|---|---|---|---|---|---|---|
| 4h | price | PINBAR + F8 near support + F15 ADX<20 · X3 3R | 144 · +0.335 | 112 · +0.405 | +2.3 | +2.1 | holdout -0.205 R (131 trades) |
| 15m | volume | RSI_OS + F8 near support + F17 volume>=1.5x · X2 2R | 653 · +0.091 | 352 · +0.161 | +2.3 | +3.0 | holdout -0.142 R (302 trades) |
| 4h | volume | VA_REENTRY + F10 strong bull candle + F17 volume>=1.5x · X2 2R | 58 · +0.424 | 31 · +0.489 | +2.1 | +1.7 | only 31 check trades (needs 50); not clearly better than random entries |
| 1h | volume | VOL_BO + F11 London/NY hours + F14 ADX>=25 · X1 1.5R | 362 · +0.097 | 186 · +0.100 | +1.6 | +1.9 | check t < 2; not clearly better than random entries |
| 5m | price | ENGULF + F11 London/NY hours + F13 in FVG/order block · X4 trailing | 485 · +0.025 | 515 · +0.208 | +1.5 | +2.2 | check t < 2 |
| 1h | price | BB_REENTRY + F5 RSI<=40 lately + F16 sweep lately · X3 3R | 569 · +0.086 | 557 · +0.089 | +1.3 | +2.0 | check t < 2 |

## What this means in plain words

* **5-minute:** not one of the thousands of 5-minute combinations reached design t ≥ 2 — after the 0.9-pip cost, nothing on 5-minute candles came close.
* **Most best-looking combinations were luck:** of the 369 best in the design period, 144 (39 %) stayed positive in the check period — worse than a coin flip. Real edges would mostly stay positive. (The 4-hour volume list stayed positive more often, but most of its rows are the same 80 %-rule trades with confluences that hardly change them.)
* **All confluences together:** the ridge model learned to avoid the worst trades (on 5-minute it beat random picks clearly, t +10.7) but its trades still lost (-0.068 R in check). The confluence count (trade only when 8–10 confluences agree) lost on every timeframe.
* **Closest misses** (table above) were positive in both periods but on too few trades to tell them from luck. The two that passed the check stage lost on the untouched data.

## Your list → what was tested

| You listed | Tested as |
|---|---|
| Support / resistance | SR_BOUNCE (trigger), F8 near support; Addendum R1 level fades |
| Counter-trendline | TL_BREAK |
| Trendlines and channels | TL_BOUNCE, CHANNEL |
| Candlestick patterns | ENGULF, PINBAR, INSIDE_BO, MORNSTAR; F10 strong candle |
| EMA 9 / 50 | EMA9_50 cross; F3 EMA9 > EMA50; F2 / F4 price vs EMA 50 / 200 |
| Bollinger bands | BB_REENTRY, BB_SQUEEZE_BO; F9; Addendum R2 / S T4 |
| MACD | MACD_X, MACD_DIV; F7 |
| RSI convergence / divergence | RSI_DIV; F12 |
| Oversold / overbought | RSI_OS; F5, F6 |
| Breakout strategy | DONCH_BO, BB_SQUEEZE_BO; Addenda Q / S |
| Reversal patterns | DOUBLE_BOTTOM, MORNSTAR, ENGULF, PINBAR |
| FVG | FVG_RET; F13 |
| Order block | OB_RET; F13 |
| Volume profile / POC | POC_BOUNCE, VAL_BOUNCE, VA_REENTRY (80 % rule) |
| Volume / session volume | VOL_BO, VOL_CLIMAX; F17; F11 session |
| Wyckoff | SPRING |
| Liquidity sweep | SWEEP; F16; Addendum Q S6 Asian fakeout |
| Break and retest | BREAK_RETEST; Addendum Q S4 |
| Trend | F1 higher-timeframe trend, F14 / F15 ADX |

## Combined models (all confluences at once)

| Timeframe | Model | Design | Check | t (check) | Random t | Stress R | Stage 2 |
|---|---|---|---|---|---|---|---|
| 5m | count ≥ 10 | 6013 · -0.156 | 6061 · -0.162 | -10.0 | +2.7 | -0.241 | – |
| 5m | ridge, top 10 % | 7585 · -0.045 | 8022 · -0.068 | -5.3 | +10.7 | -0.104 | – |
| 15m | count ≥ 10 | 2810 · -0.086 | 2898 · -0.102 | -4.4 | +2.3 | -0.148 | – |
| 15m | ridge, top 10 % | 2699 · -0.000 | 2865 · -0.077 | -3.5 | +3.7 | -0.074 | – |
| 1h | count ≥ 10 | 911 · -0.035 | 892 · -0.034 | -0.9 | +1.4 | -0.065 | – |
| 1h | ridge, top 10 % | 739 · +0.142 | 759 · -0.081 | -1.8 | +0.2 | -0.006 | – |
| 4h | count ≥ 8 | 1119 · -0.026 | 1186 · -0.063 | -1.7 | +0.2 | -0.070 | – |
| 4h | ridge, top 10 % | 498 · +0.126 | 586 · -0.044 | -0.9 | +0.5 | +0.009 | – |

## Stage 1 → stage 2, per timeframe and track

| Timeframe | Track | Data | Combinations | With enough trades | Design t ≥ 2 | Shortlist still > 0 in check | Passed stage 2 |
|---|---|---|---|---|---|---|---|
| 5m | price | Twelve Data | 12,056 | 7,844 | 0 | 2 / 50 | 0 |
| 5m | volume | Oanda (tick volume) | 4,576 | 2,572 | 0 | 2 / 19 | 0 |
| 15m | price | Twelve Data | 12,056 | 7,005 | 1 | 2 / 50 | 0 |
| 15m | volume | Oanda (tick volume) | 4,576 | 2,616 | 0 | 28 / 50 | 1 |
| 1h | price | Twelve Data | 12,056 | 6,205 | 1 | 23 / 50 | 0 |
| 1h | volume | Oanda (tick volume) | 4,576 | 2,564 | 11 | 28 / 50 | 0 |
| 4h | price | Oanda + Twelve Data | 12,056 | 6,330 | 44 | 16 / 50 | 1 |
| 4h | volume | Oanda (tick volume) | 4,576 | 2,239 | 42 | 43 / 50 | 0 |

With thousands of combinations, a few hundred reach design t ≥ 2 by luck alone (about 2–3 % would with no edge at all); the check period shows whether they keep it.

### 5m · price track — the 15 best in design and what happened in check

| Combination | Design | Check | t (check) | Random t | Stress R | Stage 2 |
|---|---|---|---|---|---|---|
| BB_SQUEEZE_BO + F8 near support + F11 London/NY hours · X2 2R | 329 · +0.083 | 449 · -0.165 | -2.6 | -0.9 | -0.138 | – |
| BB_SQUEEZE_BO + F10 strong bull candle + F11 London/NY hours · X2 2R | 448 · +0.055 | 644 · -0.202 | -3.9 | -1.4 | -0.176 | – |
| MACD_DIV + F11 London/NY hours + F16 sweep lately · X4 trailing | 957 · +0.068 | 1023 · -0.127 | -2.2 | -0.3 | -0.107 | – |
| MACD_DIV + F7 MACD hist rising + F11 London/NY hours · X4 trailing | 881 · +0.046 | 931 · -0.042 | -0.7 | +1.0 | -0.063 | – |
| BB_SQUEEZE_BO + F6 RSI>=50 + F11 London/NY hours · X2 2R | 477 · +0.044 | 686 · -0.187 | -3.7 | -1.6 | -0.172 | – |
| MACD_DIV + F9 lower band touched + F11 London/NY hours · X2 2R | 355 · +0.048 | 336 · -0.027 | -0.4 | +1.5 | -0.070 | – |
| MACD_DIV + F9 lower band touched + F11 London/NY hours · X4 trailing | 356 · +0.099 | 336 · -0.088 | -0.8 | +0.2 | -0.073 | – |
| BB_SQUEEZE_BO + F7 MACD hist rising + F11 London/NY hours · X2 2R | 479 · +0.039 | 688 · -0.191 | -3.7 | -2.1 | -0.177 | – |
| BB_SQUEEZE_BO + F11 London/NY hours · X2 2R | 479 · +0.039 | 688 · -0.191 | -3.7 | -1.4 | -0.177 | – |
| BB_SQUEEZE_BO + F2 close>EMA50 + F11 London/NY hours · X2 2R | 451 · +0.039 | 650 · -0.200 | -3.9 | -1.5 | -0.181 | – |
| MACD_DIV + F11 London/NY hours · X4 trailing | 1158 · +0.046 | 1217 · -0.085 | -1.5 | +0.2 | -0.099 | – |
| MACD_DIV + F9 lower band touched + F14 ADX>=25 · X2 2R | 345 · +0.043 | 316 · -0.125 | -1.7 | +0.1 | -0.137 | – |
| BB_SQUEEZE_BO + F10 strong bull candle + F11 London/NY hours · X1 1.5R | 449 · +0.033 | 645 · -0.236 | -5.1 | -2.4 | -0.205 | – |
| DONCH_BO + F11 London/NY hours + F13 in FVG/order block · X3 3R | 333 · +0.034 | 423 · -0.122 | -2.3 | -1.6 | -0.091 | – |
| MACD_DIV + F10 strong bull candle + F11 London/NY hours · X4 trailing | 462 · +0.043 | 517 · -0.142 | -2.1 | -0.9 | -0.111 | – |

### 5m · volume track — the 15 best in design and what happened in check

| Combination | Design | Check | t (check) | Random t | Stress R | Stage 2 |
|---|---|---|---|---|---|---|
| RSI_DIV + F17 volume>=1.5x · X2 2R | 405 · +0.045 | 229 · -0.125 | -1.6 | +0.1 | -0.092 | – |
| RSI_DIV + F12 RSI divergence lately + F17 volume>=1.5x · X2 2R | 405 · +0.045 | 229 · -0.125 | -1.6 | +0.5 | -0.092 | – |
| SWEEP + F13 in FVG/order block + F17 volume>=1.5x · X4 trailing | 511 · +0.067 | 275 · -0.237 | -1.4 | -0.2 | -0.162 | – |
| RSI_DIV + F8 near support + F17 volume>=1.5x · X2 2R | 350 · +0.029 | 196 · -0.084 | -1.0 | +0.3 | -0.085 | – |
| RSI_DIV + F8 near support + F17 volume>=1.5x · X3 3R | 350 · +0.033 | 196 · -0.131 | -1.4 | -0.5 | -0.101 | – |
| VAL_BOUNCE + F1 higher-TF trend + F15 ADX<20 · X3 3R | 321 · +0.038 | 169 · -0.343 | -2.9 | -1.2 | -0.223 | – |
| MACD_DIV + F7 MACD hist rising + F17 volume>=1.5x · X2 2R | 505 · +0.019 | 300 · +0.007 | +0.1 | +1.5 | -0.050 | – |
| RSI_DIV + F12 RSI divergence lately + F17 volume>=1.5x · X1 1.5R | 405 · +0.017 | 229 · -0.147 | -2.1 | +0.1 | -0.117 | – |
| RSI_DIV + F17 volume>=1.5x · X1 1.5R | 405 · +0.017 | 229 · -0.147 | -2.1 | -0.2 | -0.117 | – |
| RSI_DIV + F17 volume>=1.5x · X3 3R | 405 · +0.021 | 229 · -0.157 | -1.8 | -0.5 | -0.119 | – |
| RSI_DIV + F12 RSI divergence lately + F17 volume>=1.5x · X3 3R | 405 · +0.021 | 229 · -0.157 | -1.8 | -0.3 | -0.119 | – |
| POC_BOUNCE + F15 ADX<20 + F17 volume>=1.5x · X3 3R | 489 · +0.021 | 248 · -0.318 | -3.3 | -1.2 | -0.209 | – |
| BB_REENTRY + F14 ADX>=25 + F17 volume>=1.5x · X3 3R | 2583 · +0.007 | 1517 · -0.024 | -0.6 | +2.1 | -0.093 | – |
| RSI_DIV + F16 sweep lately + F17 volume>=1.5x · X2 2R | 352 · +0.014 | 198 · -0.123 | -1.4 | -0.5 | -0.108 | – |
| MACD_DIV + F11 London/NY hours + F17 volume>=1.5x · X2 2R | 378 · +0.013 | 212 · +0.028 | +0.3 | +1.4 | -0.046 | – |

### 15m · price track — the 15 best in design and what happened in check

| Combination | Design | Check | t (check) | Random t | Stress R | Stage 2 |
|---|---|---|---|---|---|---|
| BB_REENTRY + F6 RSI>=50 + F8 near support · X3 3R | 218 · +0.230 | 226 · -0.282 | -3.1 | -2.4 | -0.084 | – |
| BB_REENTRY + F6 RSI>=50 + F8 near support · X2 2R | 218 · +0.176 | 226 · -0.270 | -3.3 | -1.8 | -0.104 | – |
| BB_REENTRY + F6 RSI>=50 + F8 near support · X4 trailing | 219 · +0.239 | 226 · -0.097 | -0.6 | +0.0 | +0.010 | – |
| MORNSTAR + F11 London/NY hours + F15 ADX<20 · X4 trailing | 393 · +0.239 | 424 · -0.187 | -1.9 | -0.8 | -0.037 | – |
| BB_REENTRY + F6 RSI>=50 · X3 3R | 242 · +0.146 | 247 · -0.230 | -2.5 | -1.1 | -0.101 | – |
| BB_REENTRY + F6 RSI>=50 + F9 lower band touched · X3 3R | 242 · +0.146 | 247 · -0.230 | -2.5 | -2.2 | -0.101 | – |
| BB_REENTRY + F6 RSI>=50 + F10 strong bull candle · X3 3R | 230 · +0.147 | 230 · -0.216 | -2.3 | -1.2 | -0.088 | – |
| TL_BOUNCE + F3 EMA9>EMA50 + F9 lower band touched · X3 3R | 350 · +0.128 | 331 · -0.097 | -1.1 | +0.5 | -0.057 | – |
| BB_REENTRY + F6 RSI>=50 + F7 MACD hist rising · X3 3R | 230 · +0.135 | 236 · -0.211 | -2.3 | -1.0 | -0.094 | – |
| MACD_X + F5 RSI<=40 lately + F15 ADX<20 · X2 2R | 240 · +0.105 | 284 · -0.188 | -2.6 | -1.7 | -0.105 | – |
| BB_REENTRY + F6 RSI>=50 + F10 strong bull candle · X2 2R | 230 · +0.113 | 230 · -0.214 | -2.6 | -1.2 | -0.105 | – |
| BB_REENTRY + F2 close>EMA50 + F6 RSI>=50 · X3 3R | 214 · +0.127 | 212 · -0.251 | -2.6 | -1.1 | -0.120 | – |
| TL_BOUNCE + F1 higher-TF trend + F9 lower band touched · X3 3R | 305 · +0.117 | 293 · -0.192 | -2.1 | -0.7 | -0.114 | – |
| TL_BREAK + F5 RSI<=40 lately + F11 London/NY hours · X3 3R | 649 · +0.064 | 707 · -0.073 | -1.4 | -0.5 | -0.047 | – |
| TL_BOUNCE + F4 close>EMA200 + F9 lower band touched · X3 3R | 395 · +0.099 | 384 · -0.166 | -2.1 | -0.2 | -0.107 | – |

### 15m · volume track — the 15 best in design and what happened in check

| Combination | Design | Check | t (check) | Random t | Stress R | Stage 2 |
|---|---|---|---|---|---|---|
| RSI_OS + F8 near support + F17 volume>=1.5x · X2 2R | 653 · +0.091 | 352 · +0.161 | +2.3 | +3.0 | +0.079 | **pass** |
| RSI_OS + F8 near support + F17 volume>=1.5x · X3 3R | 653 · +0.098 | 352 · +0.125 | +1.6 | +2.2 | +0.071 | – |
| RSI_OS + F14 ADX>=25 + F17 volume>=1.5x · X2 2R | 749 · +0.069 | 398 · +0.069 | +1.0 | +1.8 | +0.028 | – |
| RSI_OS + F17 volume>=1.5x · X4 trailing | 1022 · +0.100 | 561 · +0.048 | +0.5 | +1.4 | +0.038 | – |
| RSI_OS + F5 RSI<=40 lately + F17 volume>=1.5x · X4 trailing | 1022 · +0.100 | 561 · +0.048 | +0.5 | +0.9 | +0.038 | – |
| RSI_OS + F14 ADX>=25 + F17 volume>=1.5x · X3 3R | 749 · +0.075 | 398 · -0.023 | -0.3 | +0.3 | +0.000 | – |
| RSI_OS + F7 MACD hist rising + F17 volume>=1.5x · X4 trailing | 752 · +0.101 | 408 · -0.053 | -0.6 | +0.4 | +0.007 | – |
| VOL_CLIMAX + F5 RSI<=40 lately + F8 near support · X3 3R | 286 · +0.117 | 182 · +0.123 | +1.0 | +1.7 | +0.075 | – |
| BB_REENTRY + F2 close>EMA50 + F17 volume>=1.5x · X4 trailing | 397 · +0.224 | 207 · +0.027 | +0.2 | +0.6 | +0.105 | – |
| RSI_OS + F7 MACD hist rising + F17 volume>=1.5x · X2 2R | 752 · +0.052 | 408 · +0.106 | +1.6 | +2.5 | +0.034 | – |
| VAL_BOUNCE + F14 ADX>=25 + F16 sweep lately · X4 trailing | 356 · +0.287 | 220 · -0.157 | -0.9 | -0.3 | +0.036 | – |
| RSI_OS + F8 near support + F17 volume>=1.5x · X1 1.5R | 653 · +0.046 | 352 · +0.116 | +1.9 | +2.7 | +0.034 | – |
| MORNSTAR + F16 sweep lately + F17 volume>=1.5x · X3 3R | 519 · +0.065 | 272 · -0.022 | -0.2 | -0.0 | -0.002 | – |
| RSI_OS + F11 London/NY hours + F17 volume>=1.5x · X4 trailing | 821 · +0.078 | 480 · +0.102 | +1.0 | +1.6 | +0.045 | – |
| RSI_OS + F5 RSI<=40 lately + F17 volume>=1.5x · X3 3R | 1022 · +0.047 | 561 · +0.031 | +0.5 | +1.0 | -0.001 | – |

### 1h · price track — the 15 best in design and what happened in check

| Combination | Design | Check | t (check) | Random t | Stress R | Stage 2 |
|---|---|---|---|---|---|---|
| BB_REENTRY + F4 close>EMA200 + F15 ADX<20 · X3 3R | 129 · +0.302 | 131 · -0.066 | -0.5 | -0.1 | +0.067 | – |
| BB_REENTRY + F8 near support + F16 sweep lately · X2 2R | 530 · +0.113 | 525 · +0.019 | +0.3 | +1.0 | +0.019 | – |
| BB_SQUEEZE_BO + F1 higher-TF trend + F10 strong bull candle · X2 2R | 223 · +0.161 | 232 · +0.020 | +0.2 | +0.9 | +0.056 | – |
| BB_SQUEEZE_BO + F1 higher-TF trend + F15 ADX<20 · X3 3R | 130 · +0.244 | 128 · +0.070 | +0.5 | +0.7 | +0.122 | – |
| BB_SQUEEZE_BO + F1 higher-TF trend + F15 ADX<20 · X2 2R | 130 · +0.208 | 129 · -0.034 | -0.3 | +0.2 | +0.054 | – |
| BB_SQUEEZE_BO + F1 higher-TF trend + F8 near support · X2 2R | 219 · +0.155 | 209 · +0.053 | +0.6 | +1.4 | +0.073 | – |
| BB_REENTRY + F8 near support + F16 sweep lately · X3 3R | 527 · +0.123 | 522 · +0.050 | +0.8 | +0.9 | +0.038 | – |
| BB_REENTRY + F4 close>EMA200 + F15 ADX<20 · X1 1.5R | 132 · +0.186 | 133 · +0.023 | +0.2 | +1.2 | +0.058 | – |
| SPRING + F5 RSI<=40 lately + F14 ADX>=25 · X3 3R | 337 · +0.169 | 309 · -0.130 | -1.4 | -0.4 | -0.039 | – |
| BB_SQUEEZE_BO + F1 higher-TF trend + F7 MACD hist rising · X2 2R | 239 · +0.143 | 253 · +0.012 | +0.1 | +0.9 | +0.043 | – |
| BB_SQUEEZE_BO + F1 higher-TF trend · X2 2R | 239 · +0.143 | 253 · +0.012 | +0.1 | +0.8 | +0.043 | – |
| BB_SQUEEZE_BO + F1 higher-TF trend + F4 close>EMA200 · X2 2R | 239 · +0.143 | 253 · +0.012 | +0.1 | +0.8 | +0.043 | – |
| BB_SQUEEZE_BO + F1 higher-TF trend + F6 RSI>=50 · X2 2R | 239 · +0.143 | 253 · +0.012 | +0.1 | +0.4 | +0.043 | – |
| SPRING + F8 near support + F14 ADX>=25 · X3 3R | 267 · +0.183 | 239 · -0.090 | -0.9 | +0.6 | -0.006 | – |
| BB_SQUEEZE_BO + F1 higher-TF trend + F2 close>EMA50 · X2 2R | 239 · +0.140 | 250 · +0.013 | +0.2 | +0.5 | +0.042 | – |

### 1h · volume track — the 15 best in design and what happened in check

| Combination | Design | Check | t (check) | Random t | Stress R | Stage 2 |
|---|---|---|---|---|---|---|
| VOL_BO + F4 close>EMA200 + F14 ADX>=25 · X1 1.5R | 313 · +0.133 | 173 · +0.082 | +1.3 | +1.5 | +0.099 | – |
| VOL_BO + F4 close>EMA200 + F9 lower band touched · X4 trailing | 106 · +0.198 | 45 · -0.060 | -0.6 | -0.3 | +0.106 | – |
| VOL_BO + F4 close>EMA200 + F9 lower band touched · X2 2R | 104 · +0.186 | 46 · +0.031 | +0.3 | +0.5 | +0.125 | – |
| VOL_BO + F4 close>EMA200 + F9 lower band touched · X1 1.5R | 104 · +0.178 | 46 · +0.036 | +0.3 | +0.4 | +0.121 | – |
| VOL_BO + F4 close>EMA200 + F9 lower band touched · X3 3R | 104 · +0.176 | 46 · +0.029 | +0.2 | +1.0 | +0.117 | – |
| VOL_BO + F2 close>EMA50 + F14 ADX>=25 · X1 1.5R | 362 · +0.096 | 193 · +0.087 | +1.4 | +1.1 | +0.077 | – |
| MACD_DIV + F7 MACD hist rising + F17 volume>=1.5x · X2 2R | 143 · +0.213 | 70 · +0.036 | +0.3 | +0.2 | +0.133 | – |
| VOL_BO + F11 London/NY hours + F14 ADX>=25 · X1 1.5R | 362 · +0.097 | 186 · +0.100 | +1.6 | +1.9 | +0.082 | – |
| MACD_DIV + F7 MACD hist rising + F17 volume>=1.5x · X1 1.5R | 143 · +0.186 | 70 · -0.030 | -0.3 | -0.3 | +0.094 | – |
| MACD_DIV + F7 MACD hist rising + F17 volume>=1.5x · X3 3R | 143 · +0.231 | 70 · +0.074 | +0.5 | -0.2 | +0.156 | – |
| VOL_BO + F1 higher-TF trend + F14 ADX>=25 · X1 1.5R | 215 · +0.116 | 112 · +0.035 | +0.4 | +0.8 | +0.072 | – |
| VOL_BO + F14 ADX>=25 + F17 volume>=1.5x · X1 1.5R | 380 · +0.084 | 209 · +0.086 | +1.5 | +1.2 | +0.069 | – |
| VOL_BO + F14 ADX>=25 · X1 1.5R | 380 · +0.084 | 209 · +0.086 | +1.5 | +1.6 | +0.069 | – |
| VOL_BO + F6 RSI>=50 + F14 ADX>=25 · X1 1.5R | 380 · +0.084 | 209 · +0.083 | +1.4 | +1.4 | +0.068 | – |
| VOL_BO + F4 close>EMA200 + F14 ADX>=25 · X3 3R | 308 · +0.098 | 170 · +0.067 | +1.0 | +1.5 | +0.070 | – |

### 4h · price track — the 15 best in design and what happened in check

| Combination | Design | Check | t (check) | Random t | Stress R | Stage 2 |
|---|---|---|---|---|---|---|
| SWEEP + F10 strong bull candle + F11 London/NY hours · X2 2R | 316 · +0.250 | 321 · -0.012 | -0.2 | -0.2 | +0.089 | – |
| SWEEP + F10 strong bull candle + F11 London/NY hours · X3 3R | 315 · +0.292 | 315 · -0.035 | -0.4 | +0.4 | +0.095 | – |
| SPRING + F1 higher-TF trend + F16 sweep lately · X1 1.5R | 83 · +0.351 | 111 · -0.316 | -2.9 | -1.8 | -0.060 | – |
| SWEEP + F5 RSI<=40 lately + F11 London/NY hours · X2 2R | 305 · +0.203 | 276 · -0.176 | -2.2 | -0.9 | -0.008 | – |
| SWEEP + F5 RSI<=40 lately + F11 London/NY hours · X3 3R | 299 · +0.250 | 275 · -0.187 | -2.0 | -1.2 | +0.006 | – |
| SPRING + F1 higher-TF trend + F16 sweep lately · X3 3R | 78 · +0.527 | 111 · -0.287 | -2.0 | -1.2 | +0.016 | – |
| BB_REENTRY + F7 MACD hist rising + F16 sweep lately · X1 1.5R | 173 · +0.221 | 195 · -0.121 | -1.4 | -0.7 | +0.016 | – |
| MACD_X + F14 ADX>=25 + F16 sweep lately · X3 3R | 140 · +0.308 | 174 · -0.079 | -0.8 | -0.3 | +0.067 | – |
| SWEEP + F7 MACD hist rising + F11 London/NY hours · X3 3R | 324 · +0.225 | 311 · -0.027 | -0.3 | -0.1 | +0.069 | – |
| PINBAR + F9 lower band touched + F15 ADX<20 · X3 3R | 61 · +0.580 | 48 · +0.418 | +1.5 | +1.4 | +0.479 | – |
| MACD_X + F9 lower band touched + F15 ADX<20 · X2 2R | 55 · +0.375 | 47 · +0.219 | +1.2 | +1.1 | +0.284 | – |
| PINBAR + F15 ADX<20 · X3 3R | 145 · +0.354 | 112 · +0.369 | +2.1 | +1.8 | +0.330 | – |
| SPRING + F1 higher-TF trend + F11 London/NY hours · X2 2R | 74 · +0.397 | 88 · -0.328 | -2.5 | -2.3 | -0.032 | – |
| ENGULF + F5 RSI<=40 lately + F7 MACD hist rising · X3 3R | 339 · +0.214 | 348 · -0.021 | -0.2 | +0.2 | +0.065 | – |
| BB_REENTRY + F4 close>EMA200 + F15 ADX<20 · X2 2R | 68 · +0.407 | 36 · -0.229 | -1.0 | -0.8 | +0.162 | – |

### 4h · volume track — the 15 best in design and what happened in check

| Combination | Design | Check | t (check) | Random t | Stress R | Stage 2 |
|---|---|---|---|---|---|---|
| VA_REENTRY + F17 volume>=1.5x · X1 1.5R | 71 · +0.439 | 34 · +0.261 | +1.3 | +1.6 | +0.359 | – |
| VA_REENTRY + F7 MACD hist rising + F17 volume>=1.5x · X1 1.5R | 71 · +0.439 | 34 · +0.261 | +1.3 | +0.9 | +0.359 | – |
| VA_REENTRY + F8 near support + F17 volume>=1.5x · X1 1.5R | 71 · +0.439 | 34 · +0.261 | +1.3 | +1.4 | +0.359 | – |
| VA_REENTRY + F11 London/NY hours + F17 volume>=1.5x · X1 1.5R | 71 · +0.439 | 34 · +0.261 | +1.3 | +1.7 | +0.359 | – |
| VA_REENTRY + F7 MACD hist rising + F17 volume>=1.5x · X2 2R | 70 · +0.490 | 33 · +0.397 | +1.7 | +1.4 | +0.436 | – |
| VA_REENTRY + F8 near support + F17 volume>=1.5x · X2 2R | 70 · +0.490 | 33 · +0.397 | +1.7 | +2.1 | +0.436 | – |
| VA_REENTRY + F11 London/NY hours + F17 volume>=1.5x · X2 2R | 70 · +0.490 | 33 · +0.397 | +1.7 | +2.0 | +0.436 | – |
| VA_REENTRY + F17 volume>=1.5x · X2 2R | 70 · +0.490 | 33 · +0.397 | +1.7 | +1.9 | +0.436 | – |
| VA_REENTRY + F8 near support + F16 sweep lately · X1 1.5R | 65 · +0.419 | 42 · +0.194 | +1.0 | +1.3 | +0.307 | – |
| VA_REENTRY + F11 London/NY hours + F16 sweep lately · X1 1.5R | 65 · +0.419 | 42 · +0.194 | +1.0 | +1.2 | +0.307 | – |
| VA_REENTRY + F7 MACD hist rising + F16 sweep lately · X1 1.5R | 65 · +0.419 | 41 · +0.224 | +1.2 | +1.7 | +0.320 | – |
| VA_REENTRY + F16 sweep lately · X1 1.5R | 65 · +0.419 | 42 · +0.194 | +1.0 | +1.6 | +0.307 | – |
| VA_REENTRY + F10 strong bull candle + F17 volume>=1.5x · X1 1.5R | 59 · +0.386 | 32 · +0.342 | +1.7 | +0.7 | +0.349 | – |
| VAL_BOUNCE + F9 lower band touched + F15 ADX<20 · X1 1.5R | 69 · +0.377 | 47 · -0.138 | -0.8 | +0.0 | +0.141 | – |
| VA_REENTRY + F7 MACD hist rising + F17 volume>=1.5x · X3 3R | 69 · +0.458 | 33 · +0.376 | +1.5 | +1.5 | +0.402 | – |

## Engine checks

| Frame | Pivot differences | Stateful-trigger events (brute force) | Differences | Mirror: short vs negated-price long (events) | Mirror differences (events / confluence cells) | Fast evaluator vs trade list | Trades re-simulated / mismatches |
|---|---|---|---|---|---|---|---|
| 5m price | 0 | 981 | 0 | 15642 | 0 / 0 | 12 / 12 ok | 168 / 0 |
| 5m volume | 0 | 1070 | 0 | 17103 | 0 / 0 | 12 / 12 ok | 159 / 0 |
| 15m price | 0 | 1053 | 0 | 5430 | 0 / 0 | 12 / 12 ok | 122 / 0 |
| 15m volume | 0 | 1184 | 0 | 6140 | 0 / 0 | 12 / 12 ok | 135 / 0 |
| 1h price | 0 | 1120 | 0 | 25869 | 0 / 0 | 12 / 12 ok | 161 / 0 |
| 1h volume | 0 | 1181 | 0 | 52011 | 0 / 0 | 12 / 12 ok | 157 / 0 |
| 4h price | 0 | 714 | 0 | 22341 | 0 / 0 | 12 / 12 ok | 149 / 0 |
| 4h volume | 0 | 708 | 0 | 14846 | 3 / 0 | 12 / 12 ok | 137 / 0 |

Data: 5 m / 15 m / 1 h price track — discovery Twelve Data 2020–2026, holdout Oanda 2010–2020; 4 h price track — 2006–2020 discovery, 2020–2026 holdout; volume track — Oanda tick volume, 2010–2014 design, 2015–2017 check, 2018–2020 holdout. The full table of every combination is `research/data/gbp_confluence_all.csv.gz` (not in git; rebuilt by the script).
