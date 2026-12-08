# Changelog

## GBPUSD Confluence v1.0 — your setup list as a TradingView practice tool

* `dist/essential/GBP_Confluence.pine` (new): levels (S/R pivots, trendlines, regression channel, FVG / order-block
  zones, previous-day POC / VAH / VAL, EMA 9 / 50 / 200, Bollinger), a live F1–F17 confluence checklist for BUY and
  SELL, and grey practice marks for any of the 27 Addendum T triggers with up to two confluences and one of four exits,
  or six presets (the closest combinations) with their tested numbers; practice score, alerts. No signals: nothing
  passed. Offline checks pass; about 22k of 100k compiled tokens (estimate).
* `research/gbp_conf_port_check.py` (new): line-by-line port of the script checked against `run_gbp4.py` — triggers,
  stops, confluences, volume profile and the six presets' practice trades all equal (one trendline formula aligned with
  the engine to avoid floating-point ties).
* Check tools: `membercheck.py` understands `map<…>` fields and the `shape` / `location` / `plot` namespaces;
  `scopecheck.py` knows `plotshape`.

## Addendum T — GBPUSD confluence search (research only, no script change)

* Research: `research/run_gbp4.py`, `research/reports/gbp_confluence.md` / `.json`; rules frozen first in
  `research/prereg_v4.md` Addendum T. 27 triggers × 17 confluences (none, one or two) × 4 exits on 5 m / 15 m / 1 h /
  4 h (66,528 combinations) plus confluence-count and ridge models; Oanda tick volume for the volume-profile and
  volume setups. Three stages (design shortlist → check with random entries → one holdout run): 2 reached the
  holdout, 0 passed. Full table of every combination: `research/data/gbp_confluence_all.csv.gz` (not in git).

## Addendum S — GBPUSD on 1 m, 15 m, 30 m, 1 h, 4 h and daily (research only, no script change)

* Research: `research/run_gbp3.py`, `research/reports/gbp_timeframes.md` / `.json`; rules frozen first in
  `research/prereg_v4.md` Addendum S; new 1-minute data `research/data/gbpusd_oanda_m1_utc.csv`
  (`research/tools/oanda_merge.py --minutes 1`). Setups T1–T5 on six timeframes with spread + commission + overnight
  swap; 45 versions, 27 chosen and run once on kept-aside data. None passed discovery, none passed the kept-aside
  test, so no script changes. Engine: candles per timeframe on the forex day, closed higher-timeframe trend, stops
  filled at the open after gaps, rollover counting; checked by a separate plain loop (0 mismatches in ~1,800 trades).

## GBPUSD Signals v1.1 — warnings and D7; Addendum R wider search

* Research: `research/run_gbp2.py`, `research/reports/gbp_search.md` / `.json`; rules frozen first in
  `research/prereg_v4.md` Addendum R; new untouched test data `research/data/gbpusd_oanda_m5_utc.csv` (Oanda 1-minute
  → 5-minute, 2005 → 2020-05, `research/tools/oanda_merge.py`). 30 versions of fade scalps, band fades, two day trades,
  London-move, hour-drift and fixing-flow trades: none passed discovery, none of the chosen versions passed the
  2010–2020 holdout. Q's S1–S6 and S7 also lost on 2010–2020.
* `GBP_Signals.pine` v1.1: **D7 previous-day breakout day trade** (H4 trend, first close beyond the previous day's
  high / low 02:00–11:00 New York, stop = lowest low of 12 candles − 0.1 ATR, 3R, closed at 17:00 New York; practice,
  off by default; checked against the engine: 747 / 747 entries, 741 / 747 results, the 6 are early-closing Fridays in
  the data). **⚠ Warnings W1–W5** on every open practice trade (H1 trend turned, signal candle broken, strong candle
  against, no progress after 30 min / 1 h, gave back from +1R), each once per trade, with its tested chance of still
  reaching the target and how closing early compared with holding; optional alert. S1–S6 tooltips now include the
  2010–2020 result. Table 3 × 13.
* Offline checks pass; about 2,200 estimated tokens, main body 2,107 tokens.

## GBPUSD Map v1.0 and Signals v1.0 — new scripts; Addendum Q study

