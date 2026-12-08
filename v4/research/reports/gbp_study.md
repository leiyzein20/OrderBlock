# GBPUSD study (Addendum Q): how GBPUSD moves, breakout warning, scalp setups, $5–10 an hour check

Data: Twelve Data GBP/USD 5-minute candles, 2020-03-18 → 2026-12-08 (498,341 candles, weekend removed; see `data/README.md`). Design period 2020-04-01 → 2023-06-30, check period 2023-07-01 → 2026-12-08. Cost 0.9 pip a trade (Pepperstone Razor: about 0.2 pip spread + $7 a lot round-trip commission = 0.7 pip); stress cost 1.5 pip. Money at 0.04 lot: 1 pip = $0.40. Rules frozen in `prereg_v4.md` Addendum Q before any result was seen; nothing below was tuned after the results.

Times: New York (NY) clock. Philippine time (PHT) = NY + 12 h from mid-March to early November (US summer time), NY + 13 h in the northern winter (now, early November to mid-March). The hourly table gives the PHT start of each hour as summer / winter.

## Verdict

**No setup passed the frozen rule.** All six 5-minute scalp setups (pullback, rally, breakout, retest, London breakout, Asian-range fakeout) lost money after costs in both periods — also with the filters the gate rule adopted (London + NY window, fast market) — and the gold SN1 model moved to GBPUSD was not clearly better than random entries. The Signals script therefore shows grey PRACTICE marks only, off by default, with these numbers in its table.

**Breakout warning:** failed. After a squeeze (narrow Bollinger width and a quiet hour), a big move in the next hour was *less* likely than usual for that hour (11 % vs 17 % in the design period, 12 % vs 18 % in the check period), and when one came it went with the H1 trend only 49 % / 48 % of the time (a coin flip). So the Map does not show a squeeze warning.

## Q0 How GBPUSD moves

Median daily range 88 pips; median Asian range (19:00–02:00 NY) 28 pips.

### Each hour (one-hour candles, both periods)

A *perfect trade* is the best move from the hour's open in either direction, with hindsight, minus the 0.9-pip cost — the most any entry at the open could have made. $5 at 0.04 lot = 12.5 pips; $10 = 25 pips.

| NY hour | PHT start (summer / winter) | median range (pips) | range ≥ 12.5 | range ≥ 25 | perfect ≥ 12.5 | perfect ≥ 25 | median open→close (pips) |
|---|---|---|---|---|---|---|---|
| 00:00 | 12:00 / 13:00 | 9.0 | 22 % | 2 % | 12 % | 1 % | 4.0 |
| 01:00 | 13:00 / 14:00 | 11.5 | 43 % | 6 % | 23 % | 3 % | 5.0 |
| 02:00 | 14:00 / 15:00 | 19.0 | 82 % | 28 % | 58 % | 16 % | 8.8 |
| 03:00 | 15:00 / 16:00 | 22.5 | 91 % | 41 % | 70 % | 23 % | 10.0 |
| 04:00 | 16:00 / 17:00 | 21.0 | 88 % | 35 % | 64 % | 20 % | 9.0 |
| 05:00 | 17:00 / 18:00 | 18.5 | 80 % | 26 % | 55 % | 15 % | 8.0 |
| 06:00 | 18:00 / 19:00 | 18.5 | 80 % | 26 % | 55 % | 14 % | 8.0 |
| 07:00 | 19:00 / 20:00 | 19.0 | 82 % | 28 % | 57 % | 16 % | 8.1 |
| 08:00 | 20:00 / 21:00 | 25.0 | 92 % | 49 % | 73 % | 30 % | 11.0 |
| 09:00 | 21:00 / 22:00 | 25.5 | 94 % | 51 % | 75 % | 32 % | 11.0 |
| 10:00 | 22:00 / 23:00 | 28.0 | 96 % | 59 % | 82 % | 38 % | 12.0 |
| 11:00 | 23:00 / 00:00 | 21.0 | 88 % | 34 % | 65 % | 19 % | 9.5 |
| 12:00 | 00:00 / 01:00 | 16.5 | 72 % | 17 % | 46 % | 9 % | 7.0 |
| 13:00 | 01:00 / 02:00 | 14.5 | 60 % | 11 % | 36 % | 7 % | 6.0 |
| 14:00 | 02:00 / 03:00 | 13.0 | 52 % | 12 % | 31 % | 8 % | 6.0 |
| 15:00 | 03:00 / 04:00 | 10.6 | 37 % | 7 % | 21 % | 4 % | 4.5 |
| 16:00 | 04:00 / 05:00 | 8.5 | 22 % | 3 % | 10 % | 2 % | 3.5 |
| 17:00 | 05:00 / 06:00 | 11.0 | 38 % | 3 % | 16 % | 2 % | 2.8 |
| 18:00 | 06:00 / 07:00 | 8.0 | 21 % | 4 % | 13 % | 3 % | 3.5 |
| 19:00 | 07:00 / 08:00 | 8.6 | 24 % | 4 % | 13 % | 3 % | 4.0 |
| 20:00 | 08:00 / 09:00 | 12.5 | 48 % | 8 % | 28 % | 4 % | 5.4 |
| 21:00 | 09:00 / 10:00 | 12.0 | 47 % | 7 % | 26 % | 4 % | 5.0 |
| 22:00 | 10:00 / 11:00 | 10.0 | 29 % | 3 % | 15 % | 2 % | 4.5 |
| 23:00 | 11:00 / 12:00 | 8.7 | 21 % | 2 % | 11 % | 1 % | 3.5 |

