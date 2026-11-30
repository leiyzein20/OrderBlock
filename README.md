# XAU SMC v2: user guide

> **Newest version: XAU SMC v3** (H4 bias → H1 trend → M15 order block → M5 entry, sessions, news, no-trade zone, TP1/TP2/TP3 sized for 0.01 lot) is in the [`v3/`](v3/README.md) folder: `v3/XAU_SMC_v3_Map.pine` + `v3/XAU_SMC_v3_Signals.pine`. The v2 guide below is kept for reference.

Two TradingView indicators for **XAUUSD (spot gold)** built from your Course 2 rulebook (`SMC liquidity and market structure course.md`). They were one script; TradingView stopped it with "Calculation takes too long to execute", so it is now split in two. **Add both to the same chart.**

| File | Name on the chart | What it does |
|---|---|---|
| `XAU_SMC_v2_Map.pine` | XAU SMC v2.2 Map | Draws the order blocks, gaps, support/resistance, liquidity, structure and EQ on every timeframe. Dashboard top right, legend bottom left. Never trades |
| `XAU_SMC_v2_Trade.pine` | XAU SMC v2.2 Trade | On 1m and 5m: the entry rules, the green/red trade box, SKIP tags, statistics and trade alerts. Its own dashboard sits bottom right. Draws no zones (the Map does that) |

Both run the same engines, so they see exactly the same zones and levels.

- On **15m, 1H, 2H, 3H, 4H and 1D** it is a **map**: order blocks, fair value gaps, support and resistance areas, liquidity, market structure and the range middle (EQ). It never draws a trade there.
- On **1m and 5m** it is also a **trade assistant**. When every Course 2 rule passes, it draws a green/red **1:2 position box** with your lot size and dollar risk.

> **Status: v2.2 (Map + Trade), not yet confirmed on TradingView.** No offline tool can compile Pine Script v6. Paste the file into the Pine Editor. If a red error appears, copy the **whole error line, including the line number**, and send it back. Do not fix the code by hand.
>
> v2.0 was too heavy for TradingView's compiler ("Pine compilation was timed out"). v2.1 compiles the same rules with far less work: each heavy helper is called from one place, 4 instead of 5 heavy timeframe requests, 74 instead of 119 values passed between timeframes. To get there, the weekly and 4H support/resistance scoring and some test-only structure options were removed (section 11). If you see the timeout again, do **not** retry: tell me, because TradingView blocks compiling after repeated timeouts.

> **Disclaimer.** Educational tool. There is no peer-reviewed evidence that order blocks, fair value gaps or liquidity sweeps beat randomly chosen zones. Placebo tests found no difference, and on gold the London sweep of the Asian range reversed only about half the time. This indicator is a framework to forward-test on demo or with the smallest size. Not financial advice. Gold can move $10 or more in seconds around news. Always use a stop loss.

The older v1 indicator is still here (`xau_ob_indicator.pine`, guide in `README_v1.md`). v2 is a separate script, so you can keep both.

---

## 1. Install (about 5 minutes)

1. Open an XAUUSD chart from the feed you trade (for example `OANDA:XAUUSD`). The scripts print every time in Philippine Time (PHT) by themselves, so you don't need to change the chart time zone. Remove the older v1/v2 indicators from the chart first (your plan may limit how many indicators a chart can hold).
2. Open the **Pine Editor**, then **New → Indicator**. Select everything and delete it. Paste the whole of `XAU_SMC_v2_Map.pine`, click **Save** (name it "XAU SMC v2 Map"), then **Add to chart**.
3. Again **New → Indicator**, delete everything, paste the whole of `XAU_SMC_v2_Trade.pine`, **Save** (name it "XAU SMC v2 Trade"), **Add to chart**.
4. Check the chart legend: it should list **XAU SMC v2.2 Map** and **XAU SMC v2.2 Trade**.
5. If a red error appears, copy the full line (it starts with the line number), say which of the two scripts it came from, and send it back.

**"Calculation takes too long"?** Lower **History to calculate** (settings group 1, default 4,000 bars) in that script, for example to 2,000. The indicators only work on that many recent bars, so the chart loads faster. On 5m and 15m charts you can usually raise it.