* `dist/essential/GBP_Map.pine` (GBPUSD 5-minute, context only): session colours and start labels in PHT (worked out
  from the date, so summer and winter are both right), Asian range box, previous day high / low, 2-hour high / low,
  00 / 50 round numbers, a break-watch label on the first London break of the Asian range or the previous day's
  high / low ("6 in 10 fail", updated to "→ fakeout" or "→ held 30 min" after 6 candles), optional alert (off), and a
  table: H1 trend (EMA 20 / 50 from the chart's candles), speed now (ATR, ER), this hour's usual range and how often
  a $5 / $10 move was possible (study numbers by New York hour), this hour so far, London vs Asia, lot in $ a pip.
* `dist/essential/GBP_Signals.pine` (GBPUSD 5-minute, practice only): S1 pullback, S2 rally, S3 breakout, S4 retest,
  S5 London breakout, S6 Asian-range fakeout, with the exact tested rules and the filters the gate rule adopted.
  All **off by default** (none passed). Grey marks with stop (≥ 3 pips), 1.5R target, risk in $ and %, exits by stop,
  target, 1-hour time stop or week end, a practice score, and a table of each setup's tested check-period result.
* Both: no `request.*` calls; Map about 2,900 and Signals about 1,900 estimated tokens. Offline checks pass (syntax
  parse, names, arguments, return types, shadowing, global assignment in functions, table indices); the Map's
  hourly numbers and the Signals table were checked against `research/reports/gbp_study.json`.
* Research: `research/run_gbp.py`, `research/reports/gbp_study.md` / `.json` (rules frozen in `research/prereg_v4.md`
  Addendum Q; 498,341 Twelve Data GBP/USD 5-minute candles, Mar 2020 → Dec 2026). No setup passed; the squeeze
  breakout warning failed; about 6 in 10 level breaks were fakeouts. The study's hourly table now gives PHT start
  times as summer / winter.

## SN1 Sniper v1.0-r1 — new script `dist/essential/XAU_SN1_Sniper.pine`

* The SN1 rulebook as one indicator: H1 trend → sweep of a confirmed swing point → close back over it → BOS → higher
  low → trigger on the 15m chart (SN-15; 5m labelled practice), entry window 18:00–08:00 New York, stop = sweep
  extreme − 0.25 ATR, target 3R, close at the gold day's last candle. Shorts are the mirror.
* Lots from the balance input (default $60, 1 %, $0.30 Razor cost); SKIP + grey paper trade when 0.01 lot risks
  more than that. Labels H4 / D1 / A+ / clean / EMA / pullback type; CHOP and Bollinger in the tooltip.
* Nine warnings during a trade (each once, with its tested "TP after this" %), live TP chance in the info table,
  optional conservative mode, sleep close, breakeven, news block and loss limits (the last three NOT TESTED).
* Built for TradingView Essential: one indicator slot (replaces one of the five), no `request.security` (H1 / H4 / D1
  built from the chart's candles), one alert for everything, ~16.6k of 100,256 compiled tokens (estimate), main
  body 1,575 tokens.
* Offline checks pass (syntax parse, names, arguments, return types, shadowing, global assignment in functions,
  table indices, members). `research/sn1_port_check.py`: a Python copy of the script's logic matches the engine's
  final model trade for trade (15m 102 / 102, 5m 308 / 308, Twelve Data Dec 2023 → Dec 2026).
* Rulebook §16 now says it is written and adds §16.6 (limits) and §16.7 (differences from the spec).

## Research — SP2 re-test and sniper rulebook SN1 (no script changes)

* `XAUUSD_sniper_rulebook_SN1.md`: rule IDs SN1-001 … SN1-149, results and "what failed" tables, the setup state
  machine with removal rules, risk sizing with SKIP (balance input, default $60, 1 %), Philippine session times, a Pine
  Script v6 specification for TradingView Essential, checklists.
* `research/xauval/sp2.py`, `research/run_sp2.py`, `research/report_sp2.py`, `research/reports/sp2_retest.md` /
  `.json`: Addenda O and P (frozen before the runs), 706 result rows on Kaggle XAUUSD 2004 → Jan 2026 (15m, 5m, 1m)
  and Twelve Data to 4 Dec 2026.

## Sessions v4.0-r4 — moves table in pieces that do not overlap

* Moves table now splits the gold day into pieces that do not overlap (Philippine time, November – March):
  PRE-ASIA 07:00–08:00 · ASIA ALONE 08:00–16:00 · ASIA/LDN 16:00–17:00 · LONDON ALONE 17:00–21:00 · LDN/NY
  21:00–01:00 · NY ALONE 01:00–06:00 (London / New York one hour earlier in their summer; computed from the three
  session inputs). Each piece's move = its last close − the close just before it began (the day's first bar uses its
  own open), so a row adds up to DAY ± exactly. Checked against Twelve Data 30 Nov – 4 Dec 2026: piece times as
  above, every row's sum equals the day's change.
* New input "Moves table: add the hour before Tokyo opens" (on). The overlap switches now apply to the prices table
  only. The prices table is unchanged (full sessions).
* Offline checks pass (syntax parse, names, arguments, return types, shadowing, global assignment in functions, table
  indices, ~38k of 100k estimated tokens).

## Sessions v4.0-r3 — moves table, Asia / London overlap, day open and close

* New **Moves** table: each session's move in dollars (close − open, e.g. +59.30 / −30.10; green up, red down; the
  tooltip shows open → close, high and low), the gold day's open, close and change, and a "Week" row with each
  session's total move and the week's open, latest close and change.