London + New York window (02:00–12:00 NY = 14:00–24:00 PHT in summer, 15:00–01:00 in winter): median hourly range 21.5 pips; a perfect trade reached 12.5 pips ($5) in 65 % of hours and 25 pips ($10) in 22 % of hours.

### Speed and consistency by session

| session (NY) | 5-min candles ≥ 5 pips | median 5-min range | median ATR(14) 5-min | median ER(12) | minutes to a 10-pip move from the session open (median) | 10 pips within 60 min | lag-1 autocorrelation 5 m / 15 m / 1 h |
|---|---|---|---|---|---|---|---|
| Asia 19:00–02:00 | 12 % | 2.5 | 2.9 | 0.24 | 85 | 26 % | -0.057 / -0.053 / -0.082 |
| London 02:00–08:00 | 50 % | 5.0 | 5.2 | 0.25 | 30 | 77 % | -0.028 / -0.035 / -0.026 |
| Overlap 08:00–12:00 | 65 % | 6.1 | 6.7 | 0.25 | 25 | 87 % | -0.022 / -0.014 / -0.023 |
| NY afternoon 12:00–17:00 | 23 % | 3.2 | 4.4 | 0.24 | 35 | 68 % | -0.037 / -0.024 / -0.006 |

ER(12) = net move over 12 candles ÷ sum of candle moves (1 = straight line, 0 = all back-and-forth). The autocorrelations are all slightly negative: a 5-minute, 15-minute or 1-hour move is slightly more likely to be partly reversed than continued. That is the main reason the trend-following entries below did worse than random.

London (02:00–08:00 NY) vs the Asian range, 1739 days: broke only the Asian high 33 %, only the low 33 %, **both sides 32 %**, neither 2 %. London almost always takes out at least one side of the Asian range, and on a third of days it takes out both — the 'Judas swing' / stop hunt that smart-money courses describe is real as a pattern, but trading it (S6 below) did not pay after costs.

### Fakeouts (a close beyond the level, then a close back inside within 6 candles = 30 minutes)

| level | period | breaks | fakeout rate | failed breaks: median / 75th-percentile push beyond the level (pips) |
|---|---|---|---|---|
| 2-hour H/L | check | 18,302 | 61 % | 3.0 / 5.0 |
| 2-hour H/L | design | 16,814 | 62 % | 4.5 / 7.5 |
| Asian range | check | 914 | 60 % | 4.0 / 6.1 |
| Asian range | design | 885 | 60 % | 6.0 / 9.5 |
| Previous day H/L | check | 833 | 59 % | 4.0 / 6.8 |
| Previous day H/L | design | 784 | 56 % | 5.5 / 10.0 |
| Round 00/50 | check | 11,070 | 62 % | 3.5 / 6.0 |
| Round 00/50 | design | 13,900 | 62 % | 5.0 / 8.5 |

About 6 in 10 breaks of a 2-hour high/low, the Asian range, the previous day's high/low or a 00/50 round number closed back inside within 30 minutes, in every main session; the breaks that failed went only 3–6 pips beyond the level (median) before coming back. Most 'breakouts' on GBPUSD 5-minute charts are fakeouts.

## Q1 Breakout warning (squeeze)

| period | squeeze candles | P(big move next hour) after a squeeze | same hours, all candles | difference | with H1 trend | fakeout after a squeeze / other breaks |
|---|---|---|---|---|---|---|
| design | 43,307 | 11.0 % | 17.2 % | -6.3 pts | 49 % | 62 % / 61 % |
| check | 45,011 | 11.6 % | 18.1 % | -6.5 pts | 48 % | 62 % / 60 % |

