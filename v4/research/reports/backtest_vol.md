# Backtest — volume rules with GLD exchange volume (Addendum L), XAU/USD M5 2023-12-12 → 2026-12-01

Rules: prereg_v4.md Addendum L (frozen before these numbers were computed). Volume = GLD (SPDR Gold Shares) regular-hours exchange volume matched to the XAU/USD candle with the same open time, so volume conditions can only be true 09:30–16:00 New York (22:30–05:00 Philippine time, an hour earlier in US summer). RVt = volume ÷ its average at the same clock time over the previous 20 sessions; delta from GLD 1-minute bars. 15 rows tested, so one CANDIDATE by luck is possible. $ at 0.01 lot after a $0.30 spread (×2 at 0.02, ×3 at 0.03). "Days with a signal" = share of gold days with at least one trade; "longest dry spell" = the longest run of gold days with none.

| Row | n | per day | days with a signal | longest dry spell (days) | win | R gross | R net | $ a trade | R stress | dev | 2026 | placebo | t | mirror | median stop $ | stops ≤ $4.78: R net · $ | stopped on the fill candle | ran > 1 ATR past the limit | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| L_K_RTH | 1125 | 1.47 | 0.69 | 6 | 0.35 | 0.008 | -0.064 | -0.33 | -0.169 | -0.087 | -0.013 | -0.073 | 0.22 | -0.107 | 3.78 | -0.053 · -0.14 (716) | — | — | RESEARCH |
| L_K_VHI | 359 | 0.47 | 0.34 | 18 | 0.36 | -0.005 | -0.050 | -0.07 | -0.152 | -0.082 | 0.026 | -0.045 | -0.07 | -0.149 | 4.24 | 0.040 · 0.31 (198) | — | — | RESEARCH |
| L_K_VLO | 717 | 0.94 | 0.51 | 18 | 0.35 | 0.013 | -0.053 | -0.31 | -0.181 | -0.055 | -0.049 | -0.084 | 0.62 | -0.103 | 3.29 | -0.053 · -0.14 (518) | — | — | RESEARCH |
| L_K_DLT | 790 | 1.04 | 0.59 | 7 | 0.37 | 0.042 | -0.013 | -0.08 | -0.128 | 0.005 | -0.054 | -0.058 | 0.95 | -0.121 | 3.98 | 0.014 · 0.05 (483) | — | — | RESEARCH |
| L_CLX | 337 | 0.44 | 0.28 | 30 | 0.32 | -0.035 | -0.078 | -0.59 | -0.129 | -0.049 | -0.132 | -0.083 | 0.07 | 0.041 | 4.40 | -0.011 · -0.07 (179) | — | — | RESEARCH |
| L_CLX_H1 | 139 | 0.18 | 0.13 | 39 | 0.36 | 0.071 | 0.023 | 0.47 | -0.041 | 0.024 | 0.021 | -0.036 | 0.51 | 0.042 | 5.59 | 0.052 · 0.32 (58) | — | — | RESEARCH |
| L_ABS | 128 | 0.17 | 0.13 | 36 | 0.25 | -0.090 | -0.241 | -0.87 | -0.359 | -0.277 | -0.200 | -0.153 | -0.75 | 0.156 | 2.15 | -0.183 · -0.45 (119) | — | — | RESEARCH |
| L_DLT_SW | 1201 | 1.57 | 0.80 | 7 | 0.36 | 0.085 | -0.014 | -0.10 | -0.101 | -0.072 | 0.103 | -0.059 | 1.14 | -0.168 | 3.73 | -0.014 · -0.09 (779) | — | — | RESEARCH |
| L_BRK | 1736 | 2.28 | 0.93 | 2 | 0.36 | 0.046 | -0.020 | 0.27 | -0.107 | -0.085 | 0.101 | -0.069 | 1.50 | -0.098 | 4.16 | -0.117 · -0.33 (1018) | — | — | RESEARCH |
| L_VBRK | 454 | 0.60 | 0.40 | 17 | 0.36 | 0.036 | -0.008 | 0.45 | -0.070 | -0.099 | 0.146 | -0.051 | 0.68 | -0.042 | 5.40 | -0.151 · -0.53 (202) | — | — | RESEARCH |
| L_VP | 733 | 0.96 | 0.69 | 5 | 0.35 | -0.002 | -0.093 | -0.26 | -0.178 | -0.092 | -0.095 | -0.071 | -0.46 | -0.046 | 3.48 | -0.142 · -0.41 (481) | — | — | RESEARCH |
| L_VP_H1 | 373 | 0.49 | 0.45 | 7 | 0.34 | -0.021 | -0.120 | -0.43 | -0.201 | -0.072 | -0.225 | -0.075 | -0.68 | -0.068 | 3.47 | -0.185 · -0.62 (239) | — | — | RESEARCH |
| L_SYS_RTH | 307 | 0.40 | 0.31 | 18 | 0.41 | 0.052 | -0.021 | 0.26 | -0.128 | -0.029 | -0.002 | -0.062 | 0.61 | -0.036 | 6.11 | -0.147 · -0.56 (112) | — | — | RESEARCH |
| L_SYS_VHI | 55 | 0.07 | 0.07 | 66 | 0.44 | 0.197 | 0.093 | 1.43 | -0.026 | 0.253 | -0.236 | -0.050 | 0.88 | -0.154 | 7.21 | -0.003 · 0.07 (14) | — | — | RESEARCH |
| L_SYS_VLO | 207 | 0.27 | 0.23 | 19 | 0.40 | -0.003 | -0.076 | -0.34 | -0.189 | -0.095 | -0.035 | -0.056 | -0.25 | 0.062 | 5.86 | -0.220 · -0.81 (85) | — | — | RESEARCH |

