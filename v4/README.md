# XAU v4 — XAUUSD SMC system (build v4.0-r2, Essential bundle)

Four TradingView indicators that follow the **unified v4 rulebook**. Signals is the only script that decides trades
and sends alerts; the other three only draw context.

| File (dist/essential/) | Name on the chart | Job |
|---|---|---|
| `XAU_SMC_v4_Signals.pine` | **XAU v4 · Signals v4.0-r2** | Every trading decision, PUB-01 publication, the signal lifecycle (deletes a signal the moment it ends), statistics, the trade panel and **all alerts**. Self-contained. |
| `XAU_SMC_v4_Map.pine` | **XAU v4 · Map v4.0-r2** | Context only: order blocks, gaps, S/R, liquidity, structure, session boxes, dashboard. Never signals or alerts. |
| `XAU_SMC_v4_Sessions.pine` | **XAU v4 · Sessions v4.0-r2** | Weekly Asia / London / New York / overlap table in its own pane. |
| `XAU_SMC_v4_VolumeZones.pine` | **XAU v4 · Volume & Zones v4.0-r2** | Course 3 context: the prior gold day's POC, value area, HVN / LVN, naked POCs, and H1 supply / demand zones. Never signals or alerts. |

Your plan (Essential) allows 5 indicators per chart and alerts, so all four fit.

> **Not compiled here.** TradingView's Pine Editor is the only compiler. All four files passed a syntax parse and
> offline checks (names, arguments, return types, shadowing, global assignment in functions, table indices, size
> estimate). If a red error appears, copy the **whole line with its number**, say which script, and send it.

## What you will see (r2)

**Why the signals used to sit in "TESTING":** your v4 rulebook (PUB-01) publishes a BUY / SELL only for a setup family
that has *passed* a test against random entries at the same times, after the spread, on data it was not built on.
r2 ran that test (below). Your SWEEP setup did **not** pass, so it can never be "validated" as it stands — and the
old default mode therefore showed nothing. r2 changes the default to **Practice**:

* **Practice (default):** every setup is drawn in **amber** with entry, stop, target and a label such as
  `PRACTICE BUY A · SWEEP · backtest −0.12R/trade`. **Hover the label** for the plain-English explanation: why it is a
  setup, where the entry, stop and target are and why, what cancels it, what it risks on your $159, and the honest
  backtest result. It follows its simulated trade and disappears when that ends. Alerts only if **Practice alerts**
  is on (they are tagged `[PRACTICE]`).
* **Forward test (demo):** CANDIDATE families (today: NY60) publish `DEMO` signals for your MT5 demo — only when the
  stop fits your account.
* **Validated only:** nothing until a family passes a demo forward test.

New on the trade panel: **Speed** (FAST / NORMAL / SLOW compared with the usual speed at this hour, and what it means
for your account), **Account** (the biggest stop $159 can hold at 3%), **Coach** (the latest setup's explanation;
hover for all of it), **Families** (each setup's measured backtest, and NY60's running result on your chart).

## New setup: NY60 — New York 60-minute breakout

The only one of eleven tested rule sets that passed the pre-registered test (barely). 08:20–09:20 New York
(21:20–22:20 PHT) builds a range; at 09:20 two pending stop orders go one spread outside it (drawn as dashed lines);
the first one filled is the trade and you delete the other; stop = the other side of the range; target 1R; close at
13:30 New York if neither is hit; cancel both if nothing fills by 11:30 New York. Skipped when both sides break on one
candle. **Honest numbers:** 522 trades, 52% won, +0.01R per trade after spread, random entries −0.01R (t 2.0 — weak
with eleven rule sets tried). The typical stop was **$18**, so at 0.01 lot it risks about 11% of $159: it is shown
for learning and marked TOO BIG. It is not a reason to trade bigger.

## What the backtest found (2024 → 1 Dec 2026, Twelve Data M5, $0.30 spread)

Full table: `research/reports/backtest_results.md`; rules frozen before the run: `research/prereg_v4.md`; the
research behind it: `../reports/Intraday gold strategy evidence.md`.

| Setup | Trades | Won | Per trade after spread | Random entries | Fits $159 at 3% | Verdict |
|---|---|---|---|---|---|---|
| SWEEP (your v3 / v4 core) | 84 | 33% | −0.12R | −0.05R | 31% | no edge shown |
| Same without the sweep | 916 | 36% | −0.02R | −0.01R | 17% | no edge shown |
| NY60 breakout | 522 | 52% | +0.01R | −0.01R | 0% | CANDIDATE (weak) |
| 8 other common intraday rules | 388 – 10,857 each | — | −0.17R … +0.02R | — | — | no edge shown |