Rule: the warning goes into the Map only if it raises the chance of a big move by ≥ 10 points in both periods. Result: failed; direction not predictable.

## Q2 Scalp setups (5-minute, entry at the signal close, target 1.5R, time stop 1 hour, stop ≥ 3 pips)

Mean R is per trade after the 0.9-pip cost (1R = the stop distance). Random = random entries in the same trend state, session and side with the same stop sizes; t = how far the setup is from random (≥ 2 needed in the check period). $ per window hour = net profit of trades opened 02:00–12:00 NY ÷ hours of that window, at 0.04 lot.

| setup | period | trades | a day | win % | mean R before cost | mean R [95 % range] | random mean R | t | net pips a trade | median stop (pips) | $ a window hour | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 PULLBACK | design | 6,254 | 7.4 | 40 | -0.066 | -0.185 [-0.21, -0.16] | -0.125 | -4.6 | -1.46 | 9.0 | -0.14 |  |
| S1 PULLBACK | check | 6,480 | 7.2 | 39 | -0.042 | -0.195 [-0.22, -0.17] | -0.154 | -3.1 | -1.19 | 6.5 | -0.13 | PRACTICE |
| S2 RALLY | design | 3,884 | 4.6 | 39 | -0.071 | -0.189 [-0.22, -0.16] | -0.133 | -3.2 | -1.41 | 8.7 | -0.08 |  |
| S2 RALLY | check | 4,228 | 4.7 | 40 | -0.033 | -0.192 [-0.22, -0.16] | -0.160 | -1.9 | -1.07 | 6.2 | -0.07 | PRACTICE |
| S3 BREAKOUT | design | 2,112 | 2.5 | 38 | -0.089 | -0.229 [-0.28, -0.18] | -0.149 | -3.3 | -1.54 | 7.1 | -0.06 |  |
| S3 BREAKOUT | check | 2,202 | 2.5 | 39 | -0.053 | -0.234 [-0.28, -0.19] | -0.182 | -2.2 | -1.09 | 5.2 | -0.03 | PRACTICE |
| S4 RETEST | design | 1,567 | 1.8 | 38 | -0.048 | -0.252 [-0.31, -0.19] | -0.205 | -1.5 | -1.07 | 4.3 | -0.02 |  |
| S4 RETEST | check | 1,618 | 1.8 | 39 | -0.017 | -0.255 [-0.31, -0.20] | -0.231 | -0.8 | -1.04 | 3.2 | -0.03 | PRACTICE |
| S5 LONDON BREAKOUT | design | 838 | 1.0 | 38 | -0.071 | -0.120 [-0.20, -0.04] | -0.050 | -1.7 | -1.84 | 19.2 | -0.07 |  |
| S5 LONDON BREAKOUT | check | 885 | 1.0 | 40 | -0.020 | -0.087 [-0.17, -0.01] | -0.062 | -0.6 | -1.40 | 14.0 | -0.06 | PRACTICE |
| S6 ASIAN FAKEOUT | design | 707 | 0.8 | 40 | +0.009 | -0.137 [-0.23, -0.05] | -0.125 | -0.3 | -0.82 | 7.1 | -0.03 |  |
| S6 ASIAN FAKEOUT | check | 717 | 0.8 | 39 | -0.018 | -0.201 [-0.29, -0.11] | -0.169 | -0.7 | -0.90 | 5.1 | -0.03 | PRACTICE |

Whole sample at the 1.5-pip stress cost: S1 -0.280; S2 -0.283; S3 -0.339; S4 -0.401; S5 -0.142; S6 -0.280.

### Filters adopted by the gate rule, and the filtered setups through the decision rule

A label that adds ≥ 0.05 R in both periods and keeps ≥ 40 % of trades becomes a filter (see the label table below). The filtered setups were simulated again from their signals and judged by the same decision rule.

