# XAU SMC v2: test checklist

Use **OANDA:XAUUSD** (or your broker's feed). Every time below is Philippine Time (PHT) unless it says New York (NY). In US winter, PHT = NY + 13 h; from 14 March 2027, PHT = NY + 12 h.

**Where to look**
- **Data Window**: right toolbar, the stacked-layers icon (Alt+D). Turn on *Debug mode* (settings group 10) to see the extra values ("Nearest OB top", "closeRef", "HTF0: daily bars seen", …).
- **Pine Logs**: Pine Editor → "…" → *Pine Logs*. With Debug mode on, the script writes one line per event inside the debug date window (`EVT;…`, `LVL;…`, `ORD;…`).
- **Bar Replay**: the Replay button on the top toolbar.

This is build **v2.2**: two scripts, **XAU SMC v2.2 Map** and **XAU SMC v2.2 Trade**, both on the same chart. Groups 0–4 and 6 test the Map (group 0 also the Trade); group 5 tests the Trade script. Please run the groups **in order**: if group 0 fails, stop and send the error before testing the rest. For each failure, send the test ID, a screenshot and the candle time.

---

## Group 0 · It loads, timeframes and probes

| ID | Chart | Steps | Expected | Pass |
|---|---|---|---|---|
| **V1-C2** | 1m, 5m, 15m, 1H, 2H, 3H, 4H, 1D | Add both scripts; switch through all 8 timeframes | No red error and no "Calculation takes too long" on any of them (if it appears, lower *History to calculate*). The 1m chart loads in about 5 s or less | ☐ |
| **HTF0** | 1m, Debug on | Data Window: read "HTF0: daily bars seen" and "HTF0: weekly bars seen" on the last bar | Write both numbers here: D = ____ W = ____. If D < 250 the dashboard Levels row shows "D history short (N)". If W is empty, a grey label says "Weekly data missing" | ☐ |
| **C2-T1** | 15m | Find Tue 8 Dec 2026; hover the dashboard Time row during London | London killzone starts **15:00 PHT** | ☐ |
| **C2-T2/T4** | 15m | Any day after 14 Mar 2027 (or check the numbers in the Python tests) | London starts **14:00 PHT**; gold day ends **05:00 PHT** | ☐ |
| **C2-T3** | 15m | Tue 8 Dec 2026, watch 06:00 PHT Wed 9 Dec | Tuesday's PDH/PDL and session lines disappear at the **06:00 PHT** candle | ☐ |
| **C2-T5** | 1m | Type `21:30` in News times. Look at 21:00–22:00 | Dashboard Time row shows "NEWS BLOCK now" from **21:00 to 22:00**; no orders are placed in that hour | ☐ |
| **TH1** | Dark background | Look at labels and the dashboard | Text is readable (uses the chart's text colour); orange/blue/yellow as in README §4 | ☐ |
| **TH2** | Light background (chart settings → background white) | Same | The yellow line is darker (`#A89A00`) and visible on white | ☐ |
| **LG1** | 1m, Simple | Bottom-left legend (Map) | Swatches match the drawings; last row shows `XAU SMC v2.2 Map · Simple` | ☐ |

## Group 1 · Structure, range and bias

| ID | Chart | Steps | Expected | Pass |
|---|---|---|---|---|
| **V1-A4** | 15m | Pick any solid "BOS"/"CHoCH" line | It starts at the swing candle and ends at the candle whose **body** closed beyond it. No label on a wick-only break | ☐ |
| **ST1** | 15m, Pro | Find a "CHoCH·MSS" label | One label per candle per side. Hover: the tooltip lists any other events on that candle ("Also on this candle: …") | ☐ |
| **EB1** | 15m and 1m, Debug on, same 3-day window | Copy Pine Logs from both charts | The `EVT;…` lines (code, times, prices) are identical. On the 1m chart each event appears on the first 1m candle after its 15m candle closed | ☐ |
| **EB2** | 15m, Debug on, group 10 "Event bus slots" = 2 | Compare the logs with slots = 4 | Same events, same times and prices; some arrive one 15m candle later. None missing, none doubled | ☐ |
| **C2-B1** | 1m | Watch the dashboard Bias row when 4H and 1H disagree | Shows `WAIT: 4H ▲ 1H ▼` and no trade box can appear; it turns `BUY only` one 1H candle after the 1H closes above its protected high | ☐ |
| **R1** | 15m, Standard | Look at the range outline | Dashed while provisional; solid after price takes the inducement low; EQ = middle | ☐ |

Course fixtures S1–S9, S1-alt, R1–R4 are checked by the Python tests (see the last section).

## Group 2 · Order blocks and fair value gaps

| ID | Chart | Steps | Expected | Pass |
|---|---|---|---|---|
| **V1-A1** | 15m, Debug on | Hover the first candle under a grey box's left edge; compare with "Nearest OB top/bottom" in the Data Window | Left edge on that candle; top = its high, bottom = its low (or the highest high / lowest low of the merged candles), to the cent | ☐ |
| **V1-A2** | 15m → 5m → 1m | Note top, bottom and left time of one box; switch charts | Identical to the cent and the same clock time | ☐ |
| **V1-A3** | 15m | A pink box | Left edge on candle 1. Bullish: top = candle 3 low, bottom = candle 1 high | ☐ |
| **V1-L1** | 1m, Pro | A faded (tapped) box | Its right edge stops at the first candle that touched it | ☐ |
| **V1-L2** | 15m | An untouched box at the end of a gold day | It disappears at 06:00 PHT (winter) / 05:00 PHT (summer) | ☐ |
| **V1-L3** | 15m | A box whose far edge was hit | A 15m **body** close beyond the far edge deletes it; a wick does not | ☐ |
| **V1-C1** | 1m, 3 days, Standard | Count | ≤ 2 order blocks + 2 gaps per side, ≤ 4 major + 2 minor structure labels, no labels on top of each other | ☐ |

Fixtures Z1–Z3, I1–I5, F1–F4 are in the Python tests.

## Group 3 · Liquidity and sweeps

| ID | Chart | Steps | Expected | Pass |
|---|---|---|---|---|
| **LQ1** | 1m, any Tuesday | Asian window (09:00–13:00 PHT winter) | Before 13:00: dotted "Asia H (forming)". From the 13:00 candle: solid lines with a yellow strip above the high and below the low; strip height = min(acceptance buffer, half the 15m ATR) | ☐ |
| **LQ2** | 5m, group 4 "Evaluate sweeps on" = Chart TF | Find an Asian-high sweep in London | The line turns dotted with "✕ swept HH:MM"; after confirmation the tag shows "✕1 ✓" and the DOL may switch to the sell side | ☐ |
| **LQ3/LQ4** | 5m | A level that price closed through and held | Line, strip and tag disappear (BROKEN). A later drop back is not reclassified as a sweep | ☐ |
| **LQ5** | 15m | 06:00 PHT | Yesterday's PDH/PDL and session levels are gone; new PDH/PDL appear | ☐ |
| **LQ6** | 15m | Two levels within ~$0.20 (e.g. PDH and Asian high) | One tag such as "BSL PDH 3,680.00 · Asia H" | ☐ |
| **LQ7** | any | Look for DOL tags | Never more than one "DOL" tag; its tooltip says "a label, not a prediction" | ☐ |
| **LQ8** | 2H, 3H, 4H, 1D | Look at the yellow lines | No Asian/London/NY AM lines; PDH/PDL (and PWH/PWL) shown | ☐ |

Fixtures EQ1–EQ3, LV1, L-A, L-A2, L-B, L-C are in the Python tests. **Note on L-A:** with the fixture's own numbers the sweep is already confirmed at **15:30** (two closes below the level plus $4.40 of travel), one candle earlier than the 15:35 the course lists. The indicator follows the rule, so expect ✓ at 15:30.

## Group 4 · Support and resistance

| ID | Chart | Steps | Expected | Pass |
|---|---|---|---|---|
| **SR1** | 1m and 1H | A tall daily support area | 1m: only the top band (0.25 × daily ATR) is filled, plus a dotted orange line at the bottom; tag "D S n/8"; the tooltip quotes the full area. 1H: the whole area is filled | ☐ |
| **SR2** | 1m, 5m, 15m | Wait for a 15m close through a blue area | It turns orange with a **dashed** border from the first chart candle after that 15m close, on all three charts. Later, a 15m candle that dips into it and closes above makes the border solid | ☐ |
| **SR3** | 1m | A 1m wick through a blue area whose 15m candle closes back inside/below | No flip; stays blue | ☐ |
| **SR5** | 1m | Price closes inside an area | It keeps its colour, 2 px border, tag "… inside D — wait" | ☐ |
| **SR6** | 1m and 15m | Count orange/blue areas | 1m: Simple 1, Standard 2, Pro 2 per side (the daily engine supplies at most 2 per side). Dashboard Levels row names the next one when capped | ☐ |
| **SR7** | 1m → 5m → 15m → 1H → 4H | Data Window "Nearest support top/bottom" | Same daily area prices on every chart | ☐ |
| **SR9** | Light theme | Look | Resistance uses darker blue `#0072B2`, support border `#B87800` | ☐ |

Fixtures KL1–KL3, B2, SR4 are in the Python tests. *SR8 (show broken areas) and the weekly/4H areas (SR4 on the chart) are not in the lean build.*

## Group 5 · Entries and the position box (1m / 5m)

| ID | Chart | Steps | Expected | Pass |
|---|---|---|---|---|
| **V1-S1** | 1m, 5 days | Look at every BUY/SELL marker | None outside the killzones, the rollover hour or the news buffer | ☐ |
| **V1-S2** | 1m | Hover three markers | With Fixed 2R: TP − entry = 2 × (entry − SL) to the cent. Lots = (equity × risk%) ÷ (stop × 100), rounded **down** to 0.01 | ☐ |
| **V1-S3** | 15m+ | Look | No markers and no trade boxes on 15m or higher | ☐ |
| **PB1** | 5m, Limit at FVG middle | A filled limit order | Boxes start at the placement candle; dashed while pending, solid after the fill; at the exit candle the right edge stops and a badge shows the result; with Fixed 2R a dashed green "Liq" line shows the liquidity target | ☐ |
| **PB2** | 5m | A candle that fills and hits the stop | "✖ SL −1.0R" with the right edge on that candle | ☐ |
| **PB3** | 5m | A limit not filled within 12 candles | Grey dotted box, "⊘ CANCELLED C5 MAX_BARS", cancel alert | ☐ |
| **PB4** | 5m, stop at "Zone far edge", Pair B | Any setup with a wide stop | No box; grey tag "SKIP: stop too wide $… > max $5.00 at 0.01 lot"; SKIP alert | ☐ |
| **PB5** | 1m, Simple | After 5 closed trades | Only 3 closed boxes stay on the chart; the dashboard Stats row still counts all of them | ☐ |
| **PB6** | 1m and 5m, Bar Replay | Replay a session with a trade | The box appears only after the placement candle closes and never moves sideways | ☐ |
| **PB7** | Phone app, 1m zoomed out | Look at a trade box | TP / entry / SL tags readable without tapping | ☐ |
| **AL1** | 1m, alert created | A candle with two events | Exactly one message containing both, joined by " // " | ☐ |
| **AL2** | 1m | Turn off "Setup skipped" alerts | No SKIP alert text; statistics unchanged | ☐ |

Fixtures E1, E2, E2-CC, P1, P3–P9, BT1–BT6 are in the Python tests. **Note on P2:** a candle that closes below the stop must first trade through the buy limit above it, so the careful (pessimistic) rule records "fill + stop on one bar = −1R", not a C2 cancel. C2 can only cancel an order that price has not reached.

## Group 6 · Presets, tooltips, phone, reliability

| ID | Chart | Steps | Expected | Pass |
|---|---|---|---|---|
| **PR1** | 1m, Debug on, same window | Switch Simple → Standard → Pro → Custom; copy Pine Logs each time | `EVT`/`LVL`/`ORD` lines and the Stats row are identical; only the number of drawings changes | ☐ |
| **PR2** | 1m, Simple | Count | ≤ 1 order block and 1 gap per side, 1 S/R per side, ≤ 2 liquidity per side + DOL, 2 major structure labels, no minor ones, EQ only, 4 dashboard rows, legend on | ☐ |
| **PR3** | Settings | Open group 2 in Simple, then Custom | Greyed out unless Custom | ☐ |
| **TT1** | Desktop | Hover every kind of tag | Plain-English tooltip with correct prices and PHT times | ☐ |
| **MB1** | Phone app | Tap a tag | Write here whether the tooltip opens: yes / no. Either is fine | ☐ |
| **DB1** | Phone portrait | Dashboard | Fits the screen at Small text; every cell has a tooltip on desktop | ☐ |
| **TH3** | Both themes | Screenshots | Orange S/R vs yellow liquidity, red SL vs orange S/R, pink gap vs red SL are easy to tell apart; candles visible through all fills | ☐ |
| **V1-R1** | 1m, Bar Replay through one London session | Play forward | Nothing appears before its candle closes; nothing moves sideways or disappears except by a stated rule | ☐ |
| **V1-R2** | 1m | Reload the chart (F5) | Same boxes, markers and trade boxes | ☐ |
| **PF1** | 1m, Standard | Pine Profiler on | No "calculation takes too long"; send the 5 slowest lines | ☐ |

---

## Python reference tests (run by Claude Code, no TradingView needed)

```
python -m pytest reference/tests -q        # 60 tests
```

| Course 2 / prompt fixtures | File |
|---|---|
| S1–S9, S1-alt, R1–R4 | `reference/tests/test_structure.py` |
| T1–T5, LV1, F1–F4, Z1–Z3, I1–I5, E1 and E2 order blocks | `reference/tests/test_time_fvg_ob.py` |
| EQ1–EQ3, L-A, L-A trade framing, L-A2, L-B, L-C, DOL score, KL1–KL3, B2, E1, E2, E2-CC, P1–P9, BT1–BT6, SR1–SR5, LQ1, LQ6, PB1 | `reference/tests/test_liquidity_levels_trade.py` |
| Pine-log comparison tool (round trip) | `reference/tests/test_compare_tool.py` |

## Pine v6 details to confirm on TradingView (each has a fallback)

- The `active` parameter on `input.*()` (greys out group 2 outside Custom). If the editor rejects it, tell me and I'll remove it: the inputs are simply ignored outside Custom.
- `str.tostring()` of an enum (legend last row) and `box.set_text_font_family()` / `box.set_text_valign()`.
- How many daily/weekly bars `request.security` sees on a 1m chart (test HTF0).
- Whether TradingView's 4H/3H/2H candles on your feed start at 17:00 New York (affects only 2H–4H charts).
