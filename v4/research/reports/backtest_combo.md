# Backtest — the Scalper r8 defaults as one system, XAU/USD M5 2023-12-12 → 2026-12-01

Rules: prereg_v4.md Addendum F (frozen before these numbers were computed). Stop-hunt + Breakout + Trend dip, Intraday filter (H1 + H4), confirmation candle, 2R target, 4-hour exit, one trade at a time; F_R8 also stops for the day after 2 losing trades. $ at 0.01 lot after a $0.30 spread (×2 at 0.02, ×3 at 0.03).

| Row | n | win | R gross | R net | $ a trade | R stress | dev | 2026 | placebo | t | mirror | median stop $ | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| F_R8 | 1559 | 0.37 | 0.078 | -0.012 | 0.20 | -0.112 | -0.037 | 0.039 | -0.047 | 1.02 | -0.114 | 5.53 | RESEARCH |
| F_R8_NOSTOP | 2260 | 0.38 | 0.091 | 0.015 | 0.38 | -0.068 | 0.004 | 0.038 | -0.057 | 2.61 | -0.121 | 5.74 | RESEARCH |

## Money at 0.01 lot (net of the spread)

| Row | total 3 yrs | per day | per month | worst day | worst month | best month | months up | days with a trade | days stopped (2 losses) | longest losing run | largest drop from a peak |
|---|---|---|---|---|---|---|---|---|---|---|---|
| F_R8 | 315.16 | 0.41 | 8.52 | -129.16 | -133.22 | 231.29 | 15 of 37 | 612 of 763 | 411 | 15 | 445.80 |
| F_R8_NOSTOP | 852.14 | 1.12 | 23.03 | -168.44 | -95.73 | 378.43 | 19 of 37 | 612 of 763 | 411 | 17 | 438.01 |

## By year ($ at 0.01 lot · net mean R · n)

* F_R8: 2023 $-23.86 · -0.400 (27), 2024 $-34.80 · -0.070 (485), 2025 $119.64 · 0.011 (540), 2026 $254.18 · 0.039 (507)
* F_R8_NOSTOP: 2023 $-36.42 · -0.229 (43), 2024 $56.74 · -0.028 (671), 2025 $406.68 · 0.043 (791), 2026 $425.14 · 0.038 (755)

## By setup (net mean R · win · n · $ total at 0.01)

* F_R8: SWEEP -0.012 · 0.43 (131) · $-2.90, BRK 0.010 · 0.37 (427) · $390.88, PULL -0.022 · 0.36 (1001) · $-72.81
* F_R8_NOSTOP: SWEEP 0.055 · 0.47 (200) · $231.99, BRK 0.039 · 0.39 (613) · $429.87, PULL -0.001 · 0.37 (1447) · $190.29

## By session (net mean R · win · n) — ASIA = 08:00–15:00 Philippine time

| Row | ASIA | LONDON | NEW YORK | LATE |
|---|---|---|---|---|
| F_R8 | -0.013 · 0.36 (613) | -0.089 · 0.34 (337) | 0.033 · 0.38 (277) | 0.030 · 0.40 (332) |
| F_R8_NOSTOP | -0.002 · 0.36 (667) | -0.057 · 0.35 (475) | 0.094 · 0.41 (537) | 0.020 · 0.41 (581) |

## Exits and failed checks

* F_R8: exits {'TP': 395, 'SL': 898, 'TIME': 266, 'END': 0} · failed: dev>0, stress>0, beats_placebo_t>=2
* F_R8_NOSTOP: exits {'TP': 557, 'SL': 1231, 'TIME': 472, 'END': 0} · failed: stress>0

## $ by month at 0.01 lot (F_R8)

| Month | $ |
|---|---|
| 2023-12 | -23.86 |
| 2024-01 | -52.59 |
| 2024-02 | -39.12 |
| 2024-03 | -28.53 |
| 2024-04 | 29.18 |
| 2024-05 | 3.27 |
| 2024-06 | -13.16 |
| 2024-07 | -6.33 |
| 2024-08 | -32.79 |
| 2024-09 | 15.03 |
| 2024-10 | 22.68 |
| 2024-11 | 78.13 |
| 2024-12 | -10.57 |
| 2025-01 | -0.60 |
| 2025-02 | 48.66 |
| 2025-03 | -16.77 |
| 2025-04 | 52.06 |
| 2025-05 | -73.27 |
| 2025-06 | -63.39 |
| 2025-07 | -50.31 |
| 2025-08 | 50.36 |
| 2025-09 | 26.33 |
| 2025-10 | 174.62 |
| 2025-11 | -70.37 |
| 2025-12 | 42.31 |
| 2026-01 | -105.08 |
| 2026-02 | -133.22 |
| 2026-03 | 133.94 |
| 2026-04 | -44.65 |
| 2026-05 | -13.51 |
| 2026-06 | 204.06 |
| 2026-07 | -37.00 |
| 2026-08 | -27.88 |
| 2026-09 | 50.22 |
| 2026-10 | -3.98 |
| 2026-11 | 231.29 |
| 2026-12 | 0.00 |