**To update:** open the saved script, select all, paste the new version, Save. The legend's version tells you which build is running.

## 2. Alerts on your phone

1. On the 1m chart click **Alert** (clock icon).
2. **Condition:** "XAU SMC v2.2 Trade", then **"Any alert() function call"**. (Optional: a second alert on "XAU SMC v2.2 Map" for new zones, sweeps, structure, range and bias changes, which are off by default.)
3. Tick **Notify in app**. Click **Create**.

The script sends **at most one message per closed candle**. If several things happen on one candle, they are joined with `//`. Example messages:

```
XAU v2 #12 | BUY LIMIT 3642.10 | SL 3637.20 | TP 3651.90 (2.0R) | Liq 3668.20 (5.3R) | 0.01 lot | risk $4.90 | cancel if not filled by 22:10 PHT
XAU v2 #12 | FILLED 3642.10 21:15 PHT | SL 3637.20 | TP 3651.90
XAU v2 #12 | TP HIT 3651.90 | +2.0R +$9.80
XAU v2 | SKIP long | stop $17.60 > max $5.00 at 0.01 lot
```

Numbers in alerts have no thousands separator, so you can copy them into your broker app. Choose which events alert you in settings group 9.

## 3. On the phone

Tooltips may not open when you tap on a phone. Everything important is also printed on the chart: the price tags at the right edge, the trade-box tags (TP / entry / SL with lots and dollars), the **dashboard** (top right) and the alert text. If symbols such as ✔ ▲ show as boxes, turn on **"Use plain ASCII symbols"** (group 10).

## 4. What the colours mean

| Looks like | Means | What you do |
|---|---|---|
| **Grey box, green edge / red edge** | Order block (buy zone / sell zone) from the 15m chart. Tag "OB A 7/8" = grade A, strength 7 of 8 | Wait for price to come back **and** for the 1m/5m signal. A touch alone is not a trade |
| **Pink box** (tag FVG) | Fair value gap: a gap left by a fast move. Dashed + "IFVG" = it was closed through and now works the other way | Context only |
| **Orange band** (below price) | Support area from daily data. Tag "D S 7/8" | Buy only with confirmation. Don't sell straight into it |
| **Blue band** (above price) | Resistance area from daily data. Tag "D R 4/8" | Take profit before it on buys. Don't buy right under it |
| Dotted line next to an orange/blue band | The far edge of a tall area. On 1m–15m only the near edge is filled | The full area is in the tooltip |
| **Dashed** orange/blue border | The area flipped role (price closed through it on 15m) and has not been retested yet | Be careful |
| **Thin yellow line + faint yellow strip** | Liquidity (stop orders likely beyond the line) and its "sweep pocket" | Wait for a wick into the strip that **closes back** |
| **Thick yellow line, tag "DOL ↑/↓"** | The indicator's best guess of the next liquidity target | A label, not a promise |
| Dotted, faded yellow, "✕ swept 15:20" | Liquidity that was just swept | The tag gets "✓" when the sweep is confirmed |
| **Solid line "BOS" / "CHoCH"** | Major (external) structure break | Bias information |
| **Dashed line "iBOS" / "iCHoCH"** | Minor (internal) break (1m–15m charts only) | Timing only: a minor CHoCH is **not** a reversal |
| **Grey dotted line, tag "EQ"** | Middle of the trading range. Above = premium (sell half), below = discount (buy half) | Prefer buys below EQ, sells above |
| **Green box above / red box below a white line** | Your trade plan: target, entry, stop, with lots and $ | Copy the numbers into your broker app |
| Grey dotted box "⊘ CANCELLED …" / grey "SKIP …" tag | A cancelled order / a setup the rules ignored | Nothing to do: it is counted in the statistics |

A small legend with these colours sits in the bottom-left corner (Simple and Standard presets).

## 5. Display presets (they change only the drawings, never the signals)

