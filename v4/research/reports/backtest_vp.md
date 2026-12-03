# Backtest — volume-profile families (time-at-price profile), XAU/USD M5 2023-12-12 → 2026-12-01

Rules: prereg_v4.md Addendum A. R = result ÷ risk incl. spread.

| Family | n | win | mean R gross | mean R net | mean R stress | dev | 2026 | placebo | t vs placebo | mirror | median risk $ | fits $159 | verdict |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| VP_POC | 6 | 0.33 | 0.000 | 0.000 | 0.000 | 0.000 | — | -0.259 | 0.40 | 0.000 | 5.74 | 0.33 | RESEARCH |
| VP_POC_NOFILTER | 78 | 0.24 | -0.247 | -0.290 | -0.296 | -0.263 | -0.389 | -0.028 | -1.84 | 0.013 | 4.86 | 0.49 | RESEARCH |
| VP_REV | 414 | 0.33 | 0.023 | -0.047 | -0.142 | -0.053 | -0.032 | -0.080 | 0.47 | -0.031 | 3.14 | 0.71 | RESEARCH |
| VP_BRK | 145 | 0.41 | 0.289 | 0.193 | 0.067 | 0.144 | 0.317 | -0.111 | 2.45 | -0.101 | 3.47 | 0.70 | CANDIDATE |
| VP_80 | 103 | 0.42 | 0.276 | 0.187 | 0.085 | 0.285 | -0.053 | -0.049 | 1.03 | 0.119 | 5.56 | 0.43 | RESEARCH |

## By volatility regime (net mean R, n)

| Family | FAST | NORMAL | SLOW |
|---|---|---|---|
| VP_POC | 0.500 (2) | -0.250 (4) | — (0) |
| VP_POC_NOFILTER | -0.500 (30) | 0.001 (36) | -0.607 (11) |
| VP_REV | 0.185 (72) | -0.108 (254) | -0.039 (86) |
| VP_BRK | 0.490 (23) | 0.184 (87) | 0.021 (35) |
| VP_80 | -0.125 (28) | 0.316 (63) | 0.236 (12) |

## Checks failed

* VP_POC: n>=100, dev>0, holdout>0, stress>0, beats_placebo_t>=2, mirror<0
* VP_POC_NOFILTER: n>=100, dev>0, holdout>0, stress>0, beats_placebo_t>=2, mirror<0
* VP_REV: dev>0, holdout>0, stress>0, beats_placebo_t>=2
* VP_BRK: none
* VP_80: holdout>0, beats_placebo_t>=2, mirror<0 · R:R ≥ 2 share 0.58, median target 2.52R
