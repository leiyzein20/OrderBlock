# Backtest — bait reversal at a recent low / high (Addendum K), XAU/USD M5 2023-12-12 → 2026-12-01

Rules: prereg_v4.md Addendum K (frozen before these numbers were computed). Engulfing or hammer closing back above (below) the 4-hour low (high) after a dip below (above) the M5 20 EMA; entry at that close, stop under the bait extreme. $ at 0.01 lot after a $0.30 spread (×2 at 0.02, ×3 at 0.03). "Days with a signal" = share of gold days with at least one trade; "longest dry spell" = the longest run of gold days with none.

| Row | n | per day | days with a signal | longest dry spell (days) | win | R gross | R net | $ a trade | R stress | dev | 2026 | placebo | t | mirror | median stop $ | stops ≤ $4.78: R net · $ | stopped on the fill candle | ran > 1 ATR past the limit | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| K_RV | 8927 | 11.70 | 1.00 | 0 | 0.31 | -0.010 | -0.105 | -0.30 | -0.207 | -0.120 | -0.075 | -0.082 | -1.57 | -0.069 | 3.30 | -0.129 · -0.34 (6223) | — | — | RESEARCH |
| K_RV_H1 | 4537 | 5.95 | 1.00 | 1 | 0.31 | -0.015 | -0.110 | -0.31 | -0.217 | -0.120 | -0.089 | -0.079 | -1.55 | -0.092 | 3.22 | -0.141 · -0.36 (3219) | — | — | RESEARCH |
| K_RV_H1_CAP | 3538 | 4.64 | 0.94 | 9 | 0.30 | -0.029 | -0.146 | -0.38 | -0.287 | -0.140 | -0.163 | -0.104 | -1.83 | -0.107 | 2.64 | -0.145 · -0.38 (3537) | — | — | RESEARCH |
| K_RV_H1_CAP_T5 | 3567 | 4.67 | 0.94 | 9 | 0.32 | -0.030 | -0.139 | -0.37 | -0.274 | -0.137 | -0.145 | -0.099 | -1.75 | -0.102 | 2.65 | -0.138 · -0.37 (3566) | — | — | RESEARCH |

## By session (net mean R · win · n) — ASIA = 08:00–15:00 Philippine time

| Row | ASIA | LONDON | NEW YORK | LATE |
|---|---|---|---|---|
| K_RV | -0.091 · 0.31 (2717) | -0.130 · 0.30 (2067) | -0.120 · 0.31 (2341) | -0.080 · 0.34 (1802) |
| K_RV_H1 | -0.102 · 0.31 (1452) | -0.183 · 0.28 (1088) | -0.108 · 0.31 (1186) | -0.031 · 0.36 (811) |
| K_RV_H1_CAP | -0.151 · 0.29 (1163) | -0.228 · 0.27 (912) | -0.143 · 0.30 (788) | -0.029 · 0.36 (675) |
| K_RV_H1_CAP_T5 | -0.142 · 0.31 (1168) | -0.227 · 0.28 (914) | -0.119 · 0.34 (809) | -0.038 · 0.37 (676) |

## Exits, failed checks, by year

* K_RV: exits {'TP': 2388, 'SL': 5949, 'TIME': 590, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.024 (106), 2024 -0.164 (2854), 2025 -0.084 (3058), 2026 -0.075 (2909)
* K_RV_H1: exits {'TP': 1206, 'SL': 3042, 'TIME': 289, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.091 (57), 2024 -0.175 (1553), 2025 -0.070 (1451), 2026 -0.089 (1476)
* K_RV_H1_CAP: exits {'TP': 915, 'SL': 2431, 'TIME': 192, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.090 (56), 2024 -0.187 (1491), 2025 -0.090 (1149), 2026 -0.163 (842)
* K_RV_H1_CAP_T5: exits {'TP': 1002, 'SL': 2384, 'TIME': 181, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.115 (54), 2024 -0.178 (1494), 2025 -0.094 (1159), 2026 -0.145 (860)
