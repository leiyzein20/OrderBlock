# XAU OB Assistant: acceptance checklist

Run these checks before you trust any arrow. Use **OANDA:XAUUSD** with the chart timezone set to **(UTC+8) Manila**. To open the Data Window, click the icon on the right toolbar that looks like stacked layers, or press Alt+D.

| # | Test | How to run it | Pass / Fail |
|---|---|---|---|
| **A1** | A box sits exactly on its order-block candle | On the **15m** chart, pick any grey box and hover its label to read the zone prices. Hover the first candle under the box's left edge and read the Data Window. The **left edge is on that candle**, the box **top = the candle's high** and the **bottom = its low** (or the highest high and lowest low across 2–3 merged candles). | |
| **A2** | The same box is identical on lower charts | Note the box's top, bottom and left-edge time on 15m. Switch to **5m**, then **1m**. The top and bottom are the same to the cent, and the left edge is at the same clock time. | |
| **A3** | Pink gaps start on candle 1 | For any pink box on 15m: the left edge is on candle 1 of the 3 candles. For a bullish gap, **top = candle 3's low** and **bottom = candle 1's high** (mirrored for a bearish gap). | |
| **A4** | Structure labels need a body close | Every BOS / CHoCH / MSS line starts at the swing candle and ends at the candle whose **body** closed beyond it. No label sits on a candle that only wicked through. | |
| **L1** | A box stops at the first touch | On 15m, find a faded box. Its right edge stops at the first candle whose wick touched it. On the 1m chart, that touch is inside the same 15-minute period. | |
| **L2** | Untouched boxes stop at the end of the gold day | An untouched box stops at the first candle after **17:00 New York** (06:00 Manila in winter, 05:00 in summer). | |
| **L3** | A box disappears when it breaks | A box disappears after a 15m candle **body** closes beyond its far edge. A **wick** beyond the far edge does NOT delete it. | |
| **R1** | Nothing repaints (Bar Replay) | On the 1m chart, click **Replay**, choose a start before a London session and play it forward. No box, label or arrow appears before the candle that justifies it has **closed**, and nothing already shown moves or disappears (only the right edges of active boxes grow). | |
| **R2** | Same result after a reload | After the session, reload the chart (F5). The same arrows are on the same candles with the same prices. | |
| **S1** | Signals only at allowed times | No arrow outside the killzones (15:00–18:00 and 20:00–23:00 Manila in winter), none during 06:00–07:00 Manila, and none within 30 minutes of a news time you entered. | |
| **S2** | The maths is right | For three arrows, hover the arrow: TP2 − Entry = 2 × (Entry − SL) to the cent (mirrored for SELL). Lot size = (account × risk%) ÷ (stop distance × 100), rounded down to 0.01. | |
| **S3** | No arrows on higher charts | No arrows on the 15m, 1H, 2H, 3H, 4H or 1D charts. | |
| **C1** | The chart stays clean | On a 1m chart with 3 days loaded: at most 3 untouched order blocks and 3 untouched pink gaps per side, at most 6 structure labels, and no labels on top of each other. | |
| **C2** | Every timeframe loads | Switch through 1m, 5m, 15m, 1H, 2H, 3H, 4H and 1D. No red error appears, and the script loads in about 5 seconds or less. | |
| **M1** | Phone check (optional) | On the TradingView phone app, tap a zone label. Write down whether the tooltip opens. Either result is OK: the dashboard and alerts carry every number. | |

**If a test fails:** take a screenshot, note the time of the candle (Manila time), and send both, plus any red error text, back to Claude Code.
