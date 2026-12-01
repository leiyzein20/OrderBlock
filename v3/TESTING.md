# XAU SMC v3 — test checklist

Run the tests in order. Each line says **which chart**, **where to look** and **what to expect**. Reply "pass", or say
what you saw (a screenshot helps). All times are Philippine time (PHT) unless they say NY. Profile **P-V3** = default
inputs (equity 159.34, spread 0.30, …). Map items are drawn by **XAU SMC v3 · Map**; signals, the position box, the trade panel, news and alerts come from
**XAU SMC v3 · Signals**. Python twins of every numeric test run with
`python -m pytest v3/reference/tests -q` (45 tests, all passing).

Bar Replay tip: right-click the chart → Bar Replay → pick the date → step candle by candle with the ▶| button.

## 0. Install and load

| ID | Chart | Steps | Expected | Pass |
|---|---|---|---|---|
| T0-1 | M5, OANDA:XAUUSD | Paste `XAU_SMC_v3_Map.pine` into a new indicator, Save, Add to chart; then the same with `XAU_SMC_v3_Signals.pine` | No red error in either. Names "XAU SMC v3.0-r13 · Map" and "XAU SMC v3.0-r13 · Signals" in the legend. No yellow warnings and no red runtime error (a red ⚠ next to the indicator name). If an error appears, send the **whole line with its number** and say which script. | ☐ |
| T0-2 | M5 | Reload the chart (F5). Watch the loading time | Loads without "Calculation takes too long". If it does appear: set *Draw history only for the last N bars* (group 17) to 5000 and tell me | ☐ |
| T0-3 | M15, 1H, 4H, 1D | Switch timeframes | No error on any timeframe. 4H/1D: no session boxes, no shading | ☐ |
| T0-4 | M5 | Panels | Map: market dashboard top right (H4, H1, M15, M5, Bias, No-trade, Session, Watch, Levels), feature panel bottom right (header `XAU SMC v3.0-r13 · Map · Simple`, today's session times in PHT), legend bottom left. Signals: trade panel middle right (Simple: News, Signal, Trade, RR · risk), summary bar at the bottom (11 columns Symbol … RR). Nothing overlaps on a desktop-width chart. | ☐ |
| T0-5 | M5 | Order blocks, range | Grey boxes tagged `Demand Zone · OB n/8` / `Supply Zone · OB n/8`; faint red `Premium Zone` above the EQ line and green `Discount Zone` below; `Liquidity Sweep · …` labels at sweep wicks; cyan `Market Shift` labels | ☐ |
| T0-6 | M5, a busy day (Asia, London and NY lines, PDH/PDL, sweeps) | Right edge of the chart and the sweep candles | No two tags print on top of each other; tags that were close are stacked with a small gap while their lines stay at the exact price. A swept level has one *Liquidity Sweep · PDL 3,641.30* label (below a swept low / above a swept high) and no second tag | ☐ |
| T0-8 | M5 | Paste `XAU_SMC_v3_Sessions.pine` into a new indicator, Save, Add to chart | A new pane opens under the chart with a table: header ASIA / LONDON / NEW YORK with today's PHT times; rows Mon … Fri (with dates) + Week; columns Open · High · Low · Close. Today's row tinted with an amber day name. The week's highest High of each session green, lowest Low red. Nothing from the other two scripts covers it. On 4H: "Open a chart of 1 hour or less". | ☐ |
| T0-9 | M5 and M15 | Compare a finished London session in the table with the Map's `London high` / `London low` lines (hover them) | Same high and low to the cent; the Close equals the `London close` line | ☐ |
| T0-10 | M5 | Sessions settings → *Week shown* = Last week; *Add each session's range* on | Last week's five days appear; a Range column is added to each session | ☐ |
| T0-7 | M5 | Settings → 18: change Asia colour, session high/low style to Dashed width 2, liquidity style Dotted, tags Short, label gap 0.5; then panel positions | The lines and tags change accordingly (`AS H`, `PDL`); labels spread further apart; each panel moves to the chosen corner | ☐ |

## 1. Sessions and killzones (S-)

| ID | Chart / date | Where to look | Expected | Pass |
|---|---|---|---|---|
| S-1 | M5, Tue 8 Dec 2026 (or any winter Tuesday) | Session boxes; hover each tag | Asia **08:00–17:00**, London from the **16:00** candle to **01:00** Wed, NY **21:00–06:00** Wed. Tags ASIA / LONDON / NEW YORK; Asia dotted, London dashed, NY solid | ☐ |
| S-2 | M5, a summer date (e.g. Tue 15 Jun 2027, or Tue 16 Jun 2026 in replay) | Hover the tags | London **15:00–00:00**, NY **20:00–05:00**, Asia unchanged | ☐ |
| S-3 | M5, Tue 16 Mar 2027 (or 17 Mar 2026 in replay — US on summer time, UK on winter time) | Boxes and grey shading | London box 16:00–01:00; London KZ shading **14:00–17:00**; NY AM KZ **19:00–22:00**; NY box 20:00–05:00 | ☐ |
| S-5 | M5, winter day | Dotted yellow "Asian range" box | **09:00–13:00**; its high/low become yellow `Asia H` / `Asia L` lines from the 13:00 candle | ☐ |
| S-6 | M5 at about 13:30 | Dashboard *Session* row | `Next: London KZ 15:00 PHT` in winter, `14:00` in summer | ☐ |
| S-7 | M5 and M15, same day | Hover the London tag on both charts | Same high / low to the cent on both charts | ☐ |
| S-8 | 1H, then 4H and 1D | Boxes and shading | 1H: boxes + shading; 4H/1D: none | ☐ |
| S-9 | M5, any Wed 05:55–07:00 | Background and markers | Darker grey rollover shading 05:55–07:05; no SETUP or signal markers inside it | ☐ |
| S-11 | M5, during and after the London session | Purple / blue / orange session lines | `London high` / `London low` follow the session's high / low while it runs; `London open` (dotted) starts at the 16:00 candle (winter); `London close` (dashed) appears when the session ends; all four keep extending to the right until the next London session starts. Same for Asia and New York | ☐ |
| S-12 | M5, any day after 06:00 PHT (winter) | Session boxes and session lines; then Map → group 6 → *Show only today's sessions* OFF | ON (default): only today's Asia / London / New York boxes and lines; yesterday's are gone from 06:00 PHT (05:00 in summer). OFF: earlier days are back | ☐ |
| S-13 | M5, winter weekday | Teal dashed box `LDN / NY OVERLAP` | From the **21:00** candle to **01:00** PHT (summer 20:00–00:00); tag at the bottom of the box; hover: high / low and "both London and New York are open". Sessions table: fourth group LDN/NY OVERLAP whose High ≤ both the London and New York High of that day | ☐ |
| S-10 | M5, Mon 1 Dec 2025 (the screenshot's date) | Hover the tags | Asia 08:00–17:00, London **16:00–01:00**, NY **21:00–06:00** | ☐ |

## 2. Previous day / week levels (D-)

| ID | Chart / date | Where to look | Expected | Pass |
|---|---|---|---|---|
| D-1 | Python | `test_d1_gold_day_roll` | 16:55 NY → day 8; 17:00 NY → day 9 (06:00 PHT Wed) | ☐ |
| D-2 | M5 and M15, any Tuesday 06:00 candle | Yellow `PDH` / `PDL` lines, Data Window `PDH` / `PDL` | Values = high / low of the previous 17:00→17:00 NY day; the line starts at the candle that made it; same values on M5 and M15 | ☐ |
| D-3 | M5, first candle of a Monday (07:00 PHT winter) | PDH / PDL | Equal to **Friday's** gold-day high / low | ☐ |
| D-5 | M5 | Hover the last dashboard row | Write down `D bar opens HH:mm NY` here: ______ . If not 17:00/18:00 and *PDH/PDL source* = Daily feed → row shows `D bar ≠ gold day → intraday PDH/PDL` | ☐ |
| D-7 | M5, a Monday | Yellow `PWH` / `PWL` | Previous week's high / low | ☐ |
| D-8 | M5, Wed 06:00 candle | Yellow lines | Tuesday's PDH/PDL and session lines disappear; new PDH/PDL appear | ☐ |

## 3. MTF rows and bias (M-)

| ID | Chart | Where to look | Expected | Pass |
|---|---|---|---|---|
| M-1 | M5 | Rows H4, H1, M15, M5 | Each row is Bullish / Bearish / Ranging / Ranging (▲/▼) / — ; M5 shows an internal arrow like `Bearish (i▲)` | ☐ |
| M-2 | M5 | Bias row when H4 and H1 disagree | `WAIT: H4 ▲ H1 ▼` (or the mirror); no SETUP or signals that day while it lasts | ☐ |
| M-4 | M5, Bar Replay | Step across a full hour; watch the H1 row | The H1 row can change only on the candle that closes the hour (never in the middle of the hour) | ☐ |
| M-5 | M5 with very little history (Bar Replay at the start of the loaded data) | Rows and No-trade | `—` and `warming up`, no signals | ☐ |
| M-6 | Any day when H4 Bullish, H1 Bearish | Signals | WAIT and no SELL signal | ☐ |
| M-7 | M5 and M15 at the same time | H4 / H1 / M15 rows | Identical on both charts; M15 chart's M5 row reads `open M5` | ☐ |
| M-10 | M5, a trending day | `BOS` / `CHoCH` (solid) and `iBOS` / `iCHoCH` (dashed, small) labels and lines | Up to 10 major and 8 minor breaks are visible on any preset. A BOS sits on the candle range between the broken high/low and the breaking candle; the breaking M15 candle's **body** closed beyond the line. Hover: BOS / CHoCH / iBOS / iCHoCH / *minor CHoCH: pullback warning* explanation and price | ☐ |
| M-11 | M5, same day | `HH` `HL` `LH` `LL` labels (normal size) | Major swings only: in an uptrend the labels alternate HH, HL, HH, HL; at a CHoCH down the top of the last rally is labelled (usually the final `HH`), and from the next BOS down the labels are `LL` and `LH`. Labels appear when the break confirms them (a swing is only major once structure breaks), so they print a few candles after the swing itself. Each high label is on top of a real M15 swing high; hover shows its price and the previous major one | ☐ |
| M-13 | M5, zoom in on a BOS and an iBOS | Line ends and words | Each line starts on the exact 5-minute candle whose wick made the high / low and ends on the candle that closed beyond it. The word sits right on the line (above for a broken high, below for a broken low), never far away. No `iBOS` printed on top of a `BOS` at the same break | ☐ |
| M-14 | M5, dark theme | All lines | Session lines, liquidity, BOS (solid) / iBOS (dashed), EQ (dotted) and box borders are clearly visible at default settings; Map group 18 width settings make them thinner or thicker | ☐ |
| M-15 | M5 | Map group 19: Demand zone = Border only; FVG = Fill only; Premium = Hidden; Asia box fill opacity 30% and text red; Signals group 15: TP box = Hidden | Demand zones show only their green edge; FVGs have no border; the premium band disappears; the Asia box is darker with red tag text; a new trade shows only the red SL box (the TP tags on the right stay). Nothing else changes (signals and alerts are identical) | ☐ |
| M-12 | M5 | Map group 18 → *Swing labels* = Both, then Off; major structure keep = 3 | Both: extra faint small HH/HL/… on the small internal swings. Off: no swing labels. Keep 3: only the last 3 BOS/CHoCH remain | ☐ |
| M-9 | Hover the H1 row | Tooltip | Shows the protected level, CHOP and, when the close is on the wrong side of EMA50, `weak … info only` | ☐ |

## 4. No-trade zone (N-)

| ID | Chart | Where to look | Expected | Pass |
|---|---|---|---|---|
| N-1, N-2, N-3, N-8 | Python | `test_n1_chop`, `test_n2_flat_window`, `test_n3_hysteresis`, `test_n8_er_flat` | 47.47 / 39.01 / 67.89; 100.0; F T T T F; ER 0.0 | ☐ |
| N-1b | M15 | Add TradingView's built-in *Choppiness Index* (length 14); Data Window `chop15` | Within about 0.05 of the built-in on closed candles | ☐ |
| N-3b | M5 | No-trade row over a choppy afternoon | Turns ON at CHOP ≥ 61.8 and OFF only below 58.8 | ☐ |
| N-6 | M5, a quiet holiday-like session | No-trade row | `NO-TRADE: dead volatility 0.5x` | ☐ |
| N-7 | M5, a news candle | No-trade row | `OK ⚡ news-like bar` (warning, no block) | ☐ |
| N-10 | M5, Data Window `ntz` | Three M5 candles inside one M15 candle | `ntz` from CHOP / whipsaw / EQ crosses changes only on the first M5 candle after an M15 close (dead volatility is M5-based and may change any candle) | ☐ |

## 5. News (W-)

| ID | Chart / date | Where to look | Expected | Pass |
|---|---|---|---|---|
| W-1…W-4 | Python | `test_w1_nfp` … `test_w4_dst` | NFP 21:30 PHT, block 21:00–22:00; FOMC block 02:30–04:00; tier 2 22:45–23:15; DST: 21:30 then 20:30 | ☐ |
| W-5 | M5, Fri 4 Dec 2026, 20:30 and 21:00 candles | News row, background | 20:30 amber `NEWS: NFP 21:30 PHT (in 60 min)`; 21:00 red `BLOCK: NFP 21:30 PHT` + red shading until 22:00 | ☐ |
| W-6 | Python + dashboard | `test_default_list_and_w6_expiry`; row text | `list to 29 Jun 2027`; after 22 Jun 2027 it says `update news list` | ☐ |
| W-7 | M5 | Add these 3 lines to the news list: `2027-13-01 08:30 X 1`, `2027-01-08 25:00 NFP 1`, `2027-01-08 08:30 NFP` | News row ends with `· 3 bad news lines`; the other events still work. Remove them afterwards | ☐ |
| W-8 | M5 | Hover the News row before an ISM event | `(unconfirmed)` | ☐ |
| W-9 | M5, a CPI day, setup at 21:05 | Signal row / SKIP tag | `SKIP NEWS`; a pending limit placed earlier shows `CANCELLED C6 NEWS` at 21:00 | ☐ |
| W-11 | M5 | Set *Ad-hoc news 1* to 2026-12-16 21:00 (your chart time zone) | Red block 20:30–21:30 PHT | ☐ |
| W-12 | M5, Thu 10 Dec 2026 | News row | `· post-FOMC` from the FOMC block until 18:00 (end of the London KZ) | ☐ |

## 6. Signals, grades and modes (Q-)

| ID | Chart | Steps | Expected | Pass |
|---|---|---|---|---|
| Q-1 | Python | `test_q1_first_fail_order` | First failure = BIAS; bits keep every failure | ☐ |
| Q-3 | M5 | Find a `SKIP LIQ` (Debug log) or switch *Mode* to Log-all | Strict: no box. Log-all: grey dotted ghost box tagged `✖ LIQ · B` (grade out of 7) | ☐ |
| Q-4 | M5 | Watch an order block that already shows `tapped` | A second touch never creates a SETUP or a signal | ☐ |
| Q-5 | M5 | Set *Alert from grade* = A | A grade-B signal is drawn but does not alert; grade C is faint and never alerts | ☐ |
| Q-6 | M5, Debug mode on | Switch Simple → Standard → Pro → Custom and Strict ↔ Log-all | The `CAND` / `OUT` lines in Pine Logs and the Stats row stay the same; only drawings and alerts change | ☐ |
| Q-7 | Python + Bar Replay | `test_q7_grades`; on a real London setup hover the signal | Score 5 → A; CHOP 45 → 4 (B); + equal lows → 3 (B); + sweep in Asia → 2 (C). Tooltip lists ✔/✖ for 9 gates and 6 score items | ☐ |
| Q-8 | M5 | Mode = Log-all | No alert fires at all; ghost boxes drawn | ☐ |
| Q-9 | Python | `test_q9_shadow_stats`; then `python -m v3.reference.tools.shadow_stats LOG` on your exported Pine Logs | allowed +0.50R (n 4), blocked −0.33R (n 6) | ☐ |
| Q-11 | M5 alert history | A bar with two events | One message with both events joined by ` // `, each with its `[SEVERITY]` | ☐ |
| Q-12 | M15 | Same day as an M5 signal | SETUP marker + `[ENTRY] SETUP … prov x/5 … open M5`; no position box; Signal row `Open M5 for the trigger` | ☐ |
| Q-20 | M5, a day with H4 and H1 agreeing, before any setup | Summary bar and trade panel | Signal `PLAN BUY` (amber) with Entry = a zone `3,640.10–3,649.00`, TP1, TP2, SL and `1 : 2.0 plan`; hover explains it is not a signal. On M15 the same PLAN shows | ☐ |
| Q-21 | M5, a setup blocked by `SKIP RR` | Summary bar | Signal `SKIP RR`, and Entry / TP1 / TP2 / SL / RR are filled in (not `—`) | ☐ |
| Q-22 | M5, the morning after a setup (no setup yet today) | Summary bar | `LAST BUY B` (or `LAST SKIP …`) with yesterday's numbers; trade panel Signal row shows the day and time | ☐ |
| Q-23 | M5, an order block touched in London | Map | The block shows `· tapped` for 4 M15 candles after the touch, then disappears. An FVG disappears once a candle closes beyond its middle or price fills it. At 06:00 PHT (05:00 summer) all of yesterday's order blocks are gone. Group 19 *Remove used order blocks and gaps* OFF brings the touched ones back | ☐ |
| Q-24 | M5, live market | Trade panel, last row | `LIVE 14:32:18 PHT · candle closes in 2:41`: the seconds move with each price update and the countdown restarts at every new candle. Weekend: `market closed · last candle …`. When the forming candle dips into the nearest fresh order block the Signal row says `Touching … NOW`, and the SETUP marker appears right after that candle closes | ☐ |

## 7. Trade management (TM)

TM1–TM12 run in Python (`test_tm*`). On the chart, check the drawing of one real signal:

| ID | Chart | Where to look | Expected | Pass |
|---|---|---|---|---|
| TM-chart-1 | M5, any signal | Position box | Green box entry ↔ TP2, red box entry ↔ SL; dashed TP1 / TP3 lines; right-edge tags `TP2 … · +2R · +$…`, `BUY 0.01 @ … · risk $… (x.x%) AMBER` (amber text), `SL … · -1R · -$…`, `TP1 ref …`, `TP3 ref … · PDH 3.8R` | ☐ |
| TM-chart-2 | M5 | Rows Entry / SL / TP / RR / Lots·risk | Same numbers as the tags; `RR 1:2.0 (TP2) · net 1:1.8 …` | ☐ |
| TM-chart-3 | M5 | When TP1 is touched | `[MGMT] TP1 … hit (+1R) | plan holding to TP2 | optional: SL to BE …`; TP1 label gets ✔ | ☐ |
| TM-chart-4 | M5 | When the trade closes | Badge `✔ TP2 +2.0R +$8.30` or `✖ SL -1.0R -$4.60`; box stops at the exit candle | ☐ |
| TM-chart-5 | M5 | A trade still open at 05:55 (16:55 NY) | Closed `DAY END` at that candle's close | ☐ |
| TM5-chart | M5 | A setup with a stop > $4.48 | Grey `SKIP SIZE · 0.01 lot risks 5.2% > 3.0% · max stop at 3.0% = $4.48` (+ limit hint) | ☐ |
| TM4-chart | M5 | A setup with liquidity within 2R | `SKIP RR · NY L 3,657.10 at 1.3R` | ☐ |

## 8. Debug workflow (when something looks wrong)

1. Settings → group 17 → **Debug mode** on; set *Debug from / to* to a 2–3 day window.
2. Open **Pine Logs** (the editor's "…" menu). Copy everything into a text file.
3. Send the file (or run `python -m v3.reference.tools.shadow_stats yourfile.txt`). Lines: `NEWS`, `NEWSERR`, `CAND`
   (every candidate with its gate bits, score, grade, levels), `OUT` (simulated result, MFE/MAE), `NTZ` (state changes),
   `BAR` (zone candles, when *Dump zone-TF candles* is on).
4. Pine Logs keep the last 10,000 lines, so use short windows.

## 9. Forward-test plan (from the strategy, §15)

Freeze the defaults, record the build tag (`v3.0-r1`), run on **demo** or keep a second chart in Log-all, and collect
**100+ setups** including blocked and unfilled ones. Judge each filter by allowed vs blocked expectancy in R, net of spread
— not by win rate. Change one setting per sample.
