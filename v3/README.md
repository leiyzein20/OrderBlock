# XAU SMC v3 — H4 bias → H1 trend → M15 order block → M5 entry

Two TradingView indicators (plus an optional third one, the weekly session table) for intraday gold (XAUUSD) that work as one tool. They show a trade **only** when the higher
timeframes agree, the 15-minute chart is not choppy, liquidity was swept, and price comes back to a fresh 15-minute
order block inside the London or New York killzone, away from US news. The 5-minute chart then has to confirm. When
any piece is missing nothing is signalled, and the panels tell you why.

| File | Name on the chart | What it does |
|---|---|---|
| `XAU_SMC_v3_Map.pine` | **XAU SMC v3 · Map** | The picture: session boxes and session lines, killzone / rollover shading, demand / supply zones (order blocks), fair value gaps, support / resistance, liquidity lines and sweeps, BOS / CHoCH, HH/HL/LH/LL, market shift, premium / discount, the **market dashboard** (top right), the feature panel (bottom right) and the colour legend (bottom left). |
| `XAU_SMC_v3_Sessions.pine` | **XAU SMC v3 · Sessions** (optional) | A table in its **own pane under the chart**: open / high / low / close of the Asia, London and New York sessions and the London / New York overlap for every gold day Monday to Friday, plus a *Week* row. Nothing can cover it because no other script draws in that pane. |
| `XAU_SMC_v3_Signals.pine` | **XAU SMC v3 · Signals** | The trading brain: the nine gates, score and grade, SETUP / BUY / SELL markers, the green / red position box with TP1 / TP2 / TP3, news blocks (red shading), the **trade panel** (bottom right), the Smart Money summary bar (bottom) and **all alerts**. |

**Why two scripts:** TradingView limits one script to 100,256 compiled tokens. The single v3 file reached 105,791. Split
by job, each script is far below the limit (estimated ~64k and ~81k), so nothing had to be removed and future fixes
have room. Both scripts run the same engine code (same zones, same levels, same structure), so they always agree.

> **Not compiled here.** No offline tool can compile Pine Script v6. Both files passed a syntax parse and checks for
> undeclared names, argument counts, return types, redeclarations / shadowing, member names, global reassignment inside
> functions, main-body size and compiled size. If TradingView shows a red error, copy the **whole error line with its
> line number** and send it back, saying which of the two scripts it came from. Do not edit the code yourself.

Build tag: `v3.0-r13` for Map and Signals (Sessions is unchanged at `v3.0-r10`). Shown in the indicator names, the
Map's feature panel and the alerts' logs.

**r13:** real-time check. The trade panel has a **Live** row: on a live chart it shows the time to the second (it moves
with every price update) and a countdown to the candle close; when the market is closed it says so. While the forming
candle touches the nearest fresh order block, the Signal row says *Touching … NOW · the SETUP is decided when this candle
closes*. How it works: the script recalculates on **every tick**; all decisions (first touch, M5 trigger, gates, entry,
alerts) are made on **closed candles only**, as the strategy requires, so nothing repaints.

