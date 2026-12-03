# Backtest — scalping families, XAU/USD M5 2023-12-12 → 2026-12-01

Rules: prereg_v4.md Addendum B. R = result ÷ risk incl. spread. Target 1.5R, time exit 60 minutes.

| Family | n | per day | win | mean R gross | mean R net | mean R stress | dev | 2026 | placebo | t vs placebo | mirror | median risk $ | fits $159 | median minutes | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| SC_PULL | 3328 | 4.36 | 0.42 | 0.042 | -0.039 | -0.136 | -0.037 | -0.045 | -0.078 | 2.02 | -0.098 | 4.30 | 0.56 | 30 | RESEARCH |
| SC_RALLY | 2430 | 3.18 | 0.38 | -0.031 | -0.100 | -0.204 | -0.069 | -0.163 | -0.083 | -0.75 | -0.035 | 3.99 | 0.60 | 25 | RESEARCH |
| SC_RETEST | 657 | 0.86 | 0.39 | 0.005 | -0.084 | -0.225 | -0.096 | -0.055 | -0.111 | 0.59 | -0.069 | 2.94 | 0.77 | 15 | RESEARCH |

## By volatility regime (net mean R, n)

| Family | FAST | NORMAL | SLOW |
|---|---|---|---|
| SC_PULL | 0.002 (747) | -0.064 (1903) | -0.023 (659) |
| SC_RALLY | -0.086 (538) | -0.112 (1410) | -0.074 (470) |
| SC_RETEST | 0.054 (138) | -0.094 (399) | -0.224 (119) |

## By year (net mean R, n)

* SC_PULL: 2023 -0.074 (47), 2024 -0.061 (1099), 2025 -0.012 (1124), 2026 -0.045 (1058)
* SC_RALLY: 2023 -0.159 (32), 2024 -0.088 (762), 2025 -0.047 (836), 2026 -0.163 (800)
* SC_RETEST: 2023 -0.475 (8), 2024 -0.008 (222), 2025 -0.169 (229), 2026 -0.055 (198)

## Checks failed

* SC_PULL: dev>0, holdout>0, stress>0 · exits {'TP': 854, 'SL': 1550, 'TIME': 923, 'END': 1} · stops ≤ $4.78 only: -0.047 (1878)
* SC_RALLY: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · exits {'TP': 675, 'SL': 1312, 'TIME': 443, 'END': 0} · stops ≤ $4.78 only: -0.089 (1451)
* SC_RETEST: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · exits {'TP': 203, 'SL': 376, 'TIME': 78, 'END': 0} · stops ≤ $4.78 only: -0.159 (504)
