# How far price runs past a liquidity pool (descriptive, not a rule test)

First time price trades through each Addendum H pool while it is live. Overshoot = furthest point past the pool within 12 candles (1 hour) and 48 candles (4 hours), as quantiles 25 / 50 / 75 / 90 %. "Closed back" = a candle closed back on the near side within 3 candles (15 minutes). dev = 2023-12 → 2025, 2026 = holdout.

| Pool | sample | n | median M5 ATR $ | 1 h overshoot × ATR | 1 h overshoot $ | 4 h overshoot $ | ran > 1 ATR in 1 h | closed back in 15 min |
|---|---|---|---|---|---|---|---|---|
| previous-day low / high | all | 717 | 1.64 | 1.84 / 3.85 / 7.39 / 13.21 | 2.75 / 6.14 / 13.45 / 28.12 | 4.98 / 9.97 / 24.26 / 43.24 | 0.85 | 0.64 |
| previous-day low / high | dev | 489 | 1.15 | 1.82 / 3.72 / 7.33 / 12.31 | 2.00 / 4.80 / 9.33 / 17.26 | 4.22 / 8.37 / 17.00 / 28.48 | 0.85 | 0.64 |
| previous-day low / high | 2026 | 228 | 2.85 | 1.90 / 4.21 / 8.16 / 15.38 | 5.19 / 11.98 / 27.01 / 43.87 | 8.55 / 24.17 / 41.71 / 80.27 | 0.86 | 0.64 |
| Asian range low / high | all | 1076 | 1.91 | 0.97 / 2.07 / 4.00 / 6.77 | 1.66 / 4.07 / 8.42 / 17.34 | 3.71 / 7.97 / 16.60 / 31.91 | 0.74 | 0.67 |
| Asian range low / high | dev | 768 | 1.41 | 1.01 / 2.24 / 4.08 / 6.80 | 1.34 / 3.16 / 6.41 / 12.12 | 3.17 / 6.36 / 12.44 / 21.88 | 0.75 | 0.67 |
| Asian range low / high | 2026 | 308 | 4.03 | 0.84 / 1.88 / 3.72 / 6.70 | 3.44 / 7.32 / 15.45 / 27.79 | 6.97 / 15.32 / 30.07 / 49.00 | 0.72 | 0.69 |
| equal M15 lows / highs | all | 2205 | 2.06 | 0.91 / 2.01 / 3.65 / 6.17 | 1.52 / 3.76 / 8.70 / 17.32 | 3.34 / 7.74 / 17.64 / 34.20 | 0.73 | 0.66 |
| equal M15 lows / highs | dev | 1518 | 1.47 | 0.94 / 2.00 / 3.62 / 6.07 | 1.27 / 2.90 / 5.82 / 11.52 | 2.56 / 5.62 / 12.38 / 23.07 | 0.73 | 0.67 |
| equal M15 lows / highs | 2026 | 687 | 3.91 | 0.87 / 2.01 / 3.72 / 6.30 | 3.32 / 7.84 / 15.20 / 26.94 | 7.01 / 15.96 / 31.97 / 50.99 | 0.71 | 0.65 |
| latest M15 swing low / high | all | 9135 | 2.38 | 0.80 / 1.73 / 3.33 / 5.69 | 1.58 / 3.92 / 8.60 / 16.84 | 3.45 / 8.17 / 17.52 / 32.87 | 0.70 | 0.67 |
| latest M15 swing low / high | dev | 6315 | 1.68 | 0.80 / 1.70 / 3.32 / 5.59 | 1.24 / 2.97 / 6.09 / 11.11 | 2.75 / 6.11 / 12.33 / 22.08 | 0.69 | 0.67 |
| latest M15 swing low / high | 2026 | 2820 | 4.18 | 0.82 / 1.80 / 3.35 / 6.20 | 3.55 / 7.94 / 15.12 / 28.40 | 7.44 / 16.44 / 30.66 / 53.00 | 0.70 | 0.66 |
