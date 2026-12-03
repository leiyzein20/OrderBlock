# Backtest — US news times and intraday momentum (Addendum M), XAU/USD M5 2023-12-12 → 2026-12-01

Rules: prereg_v4.md Addendum M (frozen before these numbers were computed). News = US jobs report, CPI, PPI, GDP, PCE, retail sales (FRED / ALFRED release calendar) and FOMC statements (Federal Reserve calendar). Intraday momentum = the day's direction so far, traded in the last half hour before the COMEX close (13:00–13:30 New York = 01:00–01:30 Philippine time in US summer, 02:00–02:30 in winter). $ at 0.01 lot after a $0.30 spread (×2 at 0.02, ×3 at 0.03). "Days with a signal" = share of gold days with at least one trade; "longest dry spell" = the longest run of gold days with none.

| Row | n | per day | days with a signal | longest dry spell (days) | win | R gross | R net | $ a trade | R stress | dev | 2026 | placebo | t | mirror | median stop $ | stops ≤ $4.78: R net · $ | stopped on the fill candle | ran > 1 ATR past the limit | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| M_SYS_ALL | 2081 | 2.73 | 0.99 | 1 | 0.37 | 0.052 | -0.016 | 0.18 | -0.118 | -0.023 | -0.002 | -0.050 | 1.15 | -0.078 | 5.57 | -0.082 · -0.29 (903) | — | — | RESEARCH |
| M_SYS_NONEWS | 2054 | 2.69 | 0.99 | 1 | 0.37 | 0.051 | -0.018 | 0.20 | -0.121 | -0.026 | 0.001 | -0.041 | 0.80 | -0.071 | 5.55 | -0.081 · -0.28 (899) | — | — | RESEARCH |
| M_SYS_NEWS | 27 | 0.04 | 0.04 | 122 | 0.37 | 0.147 | 0.081 | -1.65 | 0.104 | 0.211 | -0.290 | -0.051 | 0.53 | -0.597 | 7.91 | -0.250 · -1.59 (4) | — | — | RESEARCH |
| M_NEWS_MOM | 195 | 0.26 | 0.25 | 19 | 0.44 | 0.118 | 0.049 | 0.25 | -0.060 | 0.047 | 0.055 | -0.029 | 0.95 | -0.159 | 8.14 | 0.150 · 0.62 (42) | — | — | RESEARCH |
| M_NEWS_MOM15 | 149 | 0.20 | 0.19 | 29 | 0.44 | -0.036 | -0.072 | -0.62 | -0.118 | -0.094 | -0.025 | -0.038 | -0.45 | -0.003 | 11.70 | 0.023 · 0.46 (13) | — | — | RESEARCH |
| M_IMOM_ROD | 754 | 0.99 | 0.99 | 2 | 0.40 | -0.029 | -0.124 | -0.42 | -0.271 | -0.101 | -0.174 | -0.091 | -0.81 | -0.134 | 3.05 | -0.133 · -0.27 (574) | — | — | RESEARCH |
| M_IMOM_FH | 751 | 0.98 | 0.98 | 4 | 0.41 | -0.018 | -0.110 | -0.38 | -0.265 | -0.077 | -0.182 | -0.098 | -0.32 | -0.137 | 3.05 | -0.113 · -0.23 (571) | — | — | RESEARCH |

## By session (net mean R · win · n) — ASIA = 08:00–15:00 Philippine time

| Row | ASIA | LONDON | NEW YORK | LATE |
|---|---|---|---|---|
| M_SYS_ALL | 0.017 · 0.37 (881) | -0.099 · 0.34 (462) | 0.009 · 0.38 (345) | -0.017 · 0.39 (393) |
| M_SYS_NONEWS | 0.017 · 0.37 (881) | -0.099 · 0.34 (462) | 0.003 · 0.38 (318) | -0.017 · 0.39 (393) |
| M_SYS_NEWS | — · — (0) | — · — (0) | 0.081 · 0.37 (27) | — · — (0) |
| M_NEWS_MOM | — · — (0) | — · — (0) | -0.022 · 0.41 (172) | 0.586 · 0.61 (23) |
| M_NEWS_MOM15 | — · — (0) | — · — (0) | -0.076 · 0.42 (130) | -0.050 · 0.53 (19) |
| M_IMOM_ROD | — · — (0) | — · — (0) | — · — (0) | -0.124 · 0.40 (754) |
| M_IMOM_FH | — · — (0) | — · — (0) | — · — (0) | -0.110 · 0.41 (751) |

## Exits, failed checks, by year

* M_SYS_ALL: exits {'TP': 524, 'SL': 1206, 'TIME': 350, 'END': 1} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 -0.338 (29), 2024 -0.031 (687), 2025 -0.003 (714), 2026 -0.002 (651)
* M_SYS_NONEWS: exits {'TP': 517, 'SL': 1194, 'TIME': 342, 'END': 1} · failed: dev>0, stress>0, beats_placebo_t>=2 · 2023 -0.338 (29), 2024 -0.029 (676), 2025 -0.010 (705), 2026 0.001 (644)
* M_SYS_NEWS: exits {'TP': 7, 'SL': 12, 'TIME': 8, 'END': 0} · failed: n>=100, holdout>0, beats_placebo_t>=2 · 2024 -0.106 (11), 2025 0.598 (9), 2026 -0.290 (7)
* M_NEWS_MOM: exits {'TP': 32, 'SL': 80, 'TIME': 83, 'END': 0} · failed: stress>0, beats_placebo_t>=2 · 2023 -0.155 (5), 2024 0.038 (80), 2025 0.078 (57), 2026 0.055 (53)
* M_NEWS_MOM15: exits {'TP': 10, 'SL': 50, 'TIME': 89, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.008 (3), 2024 -0.134 (64), 2025 -0.030 (35), 2026 -0.025 (47)
* M_IMOM_ROD: exits {'TP': 0, 'SL': 354, 'TIME': 400, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 -0.123 (11), 2024 -0.130 (258), 2025 -0.070 (249), 2026 -0.174 (236)
* M_IMOM_FH: exits {'TP': 0, 'SL': 341, 'TIME': 410, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 -0.123 (11), 2024 -0.093 (257), 2025 -0.059 (247), 2026 -0.182 (236)