## By session (net mean R · win · n) — ASIA = 08:00–15:00 Philippine time

| Row | ASIA | LONDON | NEW YORK | LATE |
|---|---|---|---|---|
| L_K_RTH | — · — (0) | — · — (0) | -0.117 · 0.32 (577) | -0.008 · 0.38 (548) |
| L_K_VHI | — · — (0) | — · — (0) | -0.043 · 0.35 (167) | -0.056 · 0.36 (192) |
| L_K_VLO | — · — (0) | — · — (0) | -0.105 · 0.32 (365) | 0.002 · 0.38 (352) |
| L_K_DLT | — · — (0) | — · — (0) | -0.087 · 0.34 (404) | 0.065 · 0.41 (386) |
| L_CLX | — · — (0) | — · — (0) | -0.047 · 0.33 (138) | -0.100 · 0.32 (199) |
| L_CLX_H1 | — · — (0) | — · — (0) | 0.284 · 0.47 (45) | -0.102 · 0.31 (94) |
| L_ABS | — · — (0) | — · — (0) | -0.283 · 0.23 (43) | -0.219 · 0.26 (85) |
| L_DLT_SW | — · — (0) | — · — (0) | -0.047 · 0.34 (647) | 0.024 · 0.39 (554) |
| L_BRK | — · — (0) | — · — (0) | 0.030 · 0.36 (790) | -0.062 · 0.35 (946) |
| L_VBRK | — · — (0) | — · — (0) | 0.045 · 0.37 (218) | -0.057 · 0.35 (236) |
| L_VP | -0.151 · 0.30 (316) | -0.258 · 0.28 (69) | -0.101 · 0.31 (61) | 0.011 · 0.41 (287) |
| L_VP_H1 | -0.161 · 0.31 (164) | -0.264 · 0.26 (42) | -0.259 · 0.27 (30) | 0.005 · 0.42 (137) |
| L_SYS_RTH | — · — (0) | — · — (0) | 0.002 · 0.41 (145) | -0.041 · 0.41 (162) |
| L_SYS_VHI | — · — (0) | — · — (0) | 0.129 · 0.42 (26) | 0.060 · 0.45 (29) |
| L_SYS_VLO | — · — (0) | — · — (0) | -0.045 · 0.41 (96) | -0.102 · 0.39 (111) |