* **Asia / London overlap** added as its own session (Tokyo and London both open: 16:00–17:00 Philippine time, 15:00–17:00
  in the British summer), next to the London / New York overlap (21:00–01:00).
* **Each day's open and close** (gold day 18:00 → 17:00 New York = 07:00 → 06:00 Philippine time in winter) in both tables.
* Sessions are listed in time order: Asia, Asia / London, London, London / New York, New York.
* New inputs: Show (both tables / prices only / moves only), Asia / London overlap on or off, day open / close on or off,
  "Open / Close only" columns for a narrow prices table, and a position for each table.
* London includes its overlap hours, so the session moves do not add up to the day's change.
* Display only; no signals or alerts. Offline checks pass (syntax parse, names, arguments, return types, shadowing,
  global assignment in functions, table indices, ~37k of 100k estimated tokens). Other scripts unchanged.

## v4.0-r15 — Addendum N (Kaggle 2010–2023): text-only warning; no rule changed

* Data: Kaggle `novandraanugrah/xauusd-gold-price-historical-data-2004-2024` v11 via `kagglehub` (XAUUSD M1 / M5 with
  broker tick volume, 2004-06 → 2026-01-30; server time = New York + 7 h). `research/tools/kaggle_merge.py`;
  `research/data/README.md` documents the time zone, volume and gaps.
* Research: prereg_v4.md Addendum N (19 rows, frozen and pushed before testing), `research/xauval/families_kaggle.py`,
  `research/run_backtest_kaggle.py`, `research/reports/backtest_kaggle.md/json`. `evaluate()` gained `split` and
  `near_days`; `placebo()` can draw its days within ±60 gold days of the trade. Dev 2010–2016, holdout 2017–2023.
* Results: all 19 RESEARCH. Default system 8,826 trades, 36% won, −0.101 R net (gross +0.023), −$0.28 a trade at 0.01
  lot, negative in all 14 years; median stop $2.26. Setups alone −0.09 to −0.10. 14 tick-volume rows all negative in
  both halves (high-volume breakout −0.175, t −2.50 vs placebo). Feed check 2023-12-12 → 2025-09-12: Twelve Data
  1,200 trades −0.045 R, Kaggle 1,199 trades −0.059 R, 739 identical.
* Scalper: build r15; Mode tooltip and header carry the 2010–2023 result (frozen rule: N_SYS net ≤ 0). No logic or
  default change. Offline checks pass; estimated size unchanged (26.8k inlined tokens).

## v4.0-r14 — news blackout input (off); Addendum M (news times, intraday momentum)

* Scalper: inputs "News blackout" (nwOn, off) and "News times, Philippine time" (nwTx). f_news() → inNews: the
  candle opens from 30 minutes before to 60 minutes after a typed time (PHT clock, every day). f_openX skips such a
  setup through f_skip, which now takes a reason string (news time, or stop over the max risk). Estimated size
  26.8k inlined tokens.
