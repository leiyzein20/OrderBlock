# Audit findings — status in build v4.0-r1

Baseline: the v3 sources at build r13 (newer than the audited Map r11 / Signals r10; r12 already fixed AF-19 and
AF-23). Status: **fixed** in r1 · **carried** (fixed earlier, kept) · **open** (not yet) · **doc** (documented, no
code change). Nothing here was compiled; Elle reports compile results.

| ID | Finding | Status in r1 | How |
|---|---|---|---|
| AF-01 | Shared logic inputs duplicated with no sync check | fixed (display) | `CFG` fingerprint of the shared logic settings shown in Map and Signals; `CORE_HASH` of the shared code written by the build |
| AF-02 | Sessions re-types session inputs | open | tooltip says keep them equal; fold into one source later |
| AF-03 | No BUILD / CFG in alerts; OUT without BUILD or time; ids restart on reload | fixed | every alert and log line carries BUILD and CFG; OUT has BUILD, CFG and time; ids = minute of the trigger × 10 + side |
| AF-04 | `cand *` Data Window plots repeat the last candidate | fixed | removed |
| AF-05 | Map legend describes Signals objects | fixed | legend rewritten; "Map = context only" |
| AF-06 | Grade-C allowed setups become live trades | fixed | PUB-01: grade cutoff A, family status, risk, breakers, slot |
| AF-07 | Gate bypass produces live positions and alerts | fixed | bypass → research only, red DEBUG banner, no slot, no alerts, `bypass=1` in logs |
| AF-08 / AF-09 | Spread counted twice for shorts and limit longs; lot formula ignored spread | fixed | §11.1: entry stored as the real fill, R between fills, results without a second spread charge, short day-end exit at the ask, lots from R incl. spread |
| AF-10 | Drawings outlive their scenario | fixed | `retire()` on the terminal candle deletes every drawing incl. the marker; `keepClosed` = 0; optional tiny history marks |
| AF-11 | SETUP label / alert on partial gates | fixed | SETUP label in Research mode only; SETUP alert removed |
| AF-12 | SKIP alerts on | fixed | removed; SKIPs are logged and counted |
| AF-13 | Log-all silenced MGMT alerts of live trades | fixed | replaced by display modes; Research mode never has live trades |
| AF-14 | Opposite signal while a limit is pending | fixed | only a *publishable* opposite signal cancels a pending order (C8) and takes the slot |
| AF-15 | Fill + stop on one bar not counted; BE counted as loss | fixed | a fill counts (incl. same-bar stop); ±0.05R is neither win nor loss |
| AF-16 | Tap outside killzone opens a window; warm-up taps lost; several taps keep the last | fixed | touch always consumes the block; outside a killzone / rollover / news / warm-up → `DROP_KZ` / `DROP_WARM` (logged, no window); same-candle touches keep the block price reached first |
| AF-17 | A sweep later marked FAILED still passes LIQ | fixed | LIQ re-checked at the trigger |
| AF-18 | `penMax` never read | open | |
| AF-19 | OB expiry in calendar ms | carried (r12) | gold-day counter; default 1 day (Course 2 RB8) |
| AF-20 / AF-21 | Weekly feed alignment; intraday weekly H/L skips the reopen bar | open | |
| AF-22 | Room filter ignores an entry inside an opposing zone | open | |
| AF-23 | Map never marked OBs tapped | carried (r12) | |
| AF-24 | News list starts 1 Dec 2026 | open | no reachable source for May–Nov 2026 dates; statistics before Dec 2026 include news bars |
| AF-25 | Entry on the bar that closes as a news block starts | open | |
| AF-26 | Array access relying on short-circuit `and` | partly fixed | tier-1 news check guarded; other spots to review |
| AF-27 | GEOMETRY skip cannot fire | doc | |
| AF-28 | MFE not updated on the fill bar; no time stop | partly fixed (r2) | time exit added (`tExit`; NY60 removed in r3, the field stays for later families); MFE on the fill bar still open |
| AF-29 | "OK" risk tier unreachable at $159.34 | fixed (doc) | Lots · risk tooltip states the smallest-stop risk |
| AF-30 | 2H/3H/4H bias "warming up" forever | open | Signals runs on M5 only (PUB-13) |
| AF-31 | `deadVol` used the unconfirmed ATR | fixed | ATR ratio taken from the last closed candle |
| AF-32 … AF-45 | Partial first candles, latency notes, ring size, request tally, chart-built HTF engine | doc / carried | AF-45: the chart-built HTF engine is kept on purpose |

New in r1 (from unified v4): display modes (PUB-02), family status constants (PUB-03), §14.8 dashboard,
C11 BIAS_FLIP, weekly breaker (RISK-06), optional account breaker (RISK-07), `DROP_*` codes, stable ids,
Volume & Zones script.

New in r2: Practice display mode replaces Research / log-all (PUB-02 amended: practice drawings are explicit,
labelled with the measured backtest, and alert only on request); family NY60 (C8) as CANDIDATE with its own
publication path; CLOSED_TIME exit; one retire pass for all families; Speed and Account rows.

New in r3: NY60 withdrawn (its r2 CANDIDATE status came from a backtest clock bug, see
research/reports/corrections_r3.md); Signals trimmed below the size limit (Speed / Account rows, NY60 and the debug
table moved out or removed); Volume & Zones gains the volume-profile practice setups (prereg_v4.md Addendum A) with
the Speed and Account rows. PUB-03: SET-SWEEP stays RESEARCH; VP-BRK passed the pre-set backtest checks but is shown
as practice until a demo forward test.
