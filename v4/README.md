# XAU v4 — XAUUSD SMC system (build v4.0-r15, Essential bundle)

Five TradingView indicators that follow the **unified v4 rulebook**. **Scalper** draws BUY / SELL entries in every
session with no H4 / H1 gate; Signals decides the SWEEP trades; Volume & Zones runs the volume-profile setups; Map and
Sessions only draw context.

| File (dist/essential/) | Name on the chart | Job |
|---|---|---|
| `XAU_SMC_v4_Signals.pine` | **XAU v4 · Signals v4.0-r4** | SWEEP decisions, PUB-01 publication, the signal lifecycle (deletes a signal the moment it ends), statistics, the trade panel, Coach row and its alerts. Self-contained. |
| `XAU_SMC_v4_Map.pine` | **XAU v4 · Map v4.0-r4** | Context only: order blocks, gaps, S/R, liquidity, structure, session boxes, dashboard. Never signals or alerts. |
| `XAU_SMC_v4_Sessions.pine` | **XAU v4 · Sessions v4.0-r4** | Two weekly tables in their own pane: **Prices** (full sessions: Asia, Asia / London overlap, London, London / New York overlap, New York — each one's open / high / low / close, and each day's open and close) and **Moves** (dollars price went in pieces of the day that do not overlap: pre-Asia, Asia alone, Asia / London overlap, London alone, London / New York overlap, New York alone, e.g. +52.00 / −36.00; each row adds up to the day's change; week totals). |
| `XAU_SMC_v4_Scalper.pine` | **XAU v4 · Scalper v4.0-r15** | Stop-hunt zones (where stops sit, how far spikes go, a warning when price is near) and plain ▲ BUY / ▼ SELL signals on the M1 or M5 chart, only WITH the H1 + H4 (or M15 + H1) trend and after a confirmation candle (Breakout, Trend dip, Stop-hunt and more), TP1 / TP2 and 💰 TAKE PROFIT NOW, daily loss stop in **every session, no H4 / H1 needed**: SWEEP (sweep of an M15 swing + M5 structure shift, with a WATCH mark first) and BB-FADE on by default; PULL, RALLY, RETEST, FVG, 3LS and 4HR switchable. Each entry draws entry, stop, target, your risk in $ and the setup's 3-year test record; alerts for watch, entry and exit. Self-contained. |
| `XAU_SMC_v4_VolumeZones.pine` | **XAU v4 · Volume & Zones v4.0-r4** | The prior gold day's POC, value area, HVN / LVN, naked POCs, H1 supply / demand zones, **four volume-profile and three scalp practice setups** with explanations and their backtest record, the **Speed** and **Account** rows, optional `[PRACTICE]` alerts. |
| `XAU_SN1_Sniper.pine` | **XAU SN1 · Sniper v1.0-r1** | The SN1 rulebook's setup on the **15m** chart (SN-15; 5m = practice): H1 trend → sweep of a swing point → close back over it → BOS → higher low → trigger, 07:00–21:00 PHT now. BUY / SELL with lots from your balance, or grey **SKIP** paper trades when 0.01 lot risks more than 1 %; stop, 3R target, close at the gold day's end; orange warnings with their tested chance of still reaching the target; info table; one alert covers everything. Self-contained, no `request.security`. |
| `GBP_Map.pine` | **GBPUSD Map v1.0** | **GBPUSD, 5-minute chart.** Context only: session colours with start times in PHT, Asian range box, previous day high / low, 2-hour high / low, 00 / 50 round numbers, a *break watch* label on the first London break of the Asian range or yesterday's high / low ("6 in 10 fail", then "→ fakeout" or "→ held 30 min"), and a table: H1 trend, speed now, how big this hour usually is and how often a $5 / $10 move was possible, London vs the Asian range, your lot in $ a pip. |
| `GBP_Signals.pine` | **GBPUSD Signals v1.1 · practice only** | **GBPUSD, 5-minute chart.** Six tested scalp setups (pullback, rally, breakout, retest, London breakout, Asian-range fakeout) and one day trade (D7 previous-day breakout, 3R) as grey PRACTICE marks with stop, target and risk in $ and %; **all off by default because none passed** (tests 2010–2026). While a practice trade is open, orange **⚠ warnings** (W1–W5: trend turned, signal candle broken, strong candle against, no progress, gave back) show the tested chance that it still reaches the target. Table with each setup's tested result and a practice score. |
| `GBP_Confluence.pine` | **GBPUSD Confluence v1.0 · practice only** | **GBPUSD, 5 m / 15 m / 1 h / 4 h.** Your list of setups and confluences exactly as tested in Addendum T: draws support / resistance, trendlines, a regression channel, FVG and order-block zones, the previous day's POC / VAH / VAL, EMA 9 / 50 / 200 and Bollinger bands; a live **checklist of the 17 confluences** for a BUY and a SELL; grey PRACTICE marks for **any one of the 27 triggers** with up to two confluences and one of four exits (or one of six presets — the closest combinations), with stop, target, $ risk, result and a running practice score. **No BUY / SELL signals: nothing passed** (66,528 combinations). |

Your plan (Essential) allows 5 indicators per chart. **SN1 is a sixth script, so it replaces one** — the Scalper is
the natural one to remove (see `XAUUSD_sniper_rulebook_SN1.md` §16.6 for every Essential and Pine limit it was built to).
The three GBP scripts go on a **separate GBPUSD chart** (the limit is per chart), so they use 3 of that chart's 5 slots.

> **Not compiled here.** TradingView's Pine Editor is the only compiler. All nine files passed a syntax parse and
> offline checks (names, arguments, return types, shadowing, global assignment in functions, table indices, size
> estimate). If a red error appears, copy the **whole line with its number** (for a size error, the exact token
> count it prints), say which script, and send it.

## GBPUSD Confluence script (8 Dec 2026) — `GBP_Confluence.pine`

You asked for Pine code for your TradingView. Nothing in the confluence search passed, so this script gives **no
BUY / SELL signals**. It puts your whole list on the chart, exactly as it was tested, so you can watch it work (or not)
on a demo account:

* **Levels:** support / resistance (the last 5 pivot lows and highs within 200 candles), trendlines through the last two
  pivot lows (rising) and highs (falling), an optional 50-candle regression channel (± 2 sd), FVG and order-block zones
  while they are live, the previous forex day's POC / VAH / VAL (from the chart's tick volume), EMA 9 / 50 / 200 and
  optional Bollinger bands.
* **Checklist:** the 17 confluences (F1–F17) for a BUY and for a SELL, ✔ or ·, with the count; your chosen ones get ★.
* **Practice marks:** pick one of the 27 triggers, up to two confluences and one of four exits — or a preset (the six
  closest combinations, each on its own timeframe). Grey **BUY·P / SELL·P** with entry, stop, target, $ risk and % of
  your balance in the tooltip; a result label at the exit; one practice trade at a time per side; a running score
  (trades, wins, R a trade, pips and $) in the table. Optional alerts.
* **Tested numbers in the table** for each preset: P2 and P3 passed the check stage and then **lost** on untouched data;
  P1, P4, P5 and P6 were positive twice but too weak or too rare to tell from luck.
* **Same rules as the research:** `research/gbp_conf_port_check.py` runs a line-by-line Python copy of the script's
  logic on the engine's candles: all 27 triggers and stops (about 148,000 events on 1 h and 4 h, both sides), the
  confluences F2–F17, the previous-day POC / VAL / VAH (a year of 5-minute candles) and the practice trades of all six
  presets (4,967 trades: entry, exit candle, exit price, nights held) — **all equal**. Indicators come from
  TradingView's own `ta.*` functions, so values can differ in the last digits from the engine's.
* GBPUSD on **5 m, 15 m, 1 h or 4 h**. Decided at candle close; pivots count 3 candles after they form; no repainting.
  On 1 h and 4 h charts the volume profile is built from the chart's own candles (the tests used 5-minute candles), so
  POC / VAH / VAL can differ by a few pips there.
