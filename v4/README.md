# XAU v4 — XAUUSD SMC system (build v4.0-r1, Essential bundle)

Four TradingView indicators that follow the **unified v4 rulebook**. Signals is the only script that decides trades
and sends alerts; the other three only draw context.

| File (dist/essential/) | Name on the chart | Job |
|---|---|---|
| `XAU_SMC_v4_Signals.pine` | **XAU v4 · Signals v4.0-r1** | Every trading decision, PUB-01 publication, the signal lifecycle (deletes a signal the moment it ends), statistics, the trade panel and **all alerts**. Self-contained. |
| `XAU_SMC_v4_Map.pine` | **XAU v4 · Map v4.0-r1** | Context only: order blocks, gaps, S/R, liquidity, structure, session boxes, dashboard. Never signals or alerts. |
| `XAU_SMC_v4_Sessions.pine` | **XAU v4 · Sessions v4.0-r1** | Weekly Asia / London / New York / overlap table in its own pane. |
| `XAU_SMC_v4_VolumeZones.pine` | **XAU v4 · Volume & Zones v4.0-r1** | Course 3 context: the prior gold day's POC, value area, HVN / LVN, naked POCs, and H1 supply / demand zones. Never signals or alerts. |

Your plan (Essential) allows 5 indicators per chart and alerts, so all four fit.

> **Not compiled here.** TradingView's Pine Editor is the only compiler. All four files passed a syntax parse and
> offline checks (names, arguments, return types, shadowing, global assignment in functions, table indices, size
> estimate). If a red error appears, copy the **whole line with its number**, say which script, and send it.

## What you will see — and why the chart may look empty

Your own v4 rulebook decides when a BUY / SELL may appear (**PUB-01**): every gate passes, the grade is A, 0.01 lot
risks ≤ 3%, nothing blocks it — **and the setup family has been validated** (backtest against placebo setups after
costs, then a demo forward test). **No family is validated yet.** So in the default display mode:

* **Validated only (default):** no BUY / SELL signals. The trade panel says *TESTING — no setup family is validated
  yet. Live entry signals are OFF.* Context (bias, no-trade zone, news, levels) is live.
* **Forward test (demo):** CANDIDATE families, tagged DEMO. None exists yet either.
* **Research / log-all:** every setup the rules find is drawn **faint**, tagged **UNVERIFIED — research**, and **no
  alert is ever sent**. Use this to study the setups on your chart today.

The panel's **Today** row counts candidates, how many *would publish if validated*, how many were TOO BIG for the
account, and the SKIPs by gate.

## Your two requests

1. **"Remove the signal / container if the setup becomes invalid or fails."** Every signal has a life:
   WATCH → PENDING → ACTIVE → CLOSED, or CANCELLED. On the candle it ends (TP, SL, break-even, day end, zone
   invalidated, killzone over, news, bias flip, window expired …) `retire()` deletes **every** drawing it owns —
   box, lines, labels and its BUY / SELL marker — sends one EXIT / CANCEL alert if it was published, and saves the
   result in the statistics. Research-mode drawings disappear when their simulated trade ends or at the 17:00 New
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
   copy. Messages carry `XAU v4 v4.0-r1 · CFG …` so you can see which settings sent them.

## New settings (Signals)

* group 1: **Display mode** (Validated only / Forward test (demo) / Research / log-all), **DEMO alerts** (off),
  **Show a faint WATCH marker** (off), **Leave a tiny outcome mark after a signal ends** (off, last 5).
* group 12: **Weekly loss limit 15%** (RISK-06: realised loss of published trades in the gold week stops
  publication until the next week), **Account breaker** (your personal −30% rule; off, not in the fingerprint).
* group 16 alerts: ENTRY and FILL / TP1 / EXIT / CANCEL (published signals only); INFO alerts off by default.
* Retired: Strict / Log-all mode, "Alert from grade", "Closed trade boxes to keep", SETUP and SKIP alerts, ghost boxes.

## Evidence in one paragraph

See `reports/XAU SMC evidence verification.md`. The only controlled tests that could be read found real order blocks
and fair value gaps no better than random zones (on crypto, EURUSD and S&P futures, not gold). No spot-gold placebo test
of any SMC component exists. The strongest evidence supports the risk rules (news blackout, session timing, round
numbers, the 3% cap). That is why every family starts as RESEARCH and why the default chart shows no entry signals.

## What r1 contains and what comes next

r1 implements the SET-SWEEP family (the v3 core) under the v4 publication and lifecycle rules, fixes the mandatory
audit items listed in `AUDIT.md`, and adds the Volume & Zones display. Still to do, in your prompt's phase order:
the other six families (SET-OB, SET-VPA/VPB/VPC, SET-SDC/SDA), the Python reference engine and data (Phase 3), parity
tests (Phase 4), the backtests against placebo setups (Phase 5), grade calibration (Phase 6), and the demo forward test
(Phase 8). Families move from RESEARCH only after those reports exist.

Rebuild: `python3 build/tools/assemble.py MAP dist/essential/XAU_SMC_v4_Map.pine build/parts/*.pine` (and `SIG …
Signals`); add `--check` to verify a file matches the sources. CORE_HASH is written by the build.