| Layer | **Simple** (default) | Standard | Pro |
|---|---|---|---|
| Order blocks | nearest 1 per side | 2 per side | 3 per side + tapped ones (faded) |
| Fair value gaps | 1 per side, only next to a shown order block | 2 per side | 3 per side + middle line |
| Support / resistance | 1 per side | 2 per side | 3 per side (max 2 on 1m/5m) |
| Liquidity | PDH/PDL, PWH/PWL, Asian, London, equal highs/lows (3+ touches): 2 per side + DOL | 3 per side + DOL | up to 8 per side + today's swept ones |
| Major structure labels | last 2 | last 4 | last 6 |
| Minor structure labels | hidden | last 2 | last 6 |
| Range | EQ line | + outline | + OTE band (62–79%) and 70.5% line |
| Closed trade boxes kept | 3 | 3 | 10 |
| Dashboard rows | 4 | 6 | 6 (+ debug table when Debug is on) |

**Custom** unlocks every switch in settings group 2.

## 6. When does a trade box appear? (1m and 5m only)

The indicator watches the **15m order block** (or the 1H one with Pair B on 5m). After price touches it for the first time, it waits up to **4 zone candles** (1 hour on 15m) for a 1m/5m confirmation, set by **Entry mode**. Then **all 8 hard gates** (Course 2, Module 14.2) must be YES:

| Gate | Rule |
|---|---|
| Bias | 4H **and** 1H external structure agree (BUY only when both are up, SELL only when both are down) |
| Zone | First tap of a 15m order block that broke structure with a body close and left a gap ≥ 0.25 ATR; grade ≥ the minimum (A by default); not the small "bait" zone in front of a bigger one |
| Sweep | Only if "Only trade order blocks that swept liquidity first" is on |
| Time | Inside London (15:00–18:00 PHT in winter) or NY AM (20:00–23:00 PHT in winter); not the rollover hour; not after 16:55 New York |
| News | Not within ±30 minutes of a news time you typed |
| Target | The **nearest** opposing liquidity is at least 2R away, and no daily/weekly area blocks the path (room ≥ 2R; entry not inside an opposing area) |
| Size | At your risk %, at least 0.01 lot fits (on $1,000 at 0.5%: stop ≤ $5.00). The lot size is **always rounded down** |
| Limits | Fewer than 3 trades today, fewer than 2 losses in a row, daily loss below 1.5% |

If any gate fails, you get a grey **SKIP** tag that says why, never a box. Hover the BUY/SELL marker or the trade-box tags to see the full ✔/✖ checklist.

**Grade** = zone score (0–6, the v1 checklist: swept the previous candle, swept liquidity first, bias agrees, discount/premium, strong push, key level near; minus stretched zone, liquidity just beyond, zone right behind) + 1 if the bait in front of the zone was swept + 1 if both an inversion gap and a structure shift confirmed. A = 6 or more of 8.

**Strength** (x/8, Course 2 ZoneStrength) is shown and logged only: gap 0–2, break 1–2, push 0–2, push vs earlier moves 0–1, liquidity in front 0–1.

## 7. The position box

- It starts on the candle where the order is placed (limit modes) or entered (Confirm close).
- **Green** = take-profit side, **red** = stop side, **white line** = entry. Dashed while a limit order is pending, solid when filled.
- Three tags at the right edge are always visible: `TP 3,651.90 · +2.0R · +$9.80`, `BUY 0.01 @ 3,642.10 · risk $4.90`, `SL 3,637.20 · −1R · −$4.90`.
- When the trade ends, the box stops on that candle and a badge shows the result: `✔ TP +2.0R +$9.80`, `✖ SL −1.0R −$4.90`, `⊘ CANCELLED C5 MAX_BARS`, or `◼ Closed DAY_END …`.
- **Exit plan** (group 1): *Fixed 2R* (default, your 1:2; a dashed green line shows where the liquidity target is), *Liquidity target*, or *Half at 2R, rest at liquidity* (needs 0.02 lot or more, otherwise it falls back to one exit at 2R).
- Fills are simulated the careful way: a buy limit fills only when price trades **through** it by the spread; if the fill and the stop happen on the same candle it counts as a loss; if the fill and the target happen on the same candle it counts as 0R (unknown order).
- An unfilled limit is cancelled by: **C1** target reached first (counted as a missed winner), **C2** a candle closes beyond the stop, **C3** the zone broke, **C4** the killzone ended, **C5** 12 candles passed, **C6** news coming up, **C7** day end (16:55 New York), **C9** daily limits, **C10** price ran away (optional).

