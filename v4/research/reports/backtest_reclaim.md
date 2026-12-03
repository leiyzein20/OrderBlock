# Backtest — reclaim entries at liquidity pools, XAU/USD M5 2023-12-12 → 2026-12-01

Rules: prereg_v4.md Addendum I (frozen before these numbers were computed). Market entry when a candle closes back inside a liquidity pool within 3 candles of trading through it; stops and targets as written there. $ at 0.01 lot after a $0.30 spread (×2 at 0.02, ×3 at 0.03). "Days with a signal" = share of gold days with at least one trade; "longest dry spell" = the longest run of gold days with none.

| Row | n | per day | days with a signal | longest dry spell (days) | win | R gross | R net | $ a trade | R stress | dev | 2026 | placebo | t | mirror | median stop $ | stops ≤ $4.78: R net · $ | stopped on the fill candle | ran > 1 ATR past the limit | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| I_PD | 459 | 0.60 | 0.56 | 9 | 0.29 | -0.103 | -0.170 | -0.81 | -0.280 | -0.191 | -0.126 | -0.084 | -1.40 | 0.023 | 3.76 | -0.201 · -0.35 (275) | — | — | RESEARCH |
| I_PD_H1 | 159 | 0.21 | 0.21 | 19 | 0.31 | -0.069 | -0.092 | -0.33 | -0.156 | -0.052 | -0.174 | -0.089 | -0.03 | -0.171 | 3.87 | 0.005 · 0.26 (89) | — | — | RESEARCH |
| I_AS | 714 | 0.94 | 0.75 | 4 | 0.35 | 0.116 | 0.007 | 0.36 | -0.125 | -0.066 | 0.181 | -0.073 | 1.50 | -0.049 | 2.63 | -0.040 · 0.01 (524) | — | — | RESEARCH |
| I_AS_H1 | 371 | 0.49 | 0.47 | 11 | 0.32 | 0.016 | -0.093 | -0.38 | -0.209 | -0.118 | -0.027 | -0.082 | -0.15 | -0.016 | 2.70 | -0.109 · -0.15 (266) | — | — | RESEARCH |
| I_EQ | 1198 | 1.57 | 0.83 | 4 | 0.31 | 0.002 | -0.126 | -0.47 | -0.225 | -0.192 | 0.016 | -0.083 | -1.10 | -0.125 | 2.60 | -0.155 · -0.37 (925) | — | — | RESEARCH |
| I_EQ_H1 | 640 | 0.84 | 0.59 | 7 | 0.31 | 0.005 | -0.112 | -0.23 | -0.203 | -0.201 | 0.079 | -0.097 | -0.28 | -0.156 | 2.63 | -0.164 · -0.36 (500) | — | — | RESEARCH |

## By session (net mean R · win · n) — ASIA = 08:00–15:00 Philippine time

| Row | ASIA | LONDON | NEW YORK | LATE |
|---|---|---|---|---|
| I_PD | -0.318 · 0.24 (200) | -0.110 · 0.30 (57) | -0.003 · 0.36 (110) | -0.084 · 0.33 (92) |
| I_PD_H1 | -0.128 · 0.30 (63) | -0.062 · 0.31 (16) | -0.088 · 0.33 (54) | -0.034 · 0.31 (26) |
| I_AS | 0.002 · 0.34 (327) | -0.053 · 0.33 (220) | 0.098 · 0.41 (136) | 0.082 · 0.42 (31) |
| I_AS_H1 | 0.000 · 0.34 (147) | -0.328 · 0.24 (117) | 0.063 · 0.40 (91) | -0.112 · 0.38 (16) |
| I_EQ | -0.085 · 0.31 (401) | -0.130 · 0.30 (262) | -0.231 · 0.27 (297) | -0.061 · 0.35 (238) |
| I_EQ_H1 | -0.090 · 0.31 (217) | -0.096 · 0.32 (142) | -0.170 · 0.29 (153) | -0.097 · 0.32 (128) |

## Exits, failed checks, by year

* I_PD: exits {'TP': 108, 'SL': 314, 'TIME': 37, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2, mirror<0 · 2023 -0.126 (5), 2024 -0.142 (164), 2025 -0.248 (145), 2026 -0.126 (145)
* I_PD_H1: exits {'TP': 42, 'SL': 106, 'TIME': 11, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2024 0.088 (59), 2025 -0.227 (47), 2026 -0.174 (53)
* I_AS: exits {'TP': 219, 'SL': 454, 'TIME': 41, 'END': 0} · failed: dev>0, stress>0, beats_placebo_t>=2 · 2023 0.194 (13), 2024 -0.065 (259), 2025 -0.082 (232), 2026 0.181 (210)
* I_AS_H1: exits {'TP': 102, 'SL': 249, 'TIME': 20, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.870 (6), 2024 -0.194 (138), 2025 -0.082 (123), 2026 -0.027 (104)
* I_EQ: exits {'TP': 316, 'SL': 802, 'TIME': 80, 'END': 0} · failed: dev>0, stress>0, beats_placebo_t>=2 · 2023 -0.046 (18), 2024 -0.306 (388), 2025 -0.092 (411), 2026 0.016 (381)
* I_EQ_H1: exits {'TP': 172, 'SL': 427, 'TIME': 41, 'END': 0} · failed: dev>0, stress>0, beats_placebo_t>=2 · 2023 0.543 (8), 2024 -0.379 (222), 2025 -0.039 (205), 2026 0.079 (205)