**r12:** strategy review and fixes.
* **Why Entry / TP1 / TP2 / RR were empty.** (1) When a setup failed the R:R gate (the nearest opposing liquidity — a
  session high/low, PDH/PDL, equal highs, a $50 round number — is closer than 2R, which is common on gold), the TP ladder
  was not computed, so the panels showed `—` for everything. The ladder is now always computed; the setup is still
  blocked (`SKIP RR`) but you see its entry, stop, targets and R:R. (2) The panels showed only a setup from **today's**
  gold day. Now, when there is no trade and no setup today, they show a **PLAN** for the nearest fresh M15 order block in
  the trend direction (entry = the zone, stop beyond its far edge, TP1 = 1R, TP2 = 2R, TP3 = next liquidity), or else the
  **LAST** setup with its day and time. PLAN is amber and is **not a signal** (hover it). (3) Entries are computed only on
  the **M5** chart (the strategy's trade chart); on M15 the panels show the PLAN and SETUP, never an entry.
* **Order blocks expire at the gold-day end** (17:00 New York), as Course 2 Rulebook 8 says (`Order blocks expire after`
  = 1 gold day; it was 5). A setup can no longer come from an old block of a previous day.
* **Used zones are removed** (Map group 19, *Remove used order blocks and gaps*, on): an order block disappears after its
  first touch once its 4-candle signal window has passed (only the first touch is traded), when a candle closes through
  it, or at the gold-day end; a fair value gap disappears once a candle closes beyond its middle (CE lost), price fills it
  completely, or a candle closes through it.
* Reviewed against the strategy and Course 2 and found matching: order block definition (RB8), first-tap rule, signal
  window (4 M15 candles, capped at the killzone end), liquidity gate (external sweep at the block's origin or before the
  tap, same gold day), M5 MSS / IFVG trigger, the nine gates in order, the R:R gate (nearest T1/T2 level incl. $50 round
  numbers ≥ 2R, RB9D), score and grades, stop (M5 extreme since the tap ± $0.40, shorts + spread, min $1.50).

**r11:** every box has its own **mode, fill, border and text colour** (Map, new group 19 · Boxes): demand zone, supply
zone, fair value gap, support, resistance, premium zone, discount zone, Asia / London / New York session boxes, Asian
range and the London / NY overlap. Mode = *Fill + border*, *Fill only* (no border), *Border only* (no fill) or *Hidden*.
Each colour square has an **opacity slider** at the bottom of its colour box (0% = invisible); set the text opacity to 0%
to hide only the words. A tapped order block keeps half its fill opacity. Group 6 adds killzone and rollover shading
colours, group 8 (Signals) the news shading colour, and Signals group 15 a TP box and SL box row (mode / fill / border /
text; a pending limit order shows half the fill opacity). The old *Neutral / Coloured* session-box switch and the
separate overlap switch are replaced by these rows.

**r10:** (three scripts again: Map, Signals, Sessions — the r9 merge was undone)
* **Structure words stay on their line.** BOS / CHoCH / iBOS / iCHoCH lines now start on the exact 5-minute candle
  whose wick made the broken high / low and end on the candle whose body closed beyond it. The word sits on the line
  (above a broken high, below a broken low) and is never pushed away. HH / HL / LH / LL sit exactly on their wick. A
  minor break on the same candle and in the same direction as a major break is drawn once (as the BOS / CHoCH), so
  `BOS` and `iBOS` no longer stack. Liquidity Sweep labels sit on the exact wick candle.
* **Every line is easier to see.** Defaults are now width 2 and fully opaque: session high / low and open / close,
  liquidity, BOS / CHoCH, iBOS / iCHoCH (new width setting), the EQ line, and the borders of order blocks, gaps, S/R and
  session boxes (new setting *Box borders … width*, default 2 — dotted and dashed borders need 2 to show on a dark
  chart). Swept liquidity is still dotted but much less faded. Signals: entry line and TP1 / TP3 lines width 2.
  Chart label size default Small.
* **London / New York overlap.** Map group 6: *London / New York overlap box* (teal, dashed, tag at the bottom of the
  box) from the New York session start to the London session end (08:00–12:00 New York = 20:00–00:00 PHT in summer,
  21:00–01:00 in winter). The Sessions table has a fourth group *LDN/NY OVERLAP* with its own open / high / low /
  close (setting *Add the London / New York overlap*).

**r8:**
* **Today's sessions only** (Map, group 6, *Show only today's sessions*, on by default): at the gold-day roll (17:00
  New York = 06:00 PHT in winter, 05:00 in summer) yesterday's session boxes and session lines are removed. Turn it off
  to keep earlier days.
* **Weekly session table** — new script `XAU_SMC_v3_Sessions.pine` (see the install steps). It sits in its own pane, so
  it cannot be overlapped. The week's highest high of each session is green and its lowest low red; today's row is
  tinted; *Last week* can be shown instead of this week.