* Research: `research/tools/news_calendar.py` (FRED 2025–26 with times, ALFRED 2023–24 dates at 08:30 New York, FOMC
  14:00 New York from the Federal Reserve), prereg_v4.md Addendum M (7 rows), `research/xauval/families_news.py`,
  `run_backtest_liq news`, `research/reports/backtest_news.md`. All RESEARCH. Signals near news: 27, +0.081 R vs
  −0.018 R for the rest → the blackout ships off by the frozen rule. News momentum +0.049 R (195 trades) fails the
  stress spread and the placebo; intraday momentum −0.11 to −0.12 R.

## Research after v4.0-r13 — volume (Addendum L); no Pine change

* Data: GLD 5-minute (58,506 bars) and 1-minute (289,444 bars) regular-hours bars with exchange volume, Twelve Data,
  Dec 2023 → Dec 2026 (`research/tools/gld_merge.py`, `research/data/README.md`). Dukascopy refused the download (HTTP
  429 on every request).
* prereg_v4.md Addendum L (15 rows: bait reversal × volume / delta, climax, absorption, delta at a sweep, breakout ×
  volume, previous-session value area, Scalper defaults × volume), `research/xauval/families_vol.py`,
  `run_backtest_liq vol`, `research/reports/backtest_vol.md`. All 15 RESEARCH; none beats the placebo at t ≥ 2. By the
  frozen rule nothing is added to the Scalper.

## v4.0-r13 — Scalper: r11 defaults again; Bait reversal setup (off); tick volume on signals

* Defaults back to r11: "Skip signals whose stop is bigger than my max risk" off, "Take profit in $" 0 (2 × risk).
* New setup 9, Bait reversal (onBT, off): dip to / past the lowest low of candles 3–48 back (ll46) under the M5 20 EMA,
  then a bullish engulfing or hammer closing back above it → entry at the close via f_openL, stop under the dip low,
  2R, 240 minutes; mirror for sells. Arrays SN / SW / SU / LX / FN / FS / FT / FM grown to 10.
* Every signal box shows the candle's tick volume against its 20-candle average (vr). Estimated size 27.0k inlined
  tokens.
* Research: prereg_v4.md Addendum K (research/xauval/families_rev.py, `run_backtest_liq rev`,
  reports/backtest_rev.md): 4 rows, all RESEARCH; K_RV_H1 4,537 trades, 31% won, −0.110R → ships off by the frozen
  rule.

## v4.0-r12 — Scalper: big-stop setups become a "skipped" note; $5 target

* "Skip signals whose stop is bigger than my max risk" defaults to ON and no longer hides silently: f_skip draws a
  small grey note, sends an alert marked SKIPPED and fills a "Last skipped" panel line; the confirmation row warns in
  advance. New input "Take profit in $ at your lot" (default 5; 0 = 2 × risk) for the one-target plan. Label test
  records for this configuration. Estimated size 25.9k inlined tokens.
* Research: prereg_v4.md Addendum J (families_mtf.combo: bases / cap / tp_usd / fixed; families_small;
  `run_backtest_liq small`; reports/backtest_small.md): 8 rows, all RESEARCH; r12 default J_R10_CAP_T5 1,302 trades,
  38% won, −0.048R (−$0.17 a trade at 0.01 lot).

## v4.0-r11 — Scalper: stop-hunt zones and warnings; liquidity limit entries tested

* New Stop-hunt zones (inputs: show, warn distance in M5 ATRs, alerts): previous gold-day low / high (to 16:30 New
  York), Asian range 20:00–00:00 New York (00:00–16:30), equal M15 lows / highs within 0.10 × ATR14(H1) (8 hours).
  Dashed line + band to the median spike depth; tooltip with the tested records and spike sizes; ⚠ top-row warning
  within 1 × ATR; ⚡ mark when traded through, updated by a close back inside within 15 minutes; panel row 5. Display
  and alerts only: no signal logic changed. Estimated size 24.1k inlined tokens.
* Research: prereg_v4.md Addendum H (research/xauval/families_liq.py, run_backtest_liq.py, reports/backtest_liq.md):
  limit orders 0.25 ATR past the pool, 12 rows, all RESEARCH, −0.18R to −0.51R, worse than the placebo.
  Addendum I (`run_backtest_liq reclaim`, reports/backtest_reclaim.md): market entry after a close back inside, 6 rows,
  all RESEARCH, best I_AS +0.007R. Descriptive spike sizes: run_liq_overshoot.py, reports/liq_overshoot.md.