* Size: about 22,000 of TradingView's 100,000 compiled tokens (estimate); main body about 2,300 tokens. It is the
  third indicator on the GBPUSD chart (3 of the Essential plan's 5).

## GBPUSD confluence search (8 Dec 2026) — `research/reports/gbp_confluence.md`

You listed many more setups and confluences and asked to combine and improve them. Each became an exact rule
(`research/prereg_v4.md` Addendum T): **27 entry triggers** — RSI oversold and divergence, MACD cross and divergence,
EMA 9/50 cross, engulfing, pin bar, inside-bar breakout, morning star, Bollinger re-entry and squeeze breakout,
20-candle breakout, break and retest, liquidity sweep, Wyckoff spring, FVG retest, order-block retest, support
bounce, trendline bounce, counter-trendline break, channel, double bottom, POC and value-area bounces, the 80 % rule,
volume breakout and volume climax — each alone and with one or two of **17 confluences** (trend, EMAs, RSI, MACD,
support, bands, strong candle, session, divergence, FVG / order block, ADX, recent sweep, volume), with 4 exits, on
5 m, 15 m, 1 h and 4 h: **66,528 combinations**, plus two models that use every confluence at once (a confluence
count and a ridge regression).

* **Result: nothing passed.** The best 50 per timeframe went to a second period; only 39 % of them stayed positive
  (luck would give about 50 %). Two passed the second stage and both lost on the untouched data (4 h pin bar at
  support in a quiet market: −0.21 R a trade over 131 trades in 2020–2026; 15 m RSI oversold + support + volume:
  −0.14 R over 302 trades in 2018–2020).
* **Closest misses:** the 4-hour 80 % rule (value-area re-entry with volume) was positive in both periods (+0.42 and
  +0.49 R) but on only 58 and 31 trades, and not clearly better than random entries.
* **Combined models:** trading only when 8–10 confluences agree lost on every timeframe; the ridge model avoided the
  worst trades but its picks still lost after costs.
* No script changes. Engine checks: pivots and the stateful triggers rebuilt by separate loops (0 differences), the
  short side equal to the long side on negated prices (0 differences except 3 volume-profile ties), the fast evaluator
  equal to the trade-by-trade path, ~1,200 trades re-simulated (0 mismatches).

## GBPUSD on other timeframes (8 Dec 2026) — `research/reports/gbp_timeframes.md`

You asked not to stop at 5 minutes. Five common setups were written once in candles and run on **1-minute, 15-minute,
30-minute, 1-hour, 4-hour and daily** charts (rules frozen first: `research/prereg_v4.md` Addendum S): **T1** pullback
in the higher-timeframe trend, **T2** 20-candle breakout (trend following, trailing or 3R exit), **T3** fakeout fade,
**T4** Bollinger-band fade, **T5** EMA50/200 cross (1 h and up). Costs now include **overnight swap** (assumed 0.5 pip
a night, Wednesday ×3). Each timeframe was chosen on one stretch of data and judged once on a stretch kept aside:
1 m on Oanda 2010–2017 → 2018–2020; 15 m / 30 m / 1 h on 2020–2026 → Oanda 2010–2020; 4 h / daily on 2006–2020 →
2020–2026.

* **Result: nothing passed, on any timeframe.** 0 of 45 versions passed discovery; 0 of 27 chosen versions passed
  the kept-aside test. Nothing new goes into the scripts.
* **1-minute:** every setup lost about 0.23–0.27 R a trade. Before costs they were near zero; the 0.9-pip cost is a
  quarter of a 3–4-pip stop.
* **15 m – 1 h:** smaller losses; the best kept-aside result was the 1-hour breakout with a 3R target, +0.03 R
  (t 0.8 — luck-sized).
* **4 h:** the trailing breakout looked good in 2006–2020 (+0.10 and +0.30 R) but did not beat random entries clearly
  and lost in 2020–2026 (−0.11 R).
* **Daily:** about one trade a month or fewer — too few to tell; median stops 81–267 pips.
* **Money:** on 1 h and above, one trade at the smallest lot (0.01) risks 3.7–44.5 % of $60, so 1 % risk is not
  possible there with this balance.
* Engine checks: about 1,800 trades re-simulated by a separate plain loop (0 mismatches), higher-timeframe candles
  always closed before use, swap nights and entry rules recomputed independently (0 differences).

## GBPUSD wider search (8 Dec 2026) — `research/reports/gbp_search.md`, Signals v1.1

You asked for more: keep looking until something works, cover scalping **and** day trading, and warn when an open
trade has gone bad. Searching until something "looks good" on the same data finds luck, so the whole search was
written down first (`research/prereg_v4.md` Addendum R) and judged on **untouched older data**: Oanda GBP/USD candles
2010 → March 2020 (`research/data/README.md`), run once after every choice was made on 2020–2026.

* **Tried:** fading fake breakouts of the 2-hour, Asian, previous-day and 00 / 50 levels (R1); Bollinger-band fades in
  Asia and in London / New York (R2); a trend-pullback day trade with H4 + H1 trend (R3); a previous-day high / low
  breakout day trade (R4); trading with or against the London move into New York (R5); time-of-day drift in every
  hour (R6); and the dollar flows around the London 4 pm and Tokyo fixings described in research papers (R7). 30
  versions, plus all 24 hours checked for drift.
* **Result: nothing passed.** No version made money after costs in both 2020–2023 and 2023–2026 with a result clearly
  different from chance, and none of the chosen versions passed the 2010–2020 test. The fades lost in every one of
  the ten older years (−0.09 and −0.11 R a trade). The closest to working was the previous-day breakout day trade:
  +0.09, +0.01 and +0.03 R a trade in the three periods — about break-even, with 20–28-pip stops ($8–11 at 0.04 lot)
  and losing runs of $150–560 at 0.04 lot. It is in the Signals script as **D7**, practice only, off by default.
  Addendum Q's six scalps also lost on 2010–2020 (−0.08 to −0.20 R), and so did the gold SN1 model (−0.04 R).
* **Close-the-trade warnings (tested on about 120,000 trades):** after each warning the target was still reached only
  8–20 % of the time (normally about 40 %), so the warnings do tell you the trade has turned bad. But closing at the
  warning was on average slightly **worse** than letting the stop do its job (−0.01 to −0.10 R), in every period —
  GBPUSD tends to bounce back a little after a sharp move. So they are shown as ⚠ warnings with those numbers
  (your choice), not as "close now" orders.
* **Script check:** a Python copy of D7's script logic gave the same 747 entries as the backtest engine on 2020–2026
  candles, and the same result on 741; the other 6 are Fridays where the data feed stopped early (the engine closed
  at the last candle, the script closes at 17:00 New York). Offline checks pass (syntax parse, names, arguments,
  return types, shadowing, global assignment in functions, table indices; about 2,200 estimated tokens). Not compiled
  here — if TradingView shows a red error, send the whole line with its number.

## GBPUSD (8 Dec 2026) — `GBP_Map.pine`, `GBP_Signals.pine`, `research/reports/gbp_study.md`

You switched to GBPUSD and asked for a map, a breakout warning, and pullback / rally / breakout / retest scalps for
$5–10 an hour at 0.04 lot. Rules were frozen first (`research/prereg_v4.md` Addendum Q), then tested on 498,341
five-minute candles (Twelve Data, Mar 2020 → Dec 2026; design period to Jun 2023, check period after) at Razor cost
(0.9 pip a trade; 1.5 pip stress test). Full results: `research/reports/gbp_study.md`.

* **No setup passed.** All six scalps lost after costs in both periods (−0.09 to −0.25 R a trade), also with the
  filters the test allowed (London + New York hours, fast market). Before costs they were about break-even
  (−0.09 to +0.01 R); the 0.9-pip cost on 3–9-pip stops decides it. Unfiltered, pullback, rally and breakout did worse
  than random entries. The gold SN1 model on GBPUSD 15-minute was slightly positive but not distinguishable from random,
  with median stops of 31–54 pips ($13–22 a trade at 0.04 lot).
* **Breakout warning: failed.** After a squeeze, a big move was *less* likely, and its direction was a coin flip. The
  Map shows no squeeze warning.
* **Fakeouts:** about 6 in 10 breaks of a 2-hour, Asian, previous-day or 00 / 50 level closed back inside within
  30 minutes; the failed ones went only 3–6 pips past the level (median). Moves are slightly more likely to be partly
  reversed than continued (negative autocorrelation on 5 m, 15 m and 1 h) — that is why chasing breaks lost.
* **Smart-money pattern, measured:** London broke at least one side of the Asian range on 98 % of days and both
  sides on 32 % (the "Judas swing" stop hunt is real as a pattern) — but trading the fake-out back (S6) still lost after costs.
* **When it moves (Philippine time now, Nov – Mar):** 21:00–24:00 PHT is the fastest (median 25–28 pips an hour;
  10 pips in about 25 minutes), London 15:00–21:00 next (10 pips in about 30 minutes); Asia 08:00–15:00 is slow
  (85 minutes for 10 pips). One hour earlier from mid-March.
* **$5–10 an hour:** $5 = 12.5 pips, $10 = 25 pips at 0.04 lot. Even a perfect hindsight trade reached $5 in only 65 %
  of London + New York hours and $10 in 22 %. Every tested setup made a small loss per hour. Risk does matter:
  a 20-pip stop at 0.04 lot is $8 = 13 % of $60.

**Install:** open a GBPUSD **5-minute** chart (Pepperstone feed), add both scripts (Pine Editor → New → Indicator →
paste → Save → Add to chart). The Signals marks stay off until you switch a setup on; use them on a demo account only.
Alerts are off by default; to use them, switch them on in settings and create one alert with
"Any alert() function call". Size: Map about 2,900 and Signals about 1,900 estimated tokens, no `request.*` calls.
Offline checks pass (syntax parse, names, arguments, return types, shadowing, global assignment in functions, table
indices); not compiled here — if TradingView shows a red error, send the whole line with its number.

**Sources read (web and YouTube):** London breakout on GBP/USD: [Backtrex 2016–2026 test, −60 %](https://backtrex.com/en/backtests/london-breakout-gbp-usd),
[Trader's Second Brain](https://traderssecondbrain.com/strategies/london-breakout-gbpusd-20-pip-stop),
[RelicusRoad (self-reported ~44 % first-hour fakeouts)](https://relicusroad-md-website.pages.dev/blog/london-breakout-strategy),
[fxnx Frankfurt trap](https://fxnx.com/en/blog/london-breakout-strategy-how-outsmart-frankfurt-trap). Scalping guides:
[fxnx GBP/USD scalping](https://fxnx.com/en/blog/scalping-gbp-usd-guide-cable-mastery),
[Admirals scalping guide](https://admiralmarkets.com/education/articles/forex-strategy/simple-forex-scalping-strategies-and-techniques).
Volatility and hours: [Babypips volatility per hour](https://support.babypips.com/hc/en-us/articles/26639578179988-Volatility-Per-Hour),
[EBC best time to trade GBPUSD](https://www.ebc.com/forex/best-time-to-trade-gbpusd),
[TitanFX GBP/USD guide](https://research.titanfx.com/forex-trading/gbpusd-forex-trading). Costs:
[Pepperstone spreads and commissions](https://pepperstone.com/en/trading/spreads-swaps-commissions). Smart money / Judas
swing: [LuxAlgo](https://www.luxalgo.com/library/concept/judas-swing/), [TMGM](https://www.tmgm.com/en-in/academy/trading-academy/judas-swing),
[TradingView GBPUSD Judas swing journal](https://tw.tradingview.com/chart/GBPUSD/jUn0cZfC-Trading-GBPUSD-Judas-Swing-Strategy-18-03-2025),
[Asia Forex Mentor ICT/SMC London session video](https://www.youtube.com/watch?v=Ujtiqz4bLeU). Research papers:
[Breedon & Ranaldo, intraday FX patterns (2013)](https://econpapers.repec.org/RePEc:wly:jmoncb:v:45:y:2013:i:5:p:953-965),
[Elaut, Frömmel & Lampaert, intraday momentum in FX (2018, RUB/USD)](https://econpapers.repec.org/RePEc:eee:finmar:v:37:y:2018:i:c:p:35-51),
[Krohn, Mueller & Whelan, FX premia around the clock](https://acfr.aut.ac.nz/__data/assets/pdf_file/0007/190753/Krohn_Mueller_Whelan_Jun2018_FXPremiaAroundTheClock.pdf),
[Bank of Canada 2021-48, FX fixings and returns around the clock](https://www.bankofcanada.ca/2021/10/staff-working-paper-2021-48/).

## Sniper rulebook SN1 (research, 7 Dec 2026) — `XAUUSD_sniper_rulebook_SN1.md`

Your SP2 rulebook was re-tested from its text alone (rules frozen first: `research/prereg_v4.md` Addenda O and P;
full results `research/reports/sp2_retest.md`). SP2-A's 15-minute result held up on the same 21 years (+0.31 R a trade
at Razor cost), but only its entry time window passed the both-periods rule as a filter. The rulebook's default,
**SN-15** (15m, H1 trend, sweep → reclaim → BOS → higher low → trigger, 07:00–21:00 PHT now), averaged +0.18 R a
trade over 745 trades after costs, about 3 signals a month; 5 minutes was not distinguishable from zero and 1 minute
lost. No automatic "close now" exit beat holding, so they are warnings with the measured chance of still reaching
the target. At a $60 balance and 1 % risk every signal is SKIP (today's stops are about $39–44 per 0.01 lot).

**Script (7 Dec 2026): `dist/essential/XAU_SN1_Sniper.pine`.** Put it on a **15m** XAUUSD chart (Pepperstone's feed is
closest to your MT5 prices) in place of the Scalper. Type your balance in its settings; with $60 every signal shows as
a grey SKIP paper trade, which is a free forward test. Create one alert on it with "Any alert() function call".
Size: about 16,600 of the 100,256 compiled tokens, main body 1,575 tokens, no `request.*` calls. A Python copy of the
script's logic gave the same trades as the backtest engine (15m 102 / 102, 5m 308 / 308 on Dec 2023 → Dec 2026
candles; `research/sn1_port_check.py`). It is not compiled here: if TradingView shows a red error, send the whole
line with its number.

## r15 in short — 14 older years tested (Kaggle): the default signals lost money in every year

You asked me to try the Kaggle dataset
[XAUUSD Gold Price Historical Data](https://www.kaggle.com/datasets/novandraanugrah/xauusd-gold-price-historical-data-2004-2024).
It downloaded (Kaggle's own library, no login): gold 1-minute and 5-minute candles with tick volume, June 2004 →
30 Jan 2026. Every earlier test used Dec 2023 → Dec 2026. **2010–2023 is 14 years that none of these rules were
built or tested on**, so it is the fairest check we have. The rules were frozen and pushed first
(`research/prereg_v4.md` Addendum N); the full results are in `research/reports/backtest_kaggle.md`.

**The Scalper's default signals (Intraday fast: Stop-hunt + Breakout + Trend dip, H1 trend, confirmation candle,
2R, stop after 2 losses a day), 2010–2023, $0.30 spread:**

| Signals | Trades | Won | Per $1 risked | $ a trade at 0.01 lot | $ total at 0.01 lot | 2010–16 | 2017–23 | vs random entries at the same times |
|---|---|---|---|---|---|---|---|---|
| All default signals | 8,826 (2.5 a day) | 36% | −0.10 | −$0.28 | −$2,473 | −0.10 | −0.11 | slightly better, not clearly (t 1.30) |
| Intraday mode (H1 + H4) | 6,426 | 36% | −0.10 | −$0.27 | −$1,753 | −0.08 | −0.11 | not clearly better (t 1.19) |
| Stop-hunt reversal only | 1,447 | 40% | −0.10 | −$0.34 | −$494 | −0.09 | −0.10 | worse (t −1.37) |
| Breakout only | 5,272 | 36% | −0.10 | −$0.25 | −$1,292 | −0.10 | −0.11 | not clearly better (t 1.16) |
| Trend dip only | 7,916 | 35% | −0.09 | −$0.25 | −$1,960 | −0.08 | −0.10 | better (t 2.09), but still lost after the spread |

* **Every one of the 14 years lost** for the default signals (from −0.05 in 2013 and 2017 to −0.14 in 2010, 2014
  and 2019, per $1 risked).
* **Why:** before the spread the signals made almost nothing (+0.02 per $1 risked). Their median stop was $2.26,
  so the $0.30 spread cost about 0.12 of the risk per trade on average, far more than the edge. In the Dec 2023 – Dec 2026
  test the median stop was $5.57 (gold moves more now), so the spread cost less (about 0.07) and the result was
  close to break-even (−0.016) — still not a profit.
* **Is the Kaggle data the problem?** No. On the same dates (12 Dec 2023 → 12 Sep 2025) the two data feeds give
  1,200 and 1,199 default trades, 36% won in both, −0.045 and −0.059 per $1 risked, and 739 trades at exactly the
  same candle and side.
* **Tick volume, 14 rules** (the volume rules tested before with US-exchange GLD volume, now with the broker's tick
  volume in all hours): **none passed; every one lost** in both halves. A breakout on high volume was clearly worse
  than random entries (−0.18 per $1 risked, t −2.50). Volume filters did not rescue the default signals (high
  volume −0.12, low volume −0.10). So no volume rule was added.

**What changed in the Scalper (r15): text only.** The Mode tooltip now carries this warning, and the header notes it.
No setting, setup or default was changed: the frozen rule leaves that to you, because a change picked by looking at
these years could not be checked on any untouched data. My honest reading: there is no evidence that these signals
make money after the spread, on recent years or older ones. Please use them on a **demo account** (IC Markets gives
one free) to learn the setups, not as a reason to place real trades.

## r14 in short — US news times tested; a news blackout you can switch on

**Sources added (with your permission):** the official US release calendars (FRED and ALFRED of the St. Louis Fed:
jobs report, CPI, PPI, GDP, PCE, retail sales; the Federal Reserve's FOMC calendar), 223 events from Dec 2023 to
Dec 2026, and published research on intraday patterns (below). Rules written down first (prereg_v4.md Addendum M),
then tested on 3 years of gold (research/reports/backtest_news.md). All results RESEARCH:

| Idea | Trades | Won | Per $1 risked | Note |
|---|---|---|---|---|
| Scalper default signals, all | 2,081 | 37% | −0.016 | |
| … only those near news (30 min before – 60 min after) | 27 | 37% | +0.081 | few; bigger stops (median $7.91), −$1.65 a trade at 0.01 lot |
| … without those | 2,054 | 37% | −0.018 | |
| News momentum: trade the direction of the big news candle (≥ 1.5 ATR), 2R, 1 hour | 195 | 44% | +0.049 | positive in 2024, 2025 and 2026, but lost at a $0.75 spread and was not clearly better than random |
| Same, after the first 15 minutes | 149 | 44% | −0.072 | |
| Intraday momentum into the COMEX close (01:00–01:30 / 02:00–02:30 PHT) | 754 | 40% | −0.124 | worse than random |
| Same, from the morning's direction | 751 | 41% | −0.110 | worse than random |

Intraday momentum (the day's direction so far predicting the last half hour) is documented for stock indexes and
commodity futures ([Gao et al. 2018](https://www3.nd.edu/~zda/intramom.pdf); [Jin et al. 2020, Chinese commodity
futures](https://ideas.repec.org/a/wly/jfutmk/v40y2020i4p632-650.html)); on spot gold in 2023–2026 it lost. The
London PM gold-fix pattern ([Caminschi & Heaney 2014](https://ideas.repec.org/a/wly/jfutmk/v34y2014i11p1003-1039.html))
was measured on the fixing that was replaced in 2015 ([LBMA](https://www.lbma.org.uk/alchemist/issue-73/has-there-been-a-decade-of-london-pm-gold-fixing-manipulation)),
so it was not tested. News-day commentary ([Kitco, Jan 2024](https://www.kitco.com/news/article/2024-01-05/stronger-expected-us-jobs-report-results-volatile-price-swing-gold))
describes the fast reversals seen in the test.

**New in the Scalper: News blackout (OFF by default).** Type today's news times in Philippine time (e.g. `20:30`,
or `21:30` from early November to mid-March; FOMC `02:00` / `03:00`). With it on, a setup whose entry candle opens
from 30 minutes before to 60 minutes after one of them becomes a grey "skipped" note with an alert, like the
too-big-stop skip. It is off by default because, by the rule fixed before the test, the signals near news were not
worse per $1 risked. It can still spare you the big-stop news candles if you prefer.

## r13 in short — back to r11's behaviour, plus a "bait reversal" setup you can switch on

You preferred r11 (your file "XAU_SMC_v4_Scalper_6.pine" is r11 exactly). r13 keeps r11's defaults: every signal is
drawn (✗ when the stop is bigger than your max risk) and the target is 2 × the risk. r12's "skip big stops" and "$
take profit" stay as inputs, switched off.

**New setup: Bait reversal** (input, OFF by default). It is the closest a closed candle can get to the low of a "bait"
dip: price dips to (or up to 2 ATR past) the lowest low of the last 4 hours, where the stops sit, while it is under
the M5 20 EMA; then a bullish engulfing or hammer candle closes back above that low → BUY at that close, stop just
under the dip low (mirror for SELL). On 3 Dec 2026 it would have bought at about 3,656 (the 16:40 PHT engulfing after
the 3,648 low), stop about 3,648.4 ($7.40 at 0.01 lot), 2R target reached in about an hour.

Tested first (prereg_v4.md Addendum K, research/reports/backtest_rev.md), all RESEARCH:

| Row | Trades (3 years) | Won | Average a trade at 0.01 lot | Note |
|---|---|---|---|---|
| With the H1 trend (as the Scalper uses it) | 4,537 (about 6 a day) | 31% | −$0.31 (−0.11R) | worse than random entries at the same times |
| Both directions, no trend filter | 8,927 | 31% | −$0.30 | |
| H1 trend, stops ≤ $4.78 only | 3,538 | 30% | −$0.38 | |
| H1 trend, stops ≤ $4.78, $5 target | 3,567 | 32% | −$0.37 | |

The rule written down before the run said it ships ON only if the H1 row is −0.05R or better; it is −0.11R, so it
ships OFF. The pattern that caught 3,648 also fires on about 6 other dips a day, and most of those keep falling.

**An entry at the exact low is not possible in real time.** The low is only known after price has left it; the
earliest moment a candle can show "buyers took over" is its close (3,655.6 on 3 Dec, $7 above the low). Buying before
that (a limit at the low) was tested in Addendum H: every version lost.

**Tick volume** is now shown on every signal ("tick vol 1.8× avg"): the signal candle's volume against its 20-candle
average. Information only: on IC Markets it counts price changes, not contracts, and the 3-year test data has no
volume, so no volume rule could be tested. A volume footprint (buy vs sell volume at each price) needs real exchange
volume and TradingView's footprint data (`request.footprint`), which is not available on the Essential plan.

## Volume, tested (Addendum L) — no volume rule passed, so no volume rule was added

The XAU/USD test data has no volume and IC Markets' XAUUSD volume is tick volume (price changes, not contracts). So
the test used the gold ETF **GLD**, which trades on a US exchange with real share volume: 3 years of 5-minute and
1-minute bars from Twelve Data (data/README.md). Its 5-minute moves track spot gold closely (correlation 0.87). Its
volume exists only 09:30–16:00 New York = **22:30–05:00 Philippine time** (21:30–04:00 in US summer), so every
volume rule can only fire then. Dukascopy's 24-hour tick data was tried first; its server refused the download
("Too Many Requests").

15 rules were written down and committed before any result was computed (prereg_v4.md Addendum L), then tested on
every candle from Dec 2023 to Dec 2026 against random entries at the same clock time and against the same trades taken
the other way (research/reports/backtest_vol.md). "Volume" = the candle's volume ÷ its normal volume at that time of
day; "delta" = buy volume minus sell volume from the 1-minute bars inside the candle (the closest thing to a footprint
that bar data allows).

| Idea | Trades | Won | Average a trade (R) | Verdict |
|---|---|---|---|---|
| Bait reversal (r13 setup), US hours, no volume check | 1,125 | 35% | −0.064 | RESEARCH |
| … only when volume is big (≥ 1.5× normal) | 359 | 36% | −0.050 | RESEARCH |
| … only when volume is quiet (< 1× normal) | 717 | 35% | −0.053 | RESEARCH |
| … only when the candle's delta shows buyers (sellers for a sell) | 790 | 37% | −0.013 | RESEARCH |
| Volume climax (≥ 3× normal) at the 4-hour low / high | 337 | 32% | −0.078 | RESEARCH |
| … with the H1 trend | 139 | 36% | +0.023 | RESEARCH (fails the cost, random and reverse checks) |
| Absorption (big volume, small candle) at the 4-hour low / high | 128 | 25% | −0.241 | RESEARCH |
| Delta at a sweep (low taken, buyers' delta ≥ 0.3) | 1,201 | 36% | −0.014 | RESEARCH |
| 1-hour breakout with the H1 trend, no volume check | 1,736 | 36% | −0.020 | RESEARCH |
| … only with volume ≥ 2× normal | 454 | 36% | −0.008 | RESEARCH |
| Volume profile: rejection at yesterday's value-area low / high | 733 | 35% | −0.093 | RESEARCH |
| … with the H1 trend | 373 | 34% | −0.120 | RESEARCH |
| Scalper default signals in US hours | 307 | 41% | −0.021 | RESEARCH |
| … only when the signal candle's volume is big (≥ 1.5×) | 55 | 44% | +0.093 | RESEARCH (55 trades in 3 years; 2026 −0.236) |
| … only when it is quiet (< 1×) | 207 | 40% | −0.076 | RESEARCH |

What it means: in this test, adding volume changed the results by a few hundredths of R. Big volume at a dip did not
tell the dips that turned (like 3,648 on 3 Dec) apart from the ones that kept falling. No row beat random entries at the
same times by the required margin (best t = 1.50, needed 2). By the rule fixed before the run, no volume rule is added
and the "tick vol" number on the signal boxes stays information only. Limits: one volume source (GLD, US hours only),
one set of thresholds, 3 years.

## r12 in short — no BUY / SELL with a stop your account can't take; $5 target

On 3 Dec 2026 at 22:32 PHT the Scalper drew a Trend dip BUY at 3,757.41 with the stop at 3,738.03: $19.38 at 0.01
lot, marked ✗ (over the $4.78 max risk) but still drawn as a big BUY. In r12:

* **Skip signals whose stop is bigger than my max risk** is ON by default. Such a setup is no longer a BUY / SELL: a
  small grey "BUY skipped · stop $19.38 > your $4.78" note, an alert marked SKIPPED (not a trade) and a "Last
  skipped" line in the panel. While the confirmation candle forms, the top row already says "its stop would be about
  $X: it will be SKIPPED".
* **Take profit in $ at your lot**, default $5 (one-target plan): close when the trade is $5 in profit (a $5 move at
  0.01 lot). 0 = the old 2 × risk.
* Tested first (prereg_v4.md Addendum J, research/reports/backtest_small.md, the r10 default system), all RESEARCH:

| Rule (0.01 lot, $0.30 spread) | Trades (3 years) | Won | Average a trade | Days with a signal | Longest gap |
|---|---|---|---|---|---|
| r10 as it was (big stops allowed, 2R) | 2,081 | 37% | +$0.18 | 99% | 1 day |
| Skip stops over $4.78, 2R | 1,264 | 34% | −$0.17 | 76% | 11 days |
| **Skip stops over $4.78, $5 target (r12 default)** | 1,302 | 38% | −$0.17 | 76% | 11 days |
| Skip stops over $3.19, $5 target | 808 | 34% | −$0.12 | 56% | 37 days |
| Every signal, stop fixed at $4.78, $5 target | 2,423 | 46% | −$0.23 | 99% | 1 day |
| Every signal, stop fixed at $3.19, $5 target | 2,176 | 37% | −$0.26 | 99% | 1 day |

  No rule with a small stop and a $5 target won more often than it lost, or made money after the spread. Small stops
  are the problem: in 2026 an ordinary 5-minute candle on gold is $4–10 long, so a $3–5 stop is inside the normal
  noise. In 2026 only about 1 signal in 4 had a stop of $4.78 or less (about 150 of 650 in 11 months).

**Why no BUY at the 3,648 low (16:35 PHT)?** The H1 trend was up all day (EMA20 3,654 > EMA50 3,643), so BUYs were
allowed, but none of the switched-on setups was complete: 3,648 was a higher low (the 13:30–14:00 PHT low was 3,646.6,
not taken), so no Stop-hunt; the M5 trend was still down after the drop from 3,690, so no Trend dip; the candles that
crossed the last M5 high (3,657.9) had bodies under half their range, so no Breakout. The system's BUYs came later in
the rally (the ✓ +$33.68 mark). Catching the exact low means buying while the M5 trend is still down: Peak and
Snap-back do that, and both lost in the tests.

**Volume.** IC Markets' XAUUSD "volume" on TradingView is a tick count (how many price changes), not contracts; spot
gold has no central exchange volume. The 3-year test data has no volume at all, so volume rules could not be tested
here. The volume-profile setups in Volume & Zones use time at price (as tested); VP-BRK is the one that passed once.

## r11 in short — stop-hunt zones: where the stops sit, how far the spikes go, and why not to catch them

You asked for a warning when price is about to dip for a moment to take the stops, so you can put a buy limit there.
That idea was tested first, with the rules written down before the runs (prereg_v4.md Addenda H and I):

* **Limit orders just past the stops lost in every version.** Buy limit 0.25 × M5 ATR below the previous-day low,
  the Asian-range low (09:00–13:00 PHT), equal M15 lows or the last M15 swing low (sell limits above the highs), stop
  1 ATR further, target 2R: 12 rows, −0.18R to −0.51R a trade after the spread (−$0.46 to −$1.06 at 0.01 lot), worse
  than random entries at the same times. 71–88% of the filled orders ran more than 1 ATR past the limit within an
  hour: once the stops are hit, price usually keeps going for a while (Osler 2005 found the same in currencies).
  research/reports/backtest_liq.md.
* **How far the spikes go** (research/reports/liq_overshoot.md, a measurement, not a rule test): after price first
  trades through such a level, half the time it runs at least about 2 M5 ATRs further within an hour (3.9 for the
  previous-day low / high), 1 in 10 times 6–13 ATRs. In 2026 money (M5 ATR about $4): half ran $7–12 past the level,
  1 in 10 ran $27–44. In about 2 of 3 cases a candle closed back inside within 15 minutes — so price often does come
  back, but only after a spike much deeper than a small stop.
* **Waiting for that close back inside** (Addendum I, research/reports/backtest_reclaim.md): 6 rows, all RESEARCH.
  Best: the Asian range, 714 trades, 35% won, +$0.36 a trade (+0.01R), failed the 2024–25, $0.75-spread and random-
  entry checks; previous-day and equal levels lost (−$0.47 to −$0.81 a trade); with the H1 trend filter every row
  lost. Still about 0.1–0.4R a trade better than the limit order at the same level.
* A stop that survives 9 in 10 spikes from a limit at the usual spike depth would be about (6.8 − 2.1) × $4 ≈ $19 at
  0.01 lot for the Asian range in 2026 — six times the $3.19 your account allows at 2%.

What the Scalper r11 shows (signals unchanged):

* **Dashed orange lines** at every open zone (previous-day low / high until 16:30 New York, Asian-range low / high from
  00:00 to 16:30 New York, equal M15 lows / highs for 8 hours) and an **orange band** from the level to where half of
  the spikes ended. Hover the line: the tested numbers, the spike sizes in $ at today's ATR, and the stop a limit would
  need at your lot.
* **⚠ PRICE IS NEAR THE STOPS BELOW / ABOVE …** in the top row when price is within 1 × M5 ATR of a zone (input), with
  "don't buy / sell the spike: wait for a candle to close back above / below it". A new panel row lists the nearest
  zone on each side with its distance and spike sizes.
* **⚡ stops taken** mark on the candle that trades through a zone, updated to "↩ closed back above: spike over" or
  "no close back in 15 min: price ran on". Alerts (input): price near a zone, stops taken.
* Information, not signals. The ▲ BUY / ▼ SELL setups are the same as r10 (the Stop-hunt setup already waits for the
  close back through the last swing).

## r10 in short — signals most days (H1 trend only), and every strategy in your documents tested

"The last signal was a week ago." With the H1 + H4 filter (r8 default) the 3-year test had **no signal on 1 gold
day in 5**, gaps of **up to 4 trading days**, and 1 gap in 10 longer than 56 hours; on 3 Dec 2026 H1 turned up while
H4 was still down, so the whole rally gave nothing. r10:

* New default **Mode: Intraday fast — trade with the H1 trend**. A BUY only when the 1-hour trend is up, a SELL only
  when it is down; confirmation candle, 2R, 4-hour exit, one trade at a time, stop after 2 losses a day — as before.
  In the test (prereg_v4.md Addendum G, research/reports/backtest_g.md, row G_R10): **a signal on 99% of gold days,
  longest gap 1 day**, about 2.7 a day; results about the same as H1 + H4 (+$0.18 vs +$0.20 a trade at 0.01 lot,
  neither proven). H1 + H4, Scalping and Off are still in the Mode list.
* Per setup with the H1-only filter + confirmation: Breakout 1,667 trades, 38% won, +$0.57 a trade, better than random
  entries (t 2.1) but lost before 2026 and at a $0.75 spread; Trend dip 2,498 trades, +$0.30, t 2.1, same failures;
  Stop-hunt 376 trades, +$1.16, about break-even in R. All **RESEARCH**.
* In every row, the trades with a stop of $4.78 or less (what $159 allows at 0.01 lot) lost money.

**Your documents and transcripts, setup by setup** (all **RESEARCH** — none passed):

| Setup (source) | Where tested | Result after the $0.30 spread |
|---|---|---|
| Sweep → M15 BOS → OB tap → M5 MSS (M5 strategy, course 2, unified SET-SWEEP) | base prereg (simplified); G_A_OB15_MSS | −0.13R; −0.04R |
| HTF delivery → M15 OB → M5 MSS (OB course, SET-OB) | G_OB15_MSS | −0.07R, worse than random |
| Smart Risk A: M15 sweep + BOS → OB → M5 IFVG | G_A_OB15_IFVG | −0.02R (+$0.04 a trade) |
| Smart Risk B / SD-C: H1 zone, 30% depth → M5 MSS | G_B_OBH1_MSS | −0.04R, 100 trades in 3 years |
| Smart Risk C: H1 CHoCH → FVG → M5 IFVG | G_C_FVGH1_IFVG | +0.14R but only 39 trades in 3 years (1 every 3 weeks) |
| Volume profile: POC bounce, value-area rejection / breakout, 80% rule (course 3) | Addendum A | VP_BRK passed once (145 trades), fragile; others no |
| Asian range breakout / fade, NY first hour (M5 strategy sessions) | base prereg | breakout passed, but its stops never fit $159 |
| 4-hour range fake breakout (Data Trader) | G_4HR, G_4HR_H1 | −0.07R; −0.05R |
| SMMA 21/50/200 + three-line strike (The Moving Average) | G_3LS | −0.04R |
| 9 SMA pullback (transcript 3) | G_9MA | −0.08R |
| EMA pullback, breakout, retest, FVG, BB fade, sweep + MSS, peaks | Addenda B–E | all negative or break-even |

## r9 in short — no GET READY against the trend or with a stop you can't afford

On 3 Dec (price 3,764, H1 up, H4 down) the panel said "⚠ GET READY TO SELL only if a candle closes below 3,720.63"
although its own trend row said "trends disagree: no signals". r8 checked the trend before drawing GET READY marks on
the chart but not in the panel. Also, the stop-hunt trigger is the last M5 swing low (high), which in a fast rally
can be far away: that SELL would have needed a stop of about $46. r9 (display only; which signals fire is unchanged):

* The panel's big row says **"NO SIGNAL: the H1 and H4 trends disagree"** when they disagree, and every setup line
  says "paused: the trends disagree".
* GET READY (panel and chart) only appears when the BUY / SELL it waits for is allowed by the trend **and** its stop
  (from near the trigger level to beyond the spike) fits your max risk. Otherwise the Stop-hunt line says why, e.g.
  "SELL level 3,720.63 is too far from price: the stop would risk about $46, over your $4.78: skip". A mark already on
  the chart is removed when that becomes true.
* "Waiting for confirmation" is only shown if the trend still allows that side; Trend dip says when the M5 trend is
  against the bigger trend.

## r8 in short — trade only with the higher-timeframe trend, after a confirmation candle

On 3 Dec the r7 Scalper (no trend filter, every setup switched on, daily loss stop set to 0 by the user) kept
signalling SELL during a $110 rally. r8:

* **Mode** (default *Intraday*): a BUY only when the H1 **and** H4 trends are up (EMA20 above EMA50 on their last
  closed candles), a SELL only when both are down; held up to 4 hours, one target at 2R. *Scalping* uses M15 + H1 and
  60 minutes. Counter-trend setups and GET READY marks are suppressed. The panel shows both trends and which side is
  allowed.
* **Confirmation candle** (default on): the candle after a setup must close beyond it; the entry is that close.
* Defaults: Breakout, Trend dip and Stop-hunt on; Peak and Snap-back off; exit plan *One target*; the daily loss stop
  can no longer be set to 0 (1–10, default 2).
* Test (prereg_v4.md Addendum E, frozen before the run; research/reports/backtest_mtf.md), 16 rows: the filter and the
  confirmation improved every setup. Best row: Breakout, Intraday + confirmation, 1,208 trades in 3 years (1.6 a day),
  38% won, **+0.03R, +$0.59 a trade at 0.01 lot** after a $0.30 spread, positive in 2025 and 2026. It still fails
  two checks (loses at a $0.75 spread; t 1.93 vs random entries, below 2), so it is **not proven**. Trend dip
  Intraday + confirmation was about break-even; Peak stayed negative even with the trend filter.
* Test of the r8 defaults as one system (prereg_v4.md Addendum F; research/reports/backtest_combo.md): Stop-hunt +
  Breakout + Trend dip, Intraday + confirmation, one trade at a time, stop after 2 losses a day. 1,559 trades in 3
  years, 37% won, +$315 in total at 0.01 lot (about +$0.41 a day), but 2024 lost, only 15 of 37 months were up, and
  the largest drop from a peak was $446. Not proven (loses at a $0.75 spread, not clearly better than random entries).
  Stops are often wide: median $5.53, 1 in 10 over $14, largest $80; worst day −$129 at 0.01 lot. The 680 trades
  with a stop of $4.78 or less (3% of $159 at 0.01 lot) **lost**, −$0.31 a trade. Without the daily stop the total
  was +$852 with a similar largest drop ($438).

## r7 in short — Peak entries, two take-profits, TAKE PROFIT NOW, daily loss stop

* **Peak** (on by default): a new 2-hour high (low) fails, i.e. the next candle closes below the peak candle's low
  (above the low candle's high) → SELL (BUY) at that close, stop beyond the peak + $0.40. It is the earliest signal at a
  swing top / bottom that does not repaint; the exact top is only known after price turns.
* **Exit plan** (default *Two targets + take profit now*): close half at **TP1** = 1 × risk and move the stop to the
  entry (a TP1 mark and alert tell you); the rest goes to **TP2** = 2 × risk. **💰 TAKE PROFIT NOW** appears on the
  closed candle where price has given back half of a profit that reached at least half the risk. The panel shows the
  open profit live and warns while the current candle is giving profit back.
* **Daily loss stop** (default 2 losing trades per gold day) and a **lot input** — type the lot you really trade
  (0.02 / 0.03) so every $ figure and ✓ / ✗ uses it. Snap-back is now off by default (−$109.75 in 179 trades on the
  user's M5 chart).
* Test (prereg_v4.md Addendum D, frozen before the run; research/reports/backtest_peak.md), 3 years of M5 after a
  $0.30 spread: Peak one target 7,558 trades, 41% won, −0.05R (−$0.15 a trade at 0.01, −$0.46 at 0.03); two targets
  46% won, −0.09R; two targets + take profit now 51% won, −0.08R. Pin-bar and day-extreme versions were worse. Only
  1 in 3 Peak signals moved $5 in the trade's favour before the exit. **None passed.** The two-target plan wins more
  often but loses more on average, because it cuts winners while losers still reach the full stop.

## r6 in short — plain BUY / SELL, M1 or M5

* Every signal is a big **▲ BUY** or **▼ SELL** on the candle that closed, plus a box: "SELL NOW at …", **one
  sentence why** (e.g. "Price shot up too far, too fast and this candle turned back down"), stop loss, take profit,
  risk / win in $ at your lot, ✓ or ✗ against your max risk. Hover for the exact rule and the test record.
* The panel's top row says what to do now: **▲ BUY / ▼ SELL trade open** (with its levels), **⚠ GET READY**
  (only if a candle closes beyond a price), or **NO SIGNAL: WAIT**.
* Setup names in plain words: Stop-hunt (was SWEEP), Snap-back (was BB-FADE), Trend dip, Breakout, Retest, Gap fill,
  3-candle, Fake breakout.
* **One trade at a time** (on by default): no new signal while one is open, so a BUY and a SELL never show together.
* Runs on **M1 or M5**. Only M5 was tested; on M1 the panel and tooltips say so.
* When a trade ends, its arrow stays with the result (e.g. "SELL ✓ +$4.10"); the last 30 are kept.

## r5 in short — Scalper: entries in every session, no H4 / H1 gate

**Why a new script.** Signals only shows a SWEEP trade when H4 and H1 agree, and it has no validated setup, so in
"Validated only" it stays empty and in Practice it is marked practice. You asked for entries for scalping and intraday
on a real account. Signals is close to TradingView's size limit, so the entries live in a fifth script, **XAU v4
Scalper** (add it on the **M5** chart). It never waits for H4 or H1: the only trend filter, where a setup uses one, is
the M5 EMA20 / EMA50 (or the SMMA 21 / 50 / 200 for 3LS).

| Setup | Entry rule (short) | 3-year test after a $0.30 spread | Default |
|---|---|---|---|
| **SWEEP** | Price trades beyond the last M15 swing (stops taken) → ⚠ WATCH mark; within 12 candles a close through the last M5 swing the other way → entry. Stop beyond the sweep extreme + $0.40, target 1.5R, out after 60 min. | 1,908 trades (≈ 2.5 a day), 45% won, −0.06R; median stop $9.35 | on |
| **BB-FADE** | Close outside BB(20, 2) with RSI(7) ≥ 80 / ≤ 20, then within 3 candles a candle closes back inside → fade to the middle band. | 3,954 trades, 39% won, −0.05R (+0.04R before costs; break-even spread ≈ $0.14) | on |
| PULL | EMA20 / EMA50 trend; a candle dips to EMA20 and closes back on the trend side. | 10,417 trades, 41% won, −0.08R | off |
| RALLY | Strong candle closes through the last M5 swing with the EMA trend. | 7,718 trades, 40% won, −0.07R | off |
| RETEST | That break, then a retest of the level that holds within 12 candles. | 2,102 trades, 37% won, −0.13R | off |
| FVG | Buy / sell limit at the edge of a gap left by a candle with body ≥ ATR. | 10,793 trades, 40% won, −0.11R | off |
| 3LS | Three-line strike in a fanned SMMA 21 / 50 / 200 trend (The Moving Average). | 389 trades, 48% won, −0.015R (your review) | off |
| 4HR | False breakout of the 00:00–04:00 New York range (Data Trader). | 998 trades, 26% hit 2R, −0.07R (your review) | off |

Rules: research/prereg_v4.md Addendum C, frozen before the run; results: research/reports/backtest_scalp_all.md.
**None of these made money after a $0.30 spread**, and none is called proven or validated. Every label shows its
record, your risk in dollars and ✓ / ✗ against your max risk (3% of $159.34 = $4.78 at 0.01 lot). If you also run
Volume & Zones, switch its *Scalp practice setups* off: the Scalper's PULL / RALLY / RETEST are the same ideas without
the H1 filter.

## r4 in short — scalping, and why the bar says "TESTING"

1. **"Why is it still TESTING?"** The bottom bar of Signals showed TESTING whenever no SWEEP setup had formed yet
   (on your screenshot H4 was bearish and H1 bullish, and SWEEP waits until they agree). SWEEP has not passed the
   backtest, so it can only ever be shown as practice. r4 writes **PRACTICE · none yet** there instead (hover it for
   the reason).
2. **Scalp option.** Volume & Zones now has three textbook scalp setups (group *Scalp practice setups*), tested on
   the same 3 years of gold before being added:

| Setup | Rule (short) | Test after a $0.30 spread | Default |
|---|---|---|---|
| **SC-PULL** (pullback) | 02:00–12:00 NY; trend = M5 EMA20 above EMA50 **and** H1 structure up (mirror for shorts); a candle dips to EMA20 and closes back above it, up → long. Stop beyond the last 3 candles + $0.40; target 1.5R; out after 60 min. | 3,328 trades (≈ 4 a day), 42% won, **−0.04R** per trade (+0.04R before costs). It beat random entries (t 2.0), so the pullback has a small real edge — but the spread eats it. Break-even spread ≈ **$0.13**. | on |
| SC-RALLY (momentum) | Same trend; a strong candle closes through the last M5 swing high / low. | 2,430 trades, 38% won, −0.10R, no better than random | off |
| SC-RETEST (break and retest) | After that break, price comes back to the broken level within 12 candles and closes back on the trend side. | 657 trades, 39% won, −0.08R; FAST markets +0.05R (138 trades) | off |

   What this means: **on your $0.30 spread, textbook scalping on gold lost money in the test** — not because the
   pullback idea is wrong, but because the spread is too big a share of a $4 stop. A scalper needs a spread near
   $0.10–0.15 (a raw-spread account: compare spread + commission per 0.01 lot) or a wider stop / bigger target. Use
   SC-PULL to practise reading pullbacks on demo; the label on each one shows this record.
3. **Fixes from your screenshot:** the V&Z panel moved to **Top center** (it sat under TradingView's indicator names
   at top left) and long lines now wrap; the Speed row no longer stays on "learning" (r4 uses a simpler per-hour
   average and shows how many candles it has seen); the Coach row says **when** (Philippine time) the setup it
   explains happened — on your screenshot it was explaining an earlier day's VP-POC. Script titles now show the
   real build (they still said r1).

## r3 in short

1. **Signals "too many tokens" (limit 100,256).** r2 grew past the limit. r3 moved the NY60 setup, the Speed row and
   the Account row out of Signals and cut code that showed nothing (a debug table, a compact-panel branch, unused
   regime arrays). Its size estimate is now 39,542 — below r1's 40,734, which compiled. The estimate is not exact, so
   if TradingView still refuses it, send the number it prints.
2. **Volume & Zones was short** because r1 only drew the Course 3 levels: the setups were waiting for a backtest.
   r3 tested four volume-profile rules on 3 years of gold (one of them is Data Trader's video rule) and added all four
   to the chart as **practice** setups, each labelled with its honest result.
3. **Three backtest bugs were found and fixed** (all in the clock: timed exits closed one candle after entry). The r2
   claim that **NY60 passed was wrong** — it came from one of these bugs. NY60 is removed. Details:
   `research/reports/corrections_r3.md`.

## The volume-profile setups (Volume & Zones, M5 chart)

The profile is yesterday's gold day (17:00–17:00 New York), **time at price** by default (each candle weighs 1),
exactly as tested — the test data has no volume. 60 rows, 70% value area.

| Setup | Rule (short) | Test, Dec 2023 – Nov 2026, after a $0.30 spread | Verdict |
|---|---|---|---|
| **VP-BRK** | First London (02:00–05:00 NY) or New York (07:00–10:00 NY) killzone M5 candle that **closes** across yesterday's VAH / VAL; trade only if H4 and H1 structure agree with it. Stop beyond the candle + $0.40 (≥ $1.50), target 2R, exit 16:55 NY. | 145 trades (≈ 1 a week), 41% won, **+0.19R** per trade; 2024 lost (−0.21R); 95% range −0.05 … +0.44R; trades whose stop fits $4.78: +0.06R | passed the pre-set checks, **fragile** (`research/reports/vp_brk_robustness.md`) |
| VP-80 | 02:00 NY opens outside yesterday's value area, then 4 M15 closes in a row back inside (by 12:00) → trade to the other edge. | 103 trades, +0.19R, but 2026 −0.05R and no better than random entries | failed |
| VP-POC | **Data Trader's video rule 1**: yesterday closed outside its value area → first touch of its POC → rejection (wick + 2 candles, or engulfing) → 2R. | 78 trades, 24% won, **−0.29R**, every year negative | failed |
| VP-REV | A killzone candle pokes beyond VAH / VAL and closes back inside → 2R. | 414 trades, 33% won, −0.05R | failed (off by default) |

On the chart each setup draws entry, stop and target, follows the trade on closed candles and **deletes it when it
ends**, leaving a small result tag (last 12). **Hover the label** for the plain-words reason, the risk in dollars
for your lot size, today's speed and the full backtest record. The panel (top center) shows:

* **Speed** — this hour's ATR against the same hour on the last 20 days: FAST (> 1.3×, scalp pace, a $4 stop can go
  in minutes), NORMAL, SLOW (< 0.8×, day-trade pace). VP-BRK did best in FAST markets in the test (+0.49R, only 23
  trades) and broke even in SLOW ones.
* **Account** — $159.34 × 3% = $4.78, so at 0.01 lot the stop can be at most $4.78 away. A setup whose stop is bigger
  is marked ✗: skip it (the test never moved stops closer).
* **Today** — what each setup is waiting for, why it was skipped, or its open trade.
* **On this chart** — the practice results on the candles your chart has loaded (a few weeks: says very little).
* **Coach** — the latest setup in plain words.

Scalp setups (r4): see the table at the top. Their status shows in the panel's *Scalp setups now* row.

Alerts: turn on **[PRACTICE] alerts** in Volume & Zones, then Create alert → Condition **XAU v4 · Volume & Zones** →
**Any alert() function call**.

Differences from the test you should know: TradingView's H4 candles may start at other hours than the test's
(UTC-aligned) H4 candles, so the trend filter can differ on some days; the H1 / H4 trend is read from the last
**closed** candle, one M5 candle later than the test at the top of each hour; the VP-POC entry is taken on the first
candle that confirms a rejection (on 8 of the 78 test days the test picked a later candle; with the chart's choice
the result is the same, −0.29R).

## What the backtest found (Twelve Data XAU/USD M5, 12 Dec 2023 → 1 Dec 2026, $0.30 spread)

Full tables: `research/reports/backtest_results.md`, `research/reports/backtest_vp.md`; rules frozen before each run:
`research/prereg_v4.md` (Addendum A for the volume-profile rules).

| Setup | Trades | Won | Per trade after spread | Random entries | Stops that fit $159 | Verdict |
|---|---|---|---|---|---|---|
| SWEEP (your v3 / v4 core) | 84 | 32% | −0.13R | −0.05R | 31% | no edge shown |
| VP-BRK | 145 | 41% | +0.19R | −0.11R | 70% | passed, fragile |
| Asian range breakout (03:00–06:00 NY; 1R and 2R versions) | 414 | 54% | +0.10R | −0.01R | **0%** (median stop $30) | passed, but not for this account |
| NY60 breakout | 522 | 52% | +0.03R | −0.01R | 0% | no edge shown (r2 claim withdrawn) |
| 11 other rules (incl. Data Trader's POC rule, VP-80, VP-REV) | 6 – 14,157 each | — | −0.29R … +0.19R | — | — | no edge shown |
| 3 scalps (r4: pullback, rally, retest) | 657 – 3,328 each | 38–42% | −0.10R … −0.04R | −0.11R … −0.08R | 56–77% | no edge after the spread |

What this means for you, in plain words:

1. **Nineteen rule sets were tried (three of them scalps); two setups passed (the Asian breakout in both versions), and neither is something to trust with money yet.** With 19 tries,
   one or two passes can happen by luck. VP-BRK's result leans on one filter and on 2025–26; the Asian range breakout
   needs a $30 stop — 19% of your account per trade at 0.01 lot.
2. **The account is the bigger problem than the strategy.** At 0.01 lot $1 of stop costs $1, and 3% of $159 is
   $4.78. Practise on a demo or a **cent account** (0.01 lot = 1¢ per $1), or grow the account before trading these
   live.
3. **Use the practice setups to learn reading the value area**, keep a journal of each one (did you agree with it?
   what happened?), and compare with the test numbers in the tooltip.

## Your requests (kept from r1 / r2)

* **Signals/containers are removed when a setup ends or becomes invalid.** Signals: `retire()` deletes every drawing
  of a signal on the candle it ends. Volume & Zones: a practice trade's lines and label are deleted on the candle it
  hits the stop, the target or 16:55 New York.
* **Real time.** Pine has no timer: it recalculates on every price update; decisions are taken only when a candle
  **closes**, so nothing appears and then vanishes (no repainting).

## Install (Essential plan)

1. Chart: your gold symbol, **5 minutes** (Signals and the V&Z setups work on M5 only).
2. Pine Editor → New → Indicator → paste each file → Save → Add to chart (replace the r2 versions).
3. Signals group 1 **and** Volume & Zones "Account and costs": type your balance every week.
4. Check that the **CORE** and **CFG** values in the Map's top panel and the Signals *Build* row match.
5. Alerts: one per script that should alert (Signals, and V&Z if you turn on its practice alerts), condition
   **Any alert() function call**. Re-create an alert after changing that script's settings.

## Evidence in one paragraph

See `reports/XAU SMC evidence verification.md`. No published controlled test of order blocks, fair value gaps,
POC / value-area or supply-and-demand rules on spot gold exists; the ones on other markets found them no better than
random zones. The strongest evidence supports the risk rules (news blackout, session timing, the 3% cap).

## What is still open

A demo forward test of VP-BRK (and of the Asian range breakout on a cent or bigger account) is the only route to a
VALIDATED family. SET-OB and the H1 supply / demand setups (SD-C / SD-A) are not tested yet. The news list starts
1 Dec 2026 (AF-24).

Rebuild: `python3 build/tools/assemble.py MAP dist/essential/XAU_SMC_v4_Map.pine build/parts/*.pine` (and `SIG …
Signals`); add `--check` to verify a file matches the sources. Volume & Zones and Sessions are single files.
Backtests: `python3 -m v4.research.run_backtest`, `python3 -m v4.research.run_backtest_vp`,
`python3 -m v4.research.run_backtest_scalp`,
`python3 -m v4.research.run_vp_brk_robustness`; tests: `python3 -m pytest v4/research/tests`.