* **BOS / CHoCH / iBOS / iCHoCH / HH / HL / LH / LL are visible again.** Why you could not see them: the *Simple* preset
  kept only the last 2 BOS / CHoCH, **no** iBOS / iCHoCH at all and 4 swing labels, and the swing labels came from tiny
  2-candle swings (Course 2's *internal* layer), so the few that were drawn were mostly noise and no HH / HL matched the
  real structure. Now (Map, group 18) the counts are your own settings and no longer depend on the preset — major BOS /
  CHoCH 10, minor iBOS / iCHoCH 8, swing labels 16 — and HH / HL / LH / LL are the **major swings of Course 2**: the
  major high is the top of the last rally before the pullback, the protected low is the low that launched the break, and
  each is compared with the previous major high / low. *Swing labels: Major / Minor / Both / Off* lets you also show the
  small internal swings (faint). Hover any BOS / CHoCH / swing label for its meaning and price.

**r7:** your line and label controls (Map, settings group 18): colour / style (solid, dashed, dotted) / width of the
Asia, London and New York lines, the liquidity lines, swept lines and BOS / CHoCH lines; tag text (name + price, short,
off); chart label size. **No overlapping words:** tags at the right edge are spaced apart automatically (the lines stay
at their exact price), sweep / swing / market-shift / BOS labels move away from each other, and a swept level shows only
its *Liquidity Sweep* label (below a swept low, above a swept high). The feature panel moved to the **bottom right**
(narrower); every panel position is a setting, and the Signals trade panel moved to the **middle right** so they do not
collide.
**r6:** fixed the runtime error in `f_render` (the dashboard / trade panel cleared 16 rows of a 12-row table); a new
`tablecheck.py` checks every table index. **r5:** split into Map + Signals (fixes CE10117 "too many tokens: 105,791"); engine arrays are created on first use.
**r4:** fixed CE10198 / CW10013 (a local array named `S` hid the state object `S`). **r3:** fixed CE10295 (main body
too long) and added session open / high / low / close lines. **r2:** fixed CE10235 and the input warnings; added the
reference picture's visual pieces.

---

## 1. Install (5 minutes)

1. Open your gold chart from the feed you actually watch (for example `OANDA:XAUUSD`) and set it to **5 minutes**.
2. Pine Editor → **New → Indicator** → select all → paste the whole of `XAU_SMC_v3_Map.pine` → **Save** as
   "XAU SMC v3 Map" → **Add to chart**.
3. Pine Editor → **New → Indicator** → select all → paste the whole of `XAU_SMC_v3_Signals.pine` → **Save** as
   "XAU SMC v3 Signals" → **Add to chart**.
4. Open the **Signals** settings and type your balance into **Account equity $** (default 159.34). Do this every week:
   Pine cannot read your MT5 balance.
5. **Keep shared settings identical in both scripts** (sessions, levels, no-trade zone, structure / advanced, spread). The
   defaults are identical, so if you never change them there is nothing to do.
6. *(Optional)* weekly session table: Pine Editor → **New → Indicator** → paste `XAU_SMC_v3_Sessions.pine` → **Save** as
   "XAU SMC v3 Sessions" → **Add to chart**. It opens in a new pane under the chart; drag the pane border to make it
   taller if a row is cut off. Keep its three session inputs the same as in the Map. Needs a chart of 1 hour or less.
   (TradingView's free plan allows only a few indicators per chart; with three scripts you may need a paid plan.)
7. To update later: open each saved script, select all, paste the new version, save. Check the build tag.

**Which chart to keep open**

| Chart | Role | What you get |
|---|---|---|
| **M5** | Trade chart | Everything: the map, the M5 trigger, the green/red position box, ENTRY / TP / SL alerts |
| **M15** | Plan chart (phone) | The map and dashboard; a **SETUP** marker + alert when a qualifying M15 order block is touched. No position box. The M5 row says "open M5". |
| 1m, 1H | Map | Levels, zones, sessions, dashboard. No signals. |
| 2H, 3H, 4H, 1D | Map | Zones of the chart timeframe; no session boxes. No signals. |

## 2. Alerts (one alert is enough)

On the **M5 chart**: Alerts → Create → Condition = **"XAU SMC v3 · Signals"** → **"Any alert() function call"** → turn on app
push. The indicator sends **at most one message per closed candle** with every event joined by ` // `. Each event starts
with a severity:

* `[ENTRY]` — SETUP (order block touched), ENTRY (market) or PENDING (limit). These need grade ≥ *Alert from grade* (B).
* `[MGMT]` — FILLED, CANCEL Cx, TP1 hit (moving the stop to breakeven is optional), TP2/TP3 HIT, SL HIT, CLOSED_BE,
  CLOSED_DAYEND, open position into tier-1 news.
* `[INFO]` — SKIP (why a valid-looking setup was blocked), DAILY_LIMIT, NEWS soon, news list expiring; optional:
  NO-TRADE on/off, bias change, sweep confirmed.

Example: `XAU v3 #12 | [ENTRY] BUY A 5/6 | MARKET 3652.00 | SL 3647.70 | TP1 3656.30 (1R ref) | TP2 3660.60 (2R exit) |
TP3 3668.20 (PDH 3.8R ref) | 0.01 lot = $4.60 = 2.9% AMBER | 16:50 PHT`. Copy Entry, SL and TP2 into MT5 exactly.

In **Log-all** mode the indicator sends **no alerts at all** (research mode).

## 3. Reading the chart

| You see | It means |
|---|---|
| Grey box with a green (or red) edge, tag `Demand Zone · OB 6/8` (`Supply Zone`) | M15 order block for buys (sells). `6/8` = ZoneStrength. "tapped" = its first touch is used up. |
| Faint red band `Premium Zone` / green band `Discount Zone` | Upper / lower half of the locked M15 range (EQ line in the middle). Buys score DISCOUNT, sells score premium. |
| `Liquidity Sweep · PDL` | A level was swept on this M15 candle (wick through, close back inside) |
| `Market Shift` (cyan) | An M15 change of character whose break left a gap ≥ 0.25 ATR |
| Pink box `FVG` | M15 fair value gap |
| Orange / blue box `D support ×3` | Support (below price) / resistance (above price) from H4, D and W swing points |
| Yellow line `PDL 3,641.30` | Liquidity: PDH/PDL, PWH/PWL, Asia H/L, LDN H/L, NY H/L (killzone extremes), EQH/EQL, M15 range H/L, H1/H4 swings. `✔` + dotted = swept today. `· DOL` = the nearest target in the bias direction. |
| Dotted / dashed / solid outline `ASIA` / `LONDON` / `NEW YORK` | Session boxes in each city's own time zone (they move by themselves with daylight saving). Hover the tag for the PHT times. |
| Purple / blue / orange lines `Asia high 3,998.25`, `London low …`, `New York open …`, `… close …` | Session high / low (solid), open (dotted) and close (dashed) of the latest Asia, London and New York session, from the session's first candle to the current candle. Hover a tag for its meaning. |
| Dotted yellow outline `Asian range` | 20:00–00:00 New York; its high/low become liquidity when it ends |
| Grey background | London or NY AM killzone (the only signal windows). Red background = news block. Darker grey = rollover. |
| `BOS` / `CHoCH` (solid line, normal label) | M15 **major** structure, decided by a candle **body close**: BOS = close beyond the major high (low) — the trend continues; CHoCH = close beyond the protected low (high) — the trend changed |
| `iBOS` / `iCHoCH` (dashed line, small label) | M15 **minor** (internal) structure. An iCHoCH against the major trend is only a pullback warning (hover it) |
| `HH HL LH LL` | M15 **major** swings (Course 2): uptrend = HH + HL, downtrend = LH + LL. Faint small ones = minor swings (when *Swing labels* = Minor / Both) |
| `SETUP B` (amber) | First touch of a qualifying order block. On M15 = open the M5 chart. |
| `BUY A 5/6` | A signal that passed all nine gates, grade A, score 5 of 6. Grade C is faint and never alerts. |
| Green / red box with tags | The trade: entry ↔ TP2 (green), entry ↔ SL (red); dashed lines = TP1 and TP3 reference. Tags on the right edge carry the numbers (phone-friendly). |
| Grey `SKIP RR · NY L 3,657.10 at 1.3R` | A setup that looked valid but was blocked (last 3 shown) |
| Grey dotted box `✖ LIQ · B` | Log-all only: a blocked setup and the first gate that blocked it, plus its simulated result |

## 4. The panels

* **Top right — market dashboard (Map):** H4 · H1 · M15 · M5 (direction from market structure) · Bias · No-trade ·
  Session · Watch (what the market still needs) · Levels (PDH / PDL / DOL).
* **Middle right — trade panel (Signals):** News · Signal (what to do now) · Entry · SL · TP1·TP2·TP3 · RR · Lots·risk ·
  Gates · Stats. Simple preset: News · Signal · Trade · RR·risk.
* **Bottom — Smart Money summary bar (Signals):** Symbol · Trend (H4+H1 bias) · Structure (last two M15 swings, e.g.
  `LH → LL`) · Liquidity (`✔ Swept PDL` today, or `Waiting`) · Market Shift (`Confirmed ▼` today) · Signal (`SELL B`,
  `SETUP SELL`, `SKIP RR`, `WAIT`) · Entry · TP1 · TP2 · SL · RR. Hover *Signal* for the full checklist.
* **Bottom right — feature panel (Map):** what is on, and today's Asia / London / New York session times and the two
  killzones **computed in PHT** (the reference picture's session times were one hour off in winter).
* **Bottom left — colour legend (Map,** Simple and Standard presets).
* **Own pane under the chart — weekly session table (Sessions script, optional):** rows Mon … Fri + Week, columns
  Open · High · Low · Close (+ Range) for Asia, London and New York. Headers show today's session times in PHT.

| Row | Example | Meaning |
|---|---|---|
| H4, H1, M15 | `Bullish` · `Ranging (▲)` · `—` | Direction **from market structure** (the last major break and its protected level). CHOP ≥ 61.8 turns a trend into "Ranging (▲/▼)". `—` = warming up / not available. |
| M5 | `Bearish (i▲)` | M5 external trend with the internal (minor) arrow. On the M15 chart: `open M5`. |
| Bias | `BUY only` / `WAIT: H4 ▲ H1 ▼` | H4 and H1 must agree; otherwise no trades either way |
| No-trade | `OK` / `NO-TRADE: M15 chop 66.4 ≥ 61.8` | Choppy M15, whipsaw, EQ crosses or dead M5 volatility. Hover for every component. |
| Session | `London KZ · ends 18:00 PHT` / `Next: NY AM KZ 20:00 PHT` | Computed from New York time every day |
| Watch | `Sweep + M15 break · next OB 3,640.10–3,649.00` | What the market still needs before a setup |
| News (trade panel) | `NEWS: NFP 21:30 PHT (in 45 min)` / `BLOCK: CPI 21:30 PHT` | From the news list. `update news list` when no event is in the next 7 days. |
| Signal (trade panel) | `M15 OB 3,640.10–3,649.00 tapped · watch M5 until 17:35` | What to do now. Hover for the full gate checklist of the latest setup. |
| Entry, SL, TP1·TP2·TP3, RR, Lots·risk | `0.01 · $4.60 · 2.9% AMBER` | The live trade, or today's latest candidate. Hover *Lots · risk* for "equity needed for 1% at your median stop". |
| Gates | `TR✔ ST✔ LQ✔ PO✔ TG✔ CH✔ RR✔ TM✔ SZ✔` | The nine gates of the latest candidate |
| Stats | `Setups 14 · allowed 5 (+0.4R) · blocked 9 (−0.2R)` | Expectancy per setup, allowed vs blocked (hover for each gate) |

## 5. The rules in one screen

1. **TREND** — H4 and H1 both Bullish (or both Bearish) by structure, neither choppy → `BUY only` / `SELL only`.
2. **STRUCT** — the order block was made by an M15 break in the trade direction, and M15 is not against it.
3. **LIQ** — an external level on the other side (PDL, PWL, Asia/London/NY low, equal lows, M15 range low, H1/H4 swing low
   for a buy) was **swept** — a wick through and a close back — at the order block's origin or between its creation and
   the touch, on the same gold day.
4. **POI** — the **first** touch of a still-valid M15 order block.
5. **TRIG** — within 4 M15 candles (12 M5 candles, capped at the killzone end) an M5 candle **closes** with a market
   structure shift (CHoCH whose leg left a gap ≥ 0.25 ATR) or an inversion gap (IFVG).
6. **CHOP** — no no-trade zone.
7. **RR** — the nearest opposing liquidity is at least 2R away, and the nearest daily/weekly area at least 2R.
8. **TIME** — inside the London (02:00–05:00 NY) or NY AM (07:00–10:00 NY) killzone, outside news blocks and the
   16:55–18:05 NY rollover.
9. **SIZE** — 0.01 lot risks ≤ 3% (stop + spread) and the daily limits (3 trades, 2 losses in a row, −6%) are not hit.

**Score** (+1 each, equal weights): M15 aligned · key level swept (PD/PW/session) · Judas (swept in this killzone) ·
discount (premium for sells) · low chop (≤ 38.2) · room ≥ 3R. **Grade A** = 5–6, **B** = 3–4, **C** = 0–2 (faint, no alert).

**Plan:** SL beyond the M5 extreme since the touch (+$0.40, shorts + spread; minimum $1.50). TP1 = 1R (reference),
**TP2 = 2R (the exit at 0.01 lot)**, TP3 = the next liquidity pool ≥ TP2 + 0.5R (reference). Partials only from 0.02 lot
(HALF) / 0.03 lot (THIRDS).

**At $159.34 every signal will be AMBER or SKIP.** 0.01 lot loses $1 per $1 of stop; the smallest stop ($1.50 + $0.30
spread) is already 1.13%. The largest stop allowed at 3% is $4.48.

## 6. Modes and presets

* **Strict** (default) — draws A/B signals (C faint) and alerts. **Log-all** — additionally draws every blocked setup
  as a grey ghost box with the gate that blocked it; **no alerts**. Logs and statistics are identical in both modes.
* **Presets** change only what is drawn: **Simple** (nearest 1 OB / gap / S-R per side, 3 liquidity lines, today's
  sessions, compact dashboard, legend), **Standard** (2 / 4 lines, 3 days, full dashboard), **Pro** (3 / 6 lines, 10 days,
  statistics row, debug table in Debug mode, no legend), **Custom** (group 13 settings).

## 7. Every input (defaults are frozen for the forward test)

**1 · Quick settings** — `preset` Simple · `equity` 159.34 (your balance) · `riskPct` 1.0 (your plan; above it = AMBER) ·
`maxRiskPctMin` 3.0 (above it = SKIP SIZE) · `spreadUSD` 0.30 (used in every fill and risk number) · `entryMode`
CONFIRM_CLOSE (market at the trigger close; LIMIT_FVG_CE / LIMIT_IFVG_CE = limit at the gap middle; LIMIT_POI_EDGE = limit
at the block edge) · `tpMode` HYBRID (R_ONLY, LIQUIDITY for A/B tests) · `exitPlan` AUTO (SINGLE_TP1/TP2/TP3, HALF,
THIRDS) · `beMode` ALERT_ONLY (OFF, AUTO_AT_TP1) · `qualityMode` Strict (Log-all) · `minGradeAlert` B (A) · `newsList`
pre-filled to 29 Jun 2027.

**2 · Timeframes** — `htfFor5m` 15m (1H only to replay Course 2 Pair B).

**3 · MTF & bias** — `htfChopWait` true (choppy H4/H1 = WAIT) · `emaLenTag` 50 (tooltip "weak" tag only).

**4 · No-trade zone** — `chopLen` 14 · `chopHi` 61.8 · `chopLo` 38.2 · `chopTF` "15" ("60") · `chopExitHyst` 3.0 ·
`whipLookback` 24 · `whipFlips` 3 · `eqCrossMax` 4 · `atrFast` 14 · `atrSlow` 100 · `atrDeadRatio` 0.60 ·
`atrShockRatio` 2.50 (warning only) · `useADX` false (`adxLen` 14, `adxSmooth` 14, `adxMin` 20) · `useER` false (`erLen`
10, `erMin` 0.25).

**6 · Sessions & time** — `asiaSess` 0900-1800 (Tokyo time) · `lonSess` 0800-1700 (London) · `nySess` 0800-1700 (New
York) · `kzAsia` 2000-0000 · `kzLondon` 0200-0500 · `kzNYAM` 0700-1000 · `kzNYAMEnd` 10:00 (09:00) · `useLondonClose`
false, `kzLC` 1000-1200 · `rollBlock` 1655-1805 (all NY time) · `showSessBoxes` true · `shadeKZ` true (killzone `#9598A1` 8%, rollover 12%) · session high / low lines true · session open / close lines true · *Show only today's sessions* true · London / New York overlap: group 19.

**7 · Levels** — `pdSource` Intraday 17:00 NY (Daily feed: used only if the D candle opens 17:00/18:00 NY) ·
`useWeeklyLevels` true · `roundStep` 50 (10, 25, 100).

**8 · News** — `newsPre1`/`newsPost1` 30/30 min (NFP, CPI) · `fomcPre`/`fomcPost` 30/60 · `newsPre2`/`newsPost2` 15/15
(PPI, PCE/GDP, retail, ISM, JOLTS) · `newsWarnMin` 60 · `newsAdhoc1`–`newsAdhoc5` (date pickers; 1970 = off; tier-1
buffers) · `postFomcCaution` true · `shadeNews` true.

**9 · Entries & stop** — `signalWindow` 4 M15 candles · `mssFvgATR` 0.25 · `ltfFvgMinATR` 0.25 · `fvgPick` LATEST
(LARGEST, FIRST) · `ifvgLookback` 30 · `maxPendingLTF` 12 · `cancelOnRunR` 0 (off) · `slMode` LTF_SWING (SWEEP_EXTREME,
OB_DISTAL, FVG_FAR_EDGE) · `slBuffer` 0.40 · `minStop` 1.50.

**10 · Targets & R:R** — `tp1R` 1.0 · `tp2R` 2.0 · `tp3FallbackR` 3.0 · `tp3MinGapR` 0.5 · `tp3MaxR` 6.0 · `tpBuffer`
0.20 · `minRR` 2.0 · `gateMode` STRICT_NEAREST (TP1_SNAP) · `minNetRR` 0 (off) · `roomMinR` 2.0.

**11 · Management** — `trailMode` OFF (M5_SWING: trails the last third of a THIRDS plan).

**12 · Risk & limits** — `ozPerLot` 100 · `commissionPerLot` 0.00 · `maxTradesPerDay` 3 · `maxConsecLosses` 2 ·
`dailyLossPct` 6.0.

**13 · Layers (Custom only)** — order blocks, gaps, S/R areas and liquidity lines per side; range outline; ghost boxes; `maxSessionsShown` (1–10 days); full dashboard; legend.

**14 · Advanced (Course 2 defaults)** — `intLen` 2 · `penMax` 1.0 · `acceptBuf` 0.5 · `reclaimBarsLevel` 2 · `confirmBars`
5 · `dispMin` 0.5 · equal highs/lows tolerance 0.10 × ATR200 (min $0.20) · S/R swing length 3 · order blocks expire after 1
gold days.

**15 · Position box & display** — `projBars` 10 · `keepClosed` 3 (Pro 10) · `boxText` Compact (Full adds R:R in the box)
· text size Small · theme Auto · trade-box colours TradingView-like (colour-blind safe) · `asciiGlyphs` false ·
`learningMode` true · show dashboard · show feature panel (bottom right) · show summary bar (bottom).

**16 · Alerts** — SETUP, ENTRY/PENDING, management, SKIP, daily limit, news (on); NO-TRADE, bias change, sweep confirmed (off).

**18 · Line styles, labels & panel positions (Map)** — major structure BOS / CHoCH on, keep 10 · minor structure
iBOS / iCHoCH on, keep 8 · swing labels Major (Minor, Both, Off), keep 16 · session line colours (Asia `#B39DDB`, London `#64B5F6`, New York
`#FFB74D`) · session high / low style Solid, width 2 · session open / close style Dotted, width 2 · session line tags
Name + price (Short: `LDN H`; Off) · liquidity line colour `#F0E442`, style Solid, width 2 · swept liquidity style Dotted
· liquidity tags Name + price (Short: `PDL`; Off) · Liquidity Sweep labels on · major structure style Solid, width 2 ·
minor structure style Dashed, width 2 · box borders and EQ line width 2 · chart label size Small · minimum gap between labels 0.25 × M15 ATR (0 = off) · market
dashboard Top right · feature panel Bottom right · colour legend Bottom left. Signals, group 15: trade panel Middle right ·
summary bar Bottom center. All positions: top / middle / bottom × left / center / right.

**19 · Boxes (Map)** — one row per box: mode · fill · border · text colour. Defaults: demand / supply zone Fill + border,
grey fill 25% with a green / red border · FVG pink, fill 15% · support orange / resistance blue, fill 10% · premium /
discount Fill only, red / green 10% · Asia / London / New York boxes grey, fill 5%, border 60% (border style stays dotted /
dashed / solid) · Asian range Border only, yellow · London / NY overlap teal, fill 18%, dashed. Signals group 15: TP box
green, SL box red, fill 18%, border 90%.

**17 · Debug** — `debugMode` false (Pine Logs: `NEWS`, `NEWSERR`, `CAND`, `OUT`, `NTZ`, `BAR`) · debug from / to ·
`dumpBars` false · `calcBars` 0 (= all; limits drawings on old history only) · `debugBypassV3Gates` false (Course 2 fixtures).

## 8. Updating the news list

Pine has no live economic calendar, so the list is typed in the settings (**New York time**, so daylight saving needs no
edits). One event per line: `YYYY-MM-DD HH:MM NAME TIER [?]`, TIER = `1` (NFP, CPI), `2` (PPI, PCE/GDP, retail sales, ISM,
JOLTS) or `F` (FOMC), `?` = unconfirmed date, `#` = comment. When the dashboard says **update news list**, ask Claude for
the next six months of these US events in this format and paste them in. `python -m v3.reference.tools.news_check FILE`
checks a list and prints it in Philippine time.

## 9. Phone notes

Tooltips may not open on the TradingView phone app. Everything you need is in the always-visible text: the dashboard,
the right-edge tags of the position box (`BUY 0.01 @ 3,652.00 · risk $4.60 (2.9%) AMBER`, `TP2 …`, `SL …`) and the alert
text. Turn on *Plain ASCII symbols* if ✔ ▲ show as boxes.

## 10. FAQ

* **Why no signal?** Read the dashboard from top to bottom: Bias (must be BUY only / SELL only) → No-trade (must be OK)
* **Entry / TP1 / TP2 / RR show `—` or PLAN.** No setup today yet. Entries exist only on the **M5** chart after an order
  block's first touch and an M5 MSS / IFVG close. Until then the panels show the PLAN (amber, not a signal) or the LAST
  setup with its day and time.
  → News → Session (must be in a killzone) → Signal (the coach line names the missing piece or the SKIP reason).
  Most days end with no trade. That is the design.
* **Why AMBER on every signal?** At $159 the 0.01-lot minimum already risks more than 1%. Stops ≤ $4.48 are allowed (3%).
* **Why does the M15 chart not draw a trade?** The M5 trigger needs M5 candles. M15 is the planning chart; it sends SETUP.
* **Times look one hour off.** Trust the dashboard — it computes PHT from New York / London / Tokyo time each day.
* **Will drawings move later?** No. Every higher-timeframe candle is built from closed chart bars and analysed only
  after it closed; every object is anchored to a real candle's open time.

## 11. How this build differs from the prompt (assumptions — please read)

* **Higher timeframes are built on the chart, not with `request.security`.** v2's engines inside `request.security`
  caused the compile timeout and the token limit. v3 builds M15 / H1 / H4 / D / W candles from the chart's own closed
  bars (an engine finishes a candle on the chart bar whose close time reaches the candle's close time). The result is
  the same "closed candle only" rule as `expr[1]` + `lookahead_on`, identical on M5 and M15 charts, and much smaller.
  Consequence: H4 / D / W history is limited to your chart's loaded bars (about 35 trading days on M5 with 10k bars),
  so H4 needs ~20 closed candles before its row leaves "—", and D/W support/resistance is thin on M5.
  `request.security` is used only for the D-feed PDH/PDL option and PWH/PWL (two values each).
* **The M5 row on the M15 chart reads "open M5"** (the prompt's stated fallback; `request.security_lower_tf` with a
  stateful structure engine was not used).
* **Support/resistance** is a light version of Course 2 RB7: H4/D/W swing points (length 3) become areas (≤ 0.6 ATR
  deep) that merge when they overlap and count touches; colour by side of price. KeyLevelScore is not computed.
* **ZoneStrength "liquidity" point** = a sweep at the order block's origin (Course 2 uses inducement).
* **Order blocks** expire at the end of their gold day (input, Course 2 RB8) or when closed through.
* **Setups blocked by the R:R gate** keep their full ladder (shown in the panels and used by the shadow statistics).
* **SKIP tags and SKIP alerts** are shown only for setups that passed gates 1–5 (otherwise every bias mismatch would
  alert). Every candidate is still logged.
* **Weekend rule** (RB11): covered by the killzone gate (no killzone is open on Friday afternoon or Sunday evening).
* **Two scripts and five tables** instead of one script and three tables (token limit; the reference picture's top-left
  panel and bottom bar were added; each can be switched off in group 15).
* **Simple preset shows the premium / discount bands** (the prompt's Simple preset showed the EQ line only).
* **Event bus / tuple budget** (prompt §6.4–6.5) do not apply because there are no zone-TF `request.security` calls.
* **Not included yet:** `compare_events.py` and `placebo.py` (they need the full Python structure engine on exported
  bars), the optional `strategy()` companion (Phase 9).

## 12. Files

| Path | What |
|---|---|
| `XAU_SMC_v3_Map.pine`, `XAU_SMC_v3_Signals.pine` | The two indicators (generated — edit `build/parts/` and re-run the assembler) |
| `XAU_SMC_v3_Sessions.pine` | The optional weekly session table (stand-alone, edit directly) |
| `build/parts/*.pine` | Source in six parts: header & inputs, types, timeframe engine, main per-bar logic, trade engine, drawing & dashboard |
| `build/tools/` | `pinelex.py` (string- and comment-safe cleaner used by all checks), `membercheck.py`, `assemble.py`, `scopecheck.py`, `argcheck.py`, `retcheck.py` (CE10235 guard), `tablecheck.py` (table indices), `shadowcheck.py` (redeclarations), `mainbody.py` (CE10295: size of the main body), `fnglobals.py` (global reassignment inside functions), `est.py` (size estimate), `split_parse.py` |
| `reference/` | Python twin of the rules (time, news, no-trade zone, ladder & sizing, trade state machine, gates & score) |
| `reference/tests/test_v3.py` | 45 tests for the numeric acceptance tests (TM1–TM12, N-, W-, D-, S-, Q-) |
| `reference/tools/` | `shadow_stats.py` (allowed vs blocked expectancy from Pine Logs), `news_check.py` |
| `TESTING.md` | Step-by-step tests to run in TradingView |

Rebuild: `python3 build/tools/assemble.py MAP XAU_SMC_v3_Map.pine build/parts/{a_head,b_types,c_engine,d_main,e_trade,f_draw}.pine`
and the same with `SIG XAU_SMC_v3_Signals.pine`. Lines between `//@@MAP` and `//@@END` go only into the Map script,
`//@@SIG` … `//@@END` only into Signals; everything else into both.
Tests: `python -m pytest v3/reference/tests -q` from the repository root.

## 13. Disclaimer

Educational tool. There is no peer-reviewed evidence that order blocks, fair value gaps, liquidity sweeps or
multi-timeframe alignment beat randomly chosen zones on intraday gold. Placebo tests found no difference, and the London
sweep of the Asian range reversed only about half the time. Chop filters mainly reduce the number of trades and the
length of losing streaks. This indicator is a framework to forward-test on demo or at the smallest size. At a small
balance, 0.01 lot can risk several percent per trade. Not financial advice. Gold can move $10 or more in seconds around
news. Always use a stop loss.