## v4.0-r10 — Scalper: H1-only trend mode (default), the user's documents tested

* New Mode "Intraday fast: trade with the H1 trend" (MD 3, default): tA = tB = H1; 2R, 240 minutes as Intraday.
  Panel row "H1 ▲ → BUY signals only"; "NO SIGNAL: the H1 trend is flat". Test records per setup for this mode.
* Research: prereg_v4.md Addendum G, research/xauval/families_zone.py, run_backtest_g.py, reports/backtest_g.md —
  zone chains (SET-OB, SD-C, Smart Risk A/B/C with MSS / IFVG), 4HR, 3LS, 9MA, H1-only filter; 13 rows, all
  RESEARCH. G_R10 (r10 defaults): signal on 99% of gold days (r8: 80%, gaps up to 4 days), +$0.18 a trade.
* No signal logic changed apart from the trend filter. Estimated size 20.1k inlined tokens.

## v4.0-r9 — Scalper: GET READY only with the trend and an affordable stop

* Fix: the panel showed "⚠ GET READY TO SELL" while the H1 / H4 trends disagreed (the chart mark was already
  guarded). New f_dOk / f_swOk / f_swStop / f_swTx: GET READY (panel and chart) needs the trend to allow that side and
  the stop-hunt's stop (trigger level to the spike + $0.40 + spread, min $1.50) to fit the max risk; otherwise the
  status line says why. NOW row: "NO SIGNAL: the trends disagree"; setup lines "paused: the trends disagree".
* Display only: signal logic, stops and targets unchanged. Estimated size 20.0k inlined tokens.

## v4.0-r8 — Scalper: multi-timeframe trend filter and confirmation candle

* Mode input (Intraday H1 + H4 / Scalping M15 + H1 / off) blocks every signal and GET READY mark against the trend;
  Intraday holds 4 hours with a 2R target. Confirmation candle input (default on). Panel row with both trends.
* Research: prereg_v4.md Addendum E, research/xauval/families_mtf.py, run_backtest_mtf.py, reports/backtest_mtf.md
  (16 rows, all RESEARCH; best E_BRK_I_C +0.03R).
* Defaults: Breakout, Trend dip, Stop-hunt on; Peak, Snap-back off; one target; daily loss stop 1–10 (no 0).
* Entries go through one call site (f_flush / f_confirm): estimated size 18.6k tokens (was 44k).
* Research (no script change): prereg_v4.md Addendum F, families_mtf.combo, run_backtest_combo.py,
  reports/backtest_combo.md — the r8 defaults as one system: F_R8 −0.012R / +$0.20 a trade at 0.01 lot, RESEARCH;
  without the daily stop +0.015R / +$0.38, RESEARCH (fails stress only). Trades with stops ≤ $4.78 lost.

## v4.0-r7 — Scalper: Peak entries, TP1 / TP2, TAKE PROFIT NOW, daily loss stop

* New Peak setup (prereg_v4.md Addendum D, D2 PEAK_ENGULF; research/xauval/families_peak.py,
  run_backtest_peak.py, reports/backtest_peak.md). All peak and management variants RESEARCH.
* Exit plan input: two targets + take profit now (default), two targets, one target; TP1 mark and alert with the stop
  moved to the entry; 💰 TAKE PROFIT NOW mark and alert; live open profit and give-back warning in the panel.
* Daily loss stop (default 2 losing trades per gold day); lot input drives every $ figure; Snap-back off by default.

## v4.0-r6 — Scalper: plain BUY / SELL signals, M1 or M5

* Big ▲ BUY / ▼ SELL marker on the closed candle plus a box with entry, one plain-language reason, stop loss, take
  profit, risk / win in $ and ✓ / ✗; the marker keeps the result when the trade ends (last 30).
* Panel top row: trade open / GET READY / NO SIGNAL: WAIT. Plain setup names. Results on the chart in $.
* New input "One trade at a time" (default on). Runs on M1 or M5 (M1 untested, flagged). Rules unchanged.

## v4.0-r5 — Scalper: entry signals in every session, no H4 / H1 gate