What this means for you, in plain words:

1. **The account is the bigger problem than the strategy.** At 0.01 lot each $1 of stop costs $1. 3% of $159 is
   $4.78, so the stop (plus spread) must be ≤ **$4.48** — about one average 2026 M5 candle. Most real setups need
   $6–18. Options: practise on demo; a **cent account** (0.01 lot = 1¢ per $1, so the rules fit); or grow the
   account to about $330+ before trading these setups live.
2. **No setup showed an edge worth trading after the spread.** That includes the popular ones (Asian-range
   breakout, Bollinger fade, end-of-day momentum). Use Practice mode to learn reading structure, liquidity and
   timing, and keep your own journal; treat any live trade as tuition-sized.
3. **Fast vs slow market:** with a stop capped at $4.48, a FAST market turns every trade into a few-minute scalp
   (mostly noise on gold), while a SLOW market turns it into a 30–60-minute day trade, where the evidence is better.
   So the Speed row says: trade *less* when it is fast, be patient when it is slow.

## Your two requests

1. **"Remove the signal / container if the setup becomes invalid or fails."** Every signal has a life:
   WATCH → PENDING → ACTIVE → CLOSED, or CANCELLED. On the candle it ends (TP, SL, break-even, day end, zone
   invalidated, killzone over, news, bias flip, window expired …) `retire()` deletes **every** drawing it owns —
   box, lines, labels and its BUY / SELL marker — sends one EXIT / CANCEL alert if it was published, and saves the
   result in the statistics. Practice drawings disappear when their simulated trade ends or at the 17:00 New
   York roll. Order blocks that were touched, closed through or expired and gaps that lost their middle are removed
   from the Map (r12 behaviour, kept).
2. **"Scan every second and update in real time."** Pine has **no timer**: it recalculates on **every price update**
   (TradingView: free data updates every few seconds, paid plans faster). The panels — the Live row's clock, the
   distance to levels — refresh on every update. **Decisions** (first touch, M5 trigger, gates, publication, exits,
   alerts) are made only when a candle **closes**, as your rulebook requires, so a signal never appears and then
   vanishes (no repainting). Deleting a drawing mid-candle would be undone by Pine itself.

## Install (Essential plan)

1. Chart: your gold symbol, **5 minutes** (Signals works on M5 only; on other timeframes it shows context only).
2. Pine Editor → New → Indicator → paste `XAU_SMC_v4_Signals.pine` → Save → Add to chart. Repeat for Map, Sessions
   and Volume & Zones. Remove the old v3 scripts.
3. Signals → group 1: type your balance in **Account equity $** every week.
4. Check that the **CORE** and **CFG** values in the Map's top panel and in the Signals panel's *Build* row are the
   same. Different CFG = a shared setting differs between the two scripts.
5. Alerts (Signals only): Create alert → Condition **XAU v4 · Signals** → **Any alert() function call**.
   **Delete and re-create the alert after every change** (settings, balance, news list) — TradingView keeps a frozen
   copy. Messages carry `XAU v4 v4.0-r2 · CFG …` so you can see which settings sent them.

## Settings (Signals)

* group 1: **Display mode** (Practice — default / Validated only / Forward test (demo)), **Practice alerts** (off),
  **DEMO alerts** (off), **Show a faint WATCH marker** (off), **Leave a tiny outcome mark after a signal ends** (off).
* group 12: **Weekly loss limit 15%**, **Account breaker** (your −30% rule; off).
* group 15: **Learning mode** (on) shows the Coach row.
* group 16 alerts: ENTRY and FILL / TP1 / EXIT / CANCEL for published signals; `[PRACTICE]` alerts only with
  Practice alerts on.

## Evidence in one paragraph

See `reports/XAU SMC evidence verification.md`. The only controlled tests that could be read found real order blocks
and fair value gaps no better than random zones (on crypto, EURUSD and S&P futures, not gold). No spot-gold placebo test
of any SMC component exists. The strongest evidence supports the risk rules (news blackout, session timing, round
numbers, the 3% cap). That is why every family starts as RESEARCH and why the default chart shows no entry signals.

## What is still open

The other families in your prompt (SET-OB, SET-VPA/VPB/VPC, SET-SDC/SDA) are not built; the backtest suggests
testing them in Python first, against random entries, before adding them to the chart. A demo forward test of NY60
(Phase 8) is the only route to a VALIDATED family. The news list starts 1 Dec 2026 (AF-24).

Rebuild: `python3 build/tools/assemble.py MAP dist/essential/XAU_SMC_v4_Map.pine build/parts/*.pine` (and `SIG …
Signals`); add `--check` to verify a file matches the sources. CORE_HASH is written by the build.
