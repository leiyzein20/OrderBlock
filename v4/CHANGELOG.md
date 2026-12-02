# Changelog

## v4.0-r2 — Practice mode, explanations, NY60, speed meter

* Why signals stayed in "TESTING": the backtest (research/reports/backtest_results.md) found no validated family;
  SWEEP lost slightly more than random entries. Default display mode is now **Practice**: every setup drawn in
  amber, clearly labelled with its measured backtest, explained in plain English (hover), deleted when it ends.
  Research / log-all is replaced by Practice; optional `[PRACTICE]` alerts.
* Coach text on every setup (why, entry, stop, target, cancel-if, risk at $159, honest check) and a Coach row.
* New family NY60 (New York 60-minute range breakout, CANDIDATE): pending stop orders drawn at 09:20 New York,
  OCO fill, stop = other side, 1R, time exit 13:30 New York (new exit state CLOSED_TIME), publishes DEMO signals in
  Forward test only when the stop fits the account.
* Speed row (M5 ATR ÷ usual ATR at the same New York hour: FAST / NORMAL / SLOW) and Account row (largest stop
  the balance can hold).
* Families row shows each family's backtest and NY60's running result on the chart.
* Internals: one call site for signal drawings and one retire pass (`f_reap`) for every family (keeps the compiled
  size near 94k of 100k tokens); TROWS 20; per-family logs and statistics.
* Sessions and Volume & Zones: build tag only.

## v4.0-r1 — first v4 build (Essential bundle)

* Signals: display modes (Validated only / Forward test (demo) / Research / log-all); PUB-01 publication with family
  status constants (all RESEARCH), grade cutoff A, 3% cap, breakers and one live slot; the v4 lifecycle with
  `retire()` deleting every drawing of a signal on the candle it ends; one alert per event with BUILD and CFG;
  corrected spread maths (§11.1); taps outside a killzone dropped; failed sweeps fail LIQ; C11 BIAS_FLIP; fills
  counted including same-bar stops; weekly loss limit; optional account breaker; §14.8 status dashboard; Live row;
  PLAN / LAST panel fallbacks of v3 r12 removed (they showed entry and targets for unpublished setups).
* Map: retitled, BUILD / CORE / CFG in the header, legend rewritten (context only).
* Sessions: retitled v4.
* New Volume & Zones: prior gold-day profile (POC, VAH / VAL, HVN / LVN, naked POCs) and H1 supply / demand zones.
* Build: `assemble.py` writes CORE_HASH and has `--check`; checker fixes (`var` locals, `volume`, `set_extend`).
* See AUDIT.md for every audit item and its status.