* **New XAU v4 Scalper** (dist/essential/XAU_SMC_v4_Scalper.pine), the fifth indicator: BUY / SELL entries on closed
  M5 candles with entry, stop, target, risk in $ (✓ / ✗ against the account's max risk) and each setup's test record
  in the label and tooltip; SWEEP watch marks; one alert stream for watch, entry and exit; panel with what each setup
  is waiting for, results on the loaded chart and the last signal in PHT.
* Eight setups (prereg_v4.md Addendum C, frozen before the run; research/xauval/families_scalp3.py and
  run_backtest_scalp_all.py; reports/backtest_scalp_all.md): SWEEP, BB-FADE (on), PULL, RALLY, RETEST, FVG (off),
  plus 3LS and 4HR from the strategy review document (off). All lose after a $0.30 spread; none is called validated.
* Signals, Map, Sessions and Volume & Zones unchanged.

## v4.0-r4 — scalp practice setups; screenshot fixes

* **Scalping families** (prereg_v4.md Addendum B, frozen before the run; reports/backtest_scalp.md): SC_PULL (trend
  pullback to EMA20), SC_RALLY (momentum close through the last M5 swing), SC_RETEST (break and retest). All three
  lose after a $0.30 spread; SC_PULL beats random entries (t 2.02, +0.04R before costs, break-even spread ≈ $0.13).
* **Volume & Zones r4:** the three scalps as practice setups (SC-PULL on by default), with the 1.5R target and the
  60-minute time exit; panel default Top center (r3's top left sat under TradingView's indicator names), text wraps,
  new *Scalp setups now* row; Speed uses a per-hour slow average and shows its progress (r3 stayed on "learning");
  Coach row carries the setup's time in PHT; a family's next trade never starts on the candle its last one ended.
* **Signals:** the summary bar shows "PRACTICE · none yet" (Practice mode) or "NOT VALIDATED" instead of
  "TESTING", with a tooltip. Script titles carry the real build (they still said v4.0-r1). Size estimate 39,554.

## v4.0-r3 — Signals under the size limit, volume-profile practice setups, backtest corrections

* **Signals** failed to compile in r2 with CE10117 (more than 100,256 tokens). r3 moves NY60, the Speed row and the
  Account row out, and removes the debug table, the compact-panel branch, the regime arrays and the NY60 statistics:
  size estimate 39,542 (r1, which compiled: 40,734). SWEEP numbers updated to the corrected backtest (−0.13R).
* **Backtest corrections** (research/reports/corrections_r3.md): three clock bugs (minute unit; exit times compared
  without the 18:00 gold-day start; the 16:55 day end also flagged 18:00–23:59). Each has a regression test. NY60's r2
  "CANDIDATE" came from bug 2 and is withdrawn (fixed: +0.03R, t 1.08 vs random). The Asian range breakout now passes
  every check but needs a ~$30 stop (0% of trades fit $159 at 3%), so it is not put on the chart.
* **Volume-profile backtest** (prereg_v4.md Addendum A, reports/backtest_vp.md): VP-BRK passed (fragile — see
  reports/vp_brk_robustness.md); VP-80, VP-REV and Data Trader's video POC rule failed.
* **Volume & Zones r3:** profile from time at price by default (as tested); four practice setups (VP-BRK, VP-80,
  VP-POC, VP-REV) with entry / stop / target, trade tracking on closed candles, deletion when the trade ends, result
  tags, plain-words explanations and the backtest record on every label; Speed, Account, Today, On-this-chart and
  Coach rows in a panel with a position setting; optional `[PRACTICE]` alerts; H1 / H4 trend read from closed candles.
* Map: build tag only. Sessions: unchanged (v4.0-r2).

## v4.0-r2 — Practice mode, explanations, NY60, speed meter

* Why signals stayed in "TESTING": the backtest (research/reports/backtest_results.md) found no validated family;
  SWEEP lost slightly more than random entries. Default display mode is now **Practice**: every setup drawn in
  amber, clearly labelled with its measured backtest, explained in plain English (hover), deleted when it ends.
  Research / log-all is replaced by Practice; optional `[PRACTICE]` alerts.
* Coach text on every setup (why, entry, stop, target, cancel-if, risk at $159, honest check) and a Coach row.
* New family NY60 (New York 60-minute range breakout, CANDIDATE — withdrawn in r3, the result came from a backtest bug): pending stop orders drawn at 09:20 New York,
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