## 8. Settings (one line each)

**Group 1 · Quick settings**
- *Display preset* (Simple): how much the Map draws. Never changes signals.
- *History to calculate* (4,000 bars): how many recent bars each script works on. Lower it if TradingView says the calculation takes too long.
- *Account equity* ($1,000) and *Risk per trade* (0.5%): used for the lot size and dollar figures.
- *5m chart uses* (15m zones = Pair A): Pair B uses 1H zones on the 5m chart; stops are usually too wide for $1,000.
- *Entry mode* (Confirm close): market at the confirmation candle's close / limit at the middle of the gap after a structure shift / limit at the middle of an inverted gap / blind limit at the zone edge.
- *Exit plan* (Fixed 2R): see section 7.
- *News times today* (empty): Philippine times like `21:30, 23:00`. *News buffer* (30 min).
- *Learning mode* (on): adds "Last: …" notes to the coach line.
- *Show dashboard* (on), *Colour legend* (Auto), *Text size* (Small), *Theme* (Auto), *Trade-box colours* (TradingView-like or colour-blind safe).
- *Minimum grade for a trade* (A).

**Group 2 · Layers** (Custom preset only): counts and switches for every layer, distance filter, dashboard rows.

**Group 3 · Structure & zones** (leave as is): swing length 2, discount level 0.50 (for the validA flag), order-block gap ≥ 0.25 ATR, signal window 4 zone candles, major leg 2.0 ATR, stacked distance 1.5 ATR, keep finished zones off. Breaks always need a body close and the range always locks on the most recent inducement (IDM_RECENT).

**Group 4 · Liquidity & sweeps**: judge sweeps on the zone TF (default) or chart TF; show single swing levels (off); $50 round numbers; oversized sweep 1.0 ATR; acceptance buffer 0.5 ATR; 2 bars to close back; 5 bars to confirm; move away 0.5 ATR; sweep model only (off); tier EXTERNAL; break within 6 zone candles.

**Group 5 · Support / resistance and weekly levels**: show prior-week high/low (on), filled band 0.25 × daily ATR, merge gap 0.05 × daily ATR.

**Group 6 · Entries & risk**: stop at the LTF swing (low/high since the tap) with a $0.40 buffer, minimum stop $1.50, spread $0.20, nearest liquidity ≥ 2.0R, room ≥ 2.0R, target buffer $0.20, latest gap, 30-bar gap lookback, cancel after 12 bars, run-away cancel off, 100 oz per lot, $6 commission per lot, max 3 trades/day, stop after 2 losses, daily loss 1.5%, move to breakeven off.

**Group 7 · Position box**: fixed target 2.0R, box length 10 bars, show SKIP tags, open-trade transparency 82.

**Group 8 · Time**: NY AM ends 10:00 (or 09:00) New York, London Close window off, killzone shading off.

**Group 9 · Alerts**: on by default: zone tapped, order placed, filled, target hit, stop hit, cancelled, skipped. Off: bias change, major BOS/CHoCH, range locked, sweep confirmed, new order block.

**Group 10 · Debug**: Debug mode (Pine Logs + Data Window values), debug window from/to, event-bus slots (4; set 2 only for test EB2), dump zone-TF bars, ASCII symbols.

## 9. FAQ: "Why is there no signal?"

Read the **Setup** row of the dashboard. It always says what the rules are waiting for, for example:

- `WAIT: 4H ▲ 1H ▼`: the bias timeframes disagree, so no trades. This is the most common reason and it is intended.
- `Wait for the next killzone` / `Next: NY AM 20:00 PHT`.
- `OB 3,640.00-3,644.00 tapped · watch 1m for an inversion gap or a structure shift (35 min left)`.
- `Last: SKIP: stop too wide $7.10 > max $5.00 at 0.01 lot`: the setup was fine but your account can't afford the stop at 0.5%.
- `Last: SKIP: nearest liquidity only 1.4R`: an old high/low sits too close to the entry.
- `STOP for today: 2 losses in a row`.