| setup | filters | period | trades | a day | win % | mean R before cost | mean R [95 % range] | random mean R | t | $ a window hour | decision |
|---|---|---|---|---|---|---|---|---|---|---|---|
| S1 PULLBACK | fast + window | design | 2,416 | 2.8 | 44 | -0.004 | -0.075 [-0.11, -0.03] | -0.080 | +0.3 | -0.10 |  |
| S1 PULLBACK | fast + window | check | 2,602 | 2.9 | 41 | -0.021 | -0.122 [-0.16, -0.08] | -0.099 | -1.2 | -0.14 | PRACTICE |
| S2 RALLY | window | design | 1,910 | 2.3 | 42 | -0.016 | -0.100 [-0.15, -0.05] | -0.089 | -0.4 | -0.08 |  |
| S2 RALLY | window | check | 2,155 | 2.4 | 42 | +0.025 | -0.099 [-0.15, -0.05] | -0.123 | +1.0 | -0.06 | PRACTICE |
| S3 BREAKOUT | window | design | 854 | 1.0 | 39 | -0.061 | -0.158 [-0.23, -0.08] | -0.104 | -1.4 | -0.06 |  |
| S3 BREAKOUT | window | check | 968 | 1.1 | 42 | -0.003 | -0.141 [-0.21, -0.07] | -0.139 | -0.1 | -0.03 | PRACTICE |
| S4 RETEST | fast + window | design | 573 | 0.7 | 42 | +0.036 | -0.124 [-0.22, -0.03] | -0.161 | +0.7 | -0.01 |  |
| S4 RETEST | fast + window | check | 637 | 0.7 | 39 | -0.031 | -0.232 [-0.32, -0.14] | -0.195 | -0.8 | -0.03 | PRACTICE |

Whole sample at 1.5 pip, filtered: S1 -0.157; S2 -0.170; S3 -0.228; S4 -0.302.

### Variants (mean R design / check; a variant replaces the default only if it is ≥ 0.05 R better in both)

| setup | default 1.5R / 1h | 1R / 1h | 2R / 1h | 1.5R / 30m | 1.5R / 2h | adopted |
|---|---|---|---|---|---|---|
| S1 PULLBACK | -0.18 / -0.19 | -0.18 / -0.20 | -0.19 / -0.19 | -0.18 / -0.19 | -0.20 / -0.21 | default 1.5R / 1h |
| S2 RALLY | -0.19 / -0.19 | -0.20 / -0.21 | -0.17 / -0.19 | -0.17 / -0.19 | -0.20 / -0.19 | default 1.5R / 1h |
| S3 BREAKOUT | -0.23 / -0.23 | -0.21 / -0.23 | -0.23 / -0.23 | -0.22 / -0.22 | -0.24 / -0.24 | default 1.5R / 1h |
| S4 RETEST | -0.25 / -0.25 | -0.25 / -0.27 | -0.26 / -0.23 | -0.26 / -0.24 | -0.26 / -0.26 | default 1.5R / 1h |
| S5 LONDON BREAKOUT | -0.12 / -0.09 | -0.11 / -0.08 | -0.13 / -0.06 | – | – | default 1.5R / 1h |
| S6 ASIAN FAKEOUT | -0.14 / -0.20 | -0.14 / -0.22 | -0.13 / -0.21 | – | – | default 1.5R / 1h |

### By session (mean R, design / check)

| setup | Asia | London | Overlap | NY PM |
|---|---|---|---|---|
| S1 PULLBACK | -0.20 / -0.23 (1735/1787) | -0.11 / -0.14 (1613/1707) | -0.09 / -0.09 (1065/1142) | -0.29 / -0.29 (1193/1231) |
| S2 RALLY | -0.23 / -0.28 (1325/1354) | -0.12 / -0.12 (1207/1309) | -0.05 / -0.08 (671/821) | -0.34 / -0.25 (495/544) |
| S3 BREAKOUT | -0.20 / -0.26 (735/690) | -0.17 / -0.16 (544/590) | -0.13 / -0.12 (310/378) | -0.33 / -0.30 (365/389) |
| S4 RETEST | -0.28 / -0.26 (533/496) | -0.19 / -0.18 (416/451) | -0.03 / -0.25 (237/276) | -0.43 / -0.32 (283/287) |
| S5 LONDON BREAKOUT | – / – (0/0) | -0.12 / -0.09 (838/885) | – / – (0/0) | – / – (0/0) |
| S6 ASIAN FAKEOUT | – / – (0/0) | -0.14 / -0.20 (707/717) | – / – (0/0) | – / – (0/0) |

### Labels on S1–S4 (mean R with / without the label, design and check; a label becomes a filter only if it adds ≥ 0.05 R in both and keeps ≥ 40 % of trades)