## Exits, failed checks, by year

* L_K_RTH: exits {'TP': 277, 'SL': 701, 'TIME': 147, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.611 (13), 2024 -0.006 (373), 2025 -0.188 (389), 2026 -0.013 (350)
* L_K_VHI: exits {'TP': 85, 'SL': 215, 'TIME': 59, 'END': 0} · failed: dev>0, stress>0, beats_placebo_t>=2 · 2023 -0.318 (3), 2024 -0.021 (133), 2025 -0.144 (117), 2026 0.026 (106)
* L_K_VLO: exits {'TP': 182, 'SL': 447, 'TIME': 88, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.325 (12), 2024 0.017 (242), 2025 -0.147 (236), 2026 -0.049 (227)
* L_K_DLT: exits {'TP': 197, 'SL': 469, 'TIME': 124, 'END': 0} · failed: holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.589 (10), 2024 0.045 (270), 2025 -0.058 (263), 2026 -0.054 (247)
* L_CLX: exits {'TP': 88, 'SL': 212, 'TIME': 37, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2, mirror<0 · 2024 -0.170 (104), 2025 0.060 (116), 2026 -0.132 (117)
* L_CLX_H1: exits {'TP': 40, 'SL': 81, 'TIME': 18, 'END': 0} · failed: stress>0, beats_placebo_t>=2, mirror<0 · 2024 0.125 (38), 2025 -0.054 (49), 2026 0.021 (52)
* L_ABS: exits {'TP': 31, 'SL': 93, 'TIME': 4, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2, mirror<0 · 2024 -0.589 (27), 2025 -0.071 (41), 2026 -0.200 (60)
* L_DLT_SW: exits {'TP': 323, 'SL': 727, 'TIME': 151, 'END': 0} · failed: dev>0, stress>0, beats_placebo_t>=2 · 2023 0.246 (11), 2024 -0.064 (415), 2025 -0.091 (376), 2026 0.103 (399)
* L_BRK: exits {'TP': 460, 'SL': 1056, 'TIME': 220, 'END': 0} · failed: dev>0, stress>0, beats_placebo_t>=2 · 2023 -0.157 (19), 2024 -0.099 (527), 2025 -0.070 (585), 2026 0.101 (605)
* L_VBRK: exits {'TP': 118, 'SL': 270, 'TIME': 66, 'END': 0} · failed: dev>0, stress>0, beats_placebo_t>=2 · 2023 -0.638 (2), 2024 0.012 (141), 2025 -0.202 (142), 2026 0.146 (169)
* L_VP: exits {'TP': 167, 'SL': 444, 'TIME': 122, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.368 (9), 2024 -0.179 (260), 2025 -0.014 (235), 2026 -0.095 (229)
* L_VP_H1: exits {'TP': 78, 'SL': 230, 'TIME': 65, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 0.872 (4), 2024 -0.236 (134), 2025 0.083 (118), 2026 -0.225 (117)
* L_SYS_RTH: exits {'TP': 51, 'SL': 149, 'TIME': 107, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2 · 2023 -0.428 (3), 2024 -0.007 (111), 2025 -0.042 (96), 2026 -0.002 (97)
* L_SYS_VHI: exits {'TP': 10, 'SL': 24, 'TIME': 21, 'END': 0} · failed: n>=100, holdout>0, stress>0, beats_placebo_t>=2 · 2023 -0.201 (1), 2024 0.368 (20), 2025 0.137 (16), 2026 -0.236 (18)
* L_SYS_VLO: exits {'TP': 33, 'SL': 108, 'TIME': 66, 'END': 0} · failed: dev>0, holdout>0, stress>0, beats_placebo_t>=2, mirror<0 · 2023 -0.542 (2), 2024 -0.164 (76), 2025 0.002 (63), 2026 -0.035 (66)
