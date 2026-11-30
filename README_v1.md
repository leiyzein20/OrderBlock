# XAU OB Assistant: user guide

A TradingView indicator for **XAUUSD (spot gold)**. It draws high-quality **order blocks** (grey boxes), **fair value gaps** (pink boxes) and **market structure** (BOS / CHoCH / MSS). On the **1-minute and 5-minute** charts it also shows **BUY / SELL** arrows with a full trade plan.

Everything is already set up. You only need to type your **account size** (and today's news times, if any).

> **Disclaimer.** This is an educational tool. There is no peer-reviewed evidence that order blocks or fair value gaps beat randomly chosen zones. Use this indicator to forward-test with small size or on a demo account. It is not financial advice and does not guarantee an edge. Gold can move $10+ in seconds around news, so always use a stop loss.

---

## 1. Install (5 minutes)

1. Open TradingView and load the chart **OANDA:XAUUSD** (or your broker's XAUUSD).
2. Set the chart timezone to **(UTC+8) Manila**: click the clock at the bottom right of the chart.
3. Open the **Pine Editor** (bottom panel) → **Open** → **New indicator**.
4. Delete everything in the editor, then paste the full contents of `xau_ob_indicator.pine`.
5. Click **Save** (name it "XAU OB Assistant"), then **Add to chart**.
6. If you see a red error, copy the exact error text and send it back to Claude Code so it can be fixed.

## 2. Which chart to use

| Chart | What you see | Use it for |
|---|---|---|
| **1D, 4H, 3H, 2H, 1H** | Zones and structure of that timeframe | The big picture |
| **15m** | The 15-minute zones, plus 1H / 4H outlines | Planning: where could price react today? |
| **5m / 1m** | The **same** 15m zones (same place, same price) **plus BUY / SELL arrows** | Entries |

The usual routine: look at the **15m** chart before London or New York opens, then switch to the **1m** chart and wait for an arrow.

## 3. What the colours mean

| On the chart | Meaning |
|---|---|
| **Grey box, green border** | Bullish order block: a possible **buy** zone. Its label shows the score, e.g. "Bull OB 4/6". |
| **Grey box, red border** | Bearish order block: a possible **sell** zone. |
| **Dashed line inside a box** | 50% of the order block (the "mean threshold"). |
| **Pink box** | Fair value gap: a fast move left a gap. Shown as proof that the move was strong. |
| **Dashed grey outline** | 1H / 4H order block (a "POI", or point of interest). A 15m zone inside one is stronger. |
| **Dotted line + "BOS"** | Break of structure: the trend continues. |
| **Dotted line + "CHoCH" / "MSS"** | The trend may be turning. MSS is the stronger version (it came with a fast move). |
| **Faded box** | The zone was touched (used) or the trading day ended. It is kept only for reference. |
| **Orange dotted lines on the right** | PDH / PDL (previous gold-day high / low) and the Asian range high / low. |
| **Green BUY / red SELL label** | A signal. Entry, stop loss and targets are drawn as lines with price tags. |

**Hover** over any small label (zone label, BOS, BUY, …) to read a plain-English explanation. On the phone app, try tapping a label. If no tooltip opens, use the dashboard, the price tags and the alert text, which contain every number.

## 4. When does a BUY arrow appear? (SELL is the mirror image)

All of these must be true, on a **closed** 1m (or 5m) candle:

1. Price touches a **good bullish 15m order block** (score at or above the minimum) for the **first time**.
2. Within the next hour (4 × 15m candles), the 1m chart **confirms**: a bearish gap is closed through by a bullish candle **body** (inversion FVG), and/or price closes above the last small swing high (MSS).
3. It is inside the **London** (15:00–18:00 Manila in winter) or **New York AM** (20:00–23:00 Manila in winter) killzone. These times move 1 hour earlier from 14 March 2027 (US summer time). The indicator adjusts automatically.
4. It is **not** the rollover hour (06:00–07:00 Manila in winter) and not within 30 minutes of a news time you entered.
5. The 15m trend is bullish, and there is a higher-timeframe reason: the zone is in or near a 1H/4H order block, or it formed right after a liquidity sweep.
6. There is room to TP2: no obvious liquidity level sits between the entry and TP2.
7. The **grade** is A (6 or more out of 8).

**Trade plan on every arrow:**

- **Entry:** the close of the signal candle.
- **Stop loss:** below the lowest point since the tap, minus a $0.40 buffer, and never closer than $1.50.
- **TP1:** 1 × risk. Many traders move the stop to entry here.
- **TP2:** 2 × risk. This is the main target.
- **TP3:** the next liquidity level beyond TP2, if there is one.
- **Lot size:** (account × risk %) ÷ (stop distance in $ × 100), rounded **down** to 0.01. Example: $1,000 × 1% = $10 risk; with a $2.50 stop, 10 ÷ (2.50 × 100) = 0.04 lot.

If even 0.01 lot risks too much of your account, the plan says **"⚠ TOO RISKY: skip this one"**.

## 5. The zone score (out of 6)

Hover any order-block label to see its checklist:

| Point | Meaning |
|---|---|
| +1 swept previous candle | The order-block candle took out the previous candle's low (for a buy zone). |
| +1 swept liquidity first | Just before the move, price wicked through a previous-day, Asian, session or swing low and closed back above it. |
| +1 trend agrees | The 4H and 1H trends point the same way as the zone. |
| +1 discount / premium | Buy zones in the lower half of the 1H range, sell zones in the upper half. |
| +1 strong push | The move away left a gap of at least half a normal candle. |
| +1 key level | The zone is near the previous-day high/low, the Asian or a session high/low, a $50 round number, or a 1H/4H order block. |
| −1 each | B-case (stretched zone), obvious liquidity just beyond the far edge, or another untouched zone right behind it. |

Only zones scoring **3 or more** are drawn (this is the default). The **signal grade** adds up to 2 more points: +1 if a small swing was swept on the way into the zone (inducement), and +1 if both confirmations happened. Grade **A** = 6–8, **B** = 4–5.

## 6. The only settings you may want to change

| Setting (group 1) | Default | When to change it |
|---|---|---|
| Account size ($) | 1,000 | Set it to your real balance. |
| Risk per trade (%) | 1.0 | Use 0.5 if you are still learning. |
| News time 1 / 2 (Manila, HH:MM) | empty | Each day, type the time of high-impact US news, e.g. `20:30` for CPI or NFP. |
| Learning mode | off | Turn it on to also see weak zones (they never give signals). |
| Show signals | on | Turn it off if you only want the map. |

Leave everything else as it is for at least **30 signals** before changing anything. Otherwise you risk tuning the settings to past luck ("curve-fitting").

## 7. Get alerts on your phone

1. Install the TradingView app and log in. Push notifications are free on every plan.
2. On the 1m chart (desktop or app), click **Alert** (the clock icon).
3. Under **Condition**, choose **XAU OB Assistant**, then **"Any alert() function call"**.
4. Under **Notifications**, tick **"Notify in app"** (push).
5. Click **Create**.

Each alert contains the full plan, for example: `XAU OB BUY · Grade A 7/8 | Entry 2653.10 | SL 2650.40 | TP1 2655.80 | TP2 2658.50 | Lots 0.03 | ...`.

*Notes:*
- `alert()` alerts have no "Only Once" option. They fire every time there is a signal, as long as the alert is active.
- TradingView stops an alert that fires more than 15 times in 3 minutes. That never happens here.
- You can also pick one of the simple conditions instead ("BUY signal", "SELL signal", "Order block tapped", "New high-quality order block"). For those, choose "Once Per Bar Close".

## 8. Reading the dashboard (top right)

| Row | Example | Meaning |
|---|---|---|
| Trend | `4H ▲ Bullish · 1H ▲ Bullish` | Green when both agree up, red when both agree down. |
| Killzone | `LONDON ON (ends 18:00 PHT)` / `OFF · next: NY AM 20:00 PHT` | Whether you are in a trading window. |
| News | `Clear` / `⚠ News block` | Whether a news time you entered is blocking signals. |
| Setup | `Bull OB 2651.80–2654.20 · score 4/6 · waiting for price to come back` | The nearest good zone, or "TAPPED: wait for 1m confirmation (35 min left)". |
| Last signal | `BUY A 7/8 · E 2653.10 · SL 2650.40 · TP1 … · 0.03 lot` | The latest arrow. |
| Results | `Signals 5 · TP1 4 · TP2 3 · SL 2 · Win 60% · Avg +0.80R` | Results on the loaded history. A trade counts as a win when TP2 is hit before the stop. If the stop and a target fall inside the same candle, the stop is counted. |

## 9. Things TradingView cannot do

- **No clicking.** Pine Script cannot detect clicks, so explanations are in hover tooltips. Every number is also in the dashboard, the price tags and the alerts.
- **No news calendar.** Type the news times yourself (settings group 1).
- **No broker spread.** That is why the stop has a $0.40 buffer. Change it in settings group 7 if your broker's spread is wider.
- **Limited 1-minute history.** The basic plan loads about 5,000 bars (3–4 trading days on 1m), so the 4H trend can show "—" at first and the results row will be small. For longer tests use the 5m chart or Bar Replay.
- **Prices differ slightly between feeds** (OANDA vs your broker). Zones are on the chart's feed.
- **Lot size assumes 100 oz per 1.00 lot** (standard on MetaTrader). Check your broker's contract size and change it in settings group 7 if it is different.

## 10. Design notes

- **No repainting.** Higher-timeframe values come from `request.security(..., lookahead = barmerge.lookahead_on)`, and every value inside is offset by `[1]`. This is TradingView's documented method for reading only closed higher-timeframe candles. Drawings and signals are created only on closed candles.
- **Locked to candles.** Every box, line and label uses `xloc.bar_time` with the real open time of the candle it describes. That is why a 15m box has the same left edge, top and bottom on the 15m, 5m and 1m charts.
- **Clean chart.** At most 3 untouched order blocks and 3 gaps per side (nearest to price), 2 higher-timeframe outlines per side, and 6 structure labels. Used gaps are capped at 4. Finished boxes disappear after two trading days. The gold trading day rolls at **17:00 New York** (06:00 Manila in winter, 05:00 in summer). An untouched 15m zone lives 1 trading day; zones on the 1H–4H charts live 5 days and daily zones 20.
- **Breaks need a body close.** A wick through a swing level is recorded as a liquidity sweep, not a break. The level can still be broken later by a candle body.
- **Judgement calls you can change later** (after 30+ forward-tested signals): zone score ≥ 3, grade A ≥ 6, $1.50 minimum stop, entry at the signal candle's close, the 1-hour signal window, and swing strength 3.