Also check: the chart is 1m or 5m (higher charts never trade), and Minimum grade is A (try B to study more setups, but forward-test before trusting it).

## 10. Things TradingView cannot do (and what the script does instead)

| Limit | Instead |
|---|---|
| No click events in Pine | Hover tooltips on every tag, plus always-visible tags, dashboard and alerts |
| Boxes and lines can't have tooltips | Each box gets a small tag that carries the tooltip |
| No news calendar | You type today's news times; orders are blocked around them |
| No live broker spread on normal charts | A spread input ($0.20) used for fills and short stops |
| The real Long/Short Position tool can't be placed by a script | The box imitates it |
| Alerts fire only on live candles; TradingView stops an alert that fires more than 15 times in 3 minutes | One combined message per closed candle |
| A 1m chart loads only a few thousand bars | Daily and weekly areas are computed inside the daily/weekly data, not from 1m history |

## 11. Design choices that differ from the build prompt (please review)

1. **v2.1 is the lean build.** Removed to make it compile (TradingView's limits on compile time and on compiled size): the copy of the TP/SL text printed inside the trade box (the three price tags stay), weekly and 4H support/resistance scoring (daily areas remain; prior-week high/low remain as liquidity), the test-only options "wick-then-exceed BOS", the other range-lock rules, "require validA", minimum swing size, "ignore inside bars", and the range-reset rule. Each can come back one at a time once v2.1 compiles.
2. **All layers in one build.** The prompt asked for seven phases with tests between them. You asked for the indicator, so every layer is included (build tag `v2.0`). Run the tests in `TESTING.md` in order; if something fails, report the test ID.
3. **The liquidity registry and SWEEP v2 run on the chart side**, fed with the closed **15m candles** from the zone engine (not inside the engine). The yellow lines are therefore identical on 1m, 5m and 15m. The only exception is the first hours of chart history, where the indicator is still "warming up".
4. **The event bus** (4 events per zone candle, extras queued) carries each event's own candle time in its id slot (exact break times even when events queue). Events are read exactly once per zone candle, so duplicates can't happen.
5. **Not built:** 1H/4H POI outlines (they need "Plan B" arrays from `request.security`), the "show broken S/R" switch, and a "history bars to calculate" input (Pine requires a fixed number there, not an input).
6. **Zone lives** follow v1: 15m zones end at the gold-day roll (17:00 New York), 1H–4H zones after 5 days, daily zones after 20.
7. The FVG direction cue is read on the **zone timeframe** on every chart (Course 2 uses the range timeframe; on 15m charts that would be 1H).
8. **S/R clustering** is incremental: a new swing joins an area if it is within 0.25 ATR and the area stays at most 0.60 ATR tall (instead of re-clustering and splitting at the largest gap).
9. The draw-on-liquidity "6R" distance uses R = the larger of $1.50 and half the 15m ATR.
10. Only one setup or order at a time (E-5), so the "opposite setup" cancel (C8) never fires.
11. News times you type apply at the same clock time on every day of the loaded history.

Items that still need checking on TradingView itself are listed at the end of `TESTING.md`.

## 12. For developers: the Python reference

`reference/` is a Python 3.11+ twin of the rule engine (no drawing). Its unit tests turn the Course 2 fixtures into code (S1–S9, R1–R4, T1–T5, F1–F4, Z1–Z3, I1–I5, EQ1–EQ3, L-A to L-C, KL1–KL3, B2, E1, E2, E2-CC, P1–P9, BT1–BT6) plus the prompt's SR1–SR5, LQ1, LQ6 and PB1.

```
pip install pytest
python -m pytest reference/tests -q
```

To compare the indicator with the reference on real candles: turn on Debug mode and "Dump zone-TF bars" on a 15m chart, set a 3-day debug window, copy the Pine Logs into `reference/logs/run.txt`, then run `python -m reference.tools.compare_events --logs reference/logs/run.txt`. It prints the first event where Pine and Python disagree.