| setup | consistent (ER ≥ 0.30) | fast (3-candle range ≥ 1.5 ATR) | squeeze before | London + NY window | clear of round number | filters adopted |
|---|---|---|---|---|---|---|
| S1 PULLBACK | -0.12/-0.20, -0.18/-0.20 (16 %) | -0.15/-0.27, -0.17/-0.26 (71 %) | -0.26/-0.13, -0.27/-0.15 (39 %) | -0.10/-0.25, -0.12/-0.25 (44 %) | -0.19/-0.12, -0.19/-0.19 (94 %) | fast, window |
| S2 RALLY | -0.17/-0.23, -0.20/-0.18 (67 %) | -0.19/-0.23, -0.19/-0.18 (96 %) | -0.25/-0.15, -0.29/-0.14 (36 %) | -0.10/-0.27, -0.10/-0.28 (50 %) | -0.19/-0.22, -0.19/-0.28 (94 %) | window |
| S3 BREAKOUT | -0.23/-0.24, -0.24/-0.23 (66 %) | -0.22/-0.34, -0.23/-0.26 (90 %) | -0.26/-0.20, -0.28/-0.19 (47 %) | -0.16/-0.28, -0.14/-0.31 (44 %) | -0.22/-0.34, -0.23/-0.24 (95 %) | window |
| S4 RETEST | -0.24/-0.27, -0.23/-0.29 (63 %) | -0.24/-0.32, -0.24/-0.31 (82 %) | -0.30/-0.21, -0.28/-0.24 (45 %) | -0.13/-0.34, -0.20/-0.30 (45 %) | -0.25/-0.31, -0.26/-0.14 (94 %) | fast, window |

### By year (mean R, both periods)

| setup | 2020 | 2021 | 2022 | 2023 | 2024 | 2025 | 2026 |
|---|---|---|---|---|---|---|---|
| S1 PULLBACK | -0.14 | -0.22 | -0.16 | -0.21 | -0.23 | -0.18 | -0.18 |
| S2 RALLY | -0.14 | -0.22 | -0.17 | -0.25 | -0.18 | -0.17 | -0.20 |
| S3 BREAKOUT | -0.18 | -0.24 | -0.19 | -0.31 | -0.25 | -0.20 | -0.26 |
| S4 RETEST | -0.22 | -0.25 | -0.21 | -0.37 | -0.25 | -0.25 | -0.23 |
| S5 LONDON BREAKOUT | -0.14 | -0.19 | -0.10 | -0.09 | -0.06 | -0.12 | +0.00 |
| S6 ASIAN FAKEOUT | -0.26 | -0.09 | -0.11 | -0.17 | -0.22 | -0.21 | -0.15 |

## S7 The gold SN1 model on GBPUSD (15-minute, 3R, day-end exit)

| version | period | trades | win % | mean R [95 % range] | random mean R | t | median stop (pips) | worst drawdown at 0.04 lot | decision |
|---|---|---|---|---|---|---|---|---|---|
| SN1 (window 18:00-08:00 NY, as frozen) | design | 124 | 41 | +0.075 [-0.15, +0.30] | -0.021 | +0.8 | 42.5 | $291 |  |
| SN1 (window 18:00-08:00 NY, as frozen) | check | 140 | 40 | +0.088 [-0.13, +0.31] | -0.036 | +1.1 | 31.5 | $263 | PRACTICE |
| SN1 without the window | design | 190 | 43 | +0.037 [-0.12, +0.19] | -0.069 | +1.3 | 54.1 | $344 |  |
| SN1 without the window | check | 213 | 43 | +0.031 [-0.12, +0.18] | -0.033 | +0.8 | 37.1 | $311 | PRACTICE |

Slightly positive in both periods but within the range of random entries (t below 2); the frozen version lost in 4 of its 7 calendar years. Its stops (median 31–54 pips = $13–22 at 0.04 lot) are far too wide for a $60 account: its worst run of losses at 0.04 lot was $263–344.

## Q3 The $5–10 an hour check (0.04 lot, $60 balance)

* $5 an hour = 12.5 pips net every hour; $10 = 25 pips. Even a perfect trade with hindsight reached 12.5 pips in 65 % of London + New York hours and 25 pips in 22 % — and that is the whole move from the open, which no real entry catches.
* The tested setups' actual result in that window at 0.04 lot: S1 -0.14 / -0.13 $ an hour; S2 -0.08 / -0.07 $ an hour; S3 -0.06 / -0.03 $ an hour; S4 -0.02 / -0.03 $ an hour; S5 -0.07 / -0.06 $ an hour; S6 -0.03 / -0.03 $ an hour (design / check). All negative.
* No setup passed, so there is no lot size that turns these into $5 an hour; raising the lot only makes the losses bigger. Before costs the six setups averaged -0.09 to +0.01 R a trade (about break-even or slightly worse than random); the cost then decides it, because tight scalps (3–9-pip stops) pay 10–30 % of the risk in cost on every trade.
* Risk at 0.04 lot: a 10-pip stop = $4 (6.7 % of $60); a 20-pip stop = $8 (13 %); five losses in a row at 20 pips = $40 (two-thirds of the account). GBPUSD moving 'only cents' is exactly why the pip value matters: 88 pips a day × $0.40 = about $35 a day of movement against a $60 balance.

