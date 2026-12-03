# VP_BRK robustness (exploratory, not pre-registered)

Frozen rule: prereg_v4.md Addendum A (first killzone close across the prior day's VAH / VAL, H4 + H1 trend agrees, stop beyond the candle + $0.40 and ≥ $1.50, target 2R, exit 16:55 New York). Net of a $0.30 spread unless stated. One setting changed per row. CI = 95% bootstrap range of the mean.

| Variant | n | win | mean R | 95% CI |
|---|---|---|---|---|
| **frozen rule** | 145 | 0.41 | +0.193 | -0.05 … +0.44 |
| no H4 + H1 trend filter | 399 | 0.34 | +0.012 | -0.13 … +0.15 |
| target 1.5R | 145 | 0.44 | +0.096 | -0.11 … +0.31 |
| target 3R | 145 | 0.33 | +0.259 | -0.03 … +0.58 |
| London killzone only | 88 | 0.39 | +0.136 | -0.15 … +0.46 |
| New York killzone only | 107 | 0.36 | +0.034 | -0.23 … +0.29 |
| any time 03:00–12:00 | 146 | 0.38 | +0.138 | -0.09 … +0.37 |
| spread $0.50 | 145 | 0.37 | +0.089 | -0.15 … +0.34 |
| stop buffer $0.80 | 145 | 0.39 | +0.151 | -0.09 … +0.41 |
| 30 profile rows | 151 | 0.35 | +0.020 | -0.20 … +0.25 |
| 100 profile rows | 148 | 0.41 | +0.222 | -0.00 … +0.46 |
| only stops ≤ $4.78 (fit $159 at 3%, 0.01 lot) | 102 | 0.35 | +0.056 | -0.21 … +0.35 |
| longs only | 84 | 0.39 | +0.168 | -0.15 … +0.49 |
| shorts only | 61 | 0.43 | +0.228 | -0.14 … +0.58 |

Median time in trade: 35 minutes.

Reading: the frozen rule's +0.19R rests on the trend filter (+0.01R without it), on 60 rows (+0.02R with 30) and on 2025–26 (2024 lost). The trades a $159 account can take at 0.01 lot averaged +0.06R. Treat it as a practice setup, not an edge.
