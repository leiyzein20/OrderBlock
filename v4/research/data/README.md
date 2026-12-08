# Research data

## xauusd_m5_utc.csv

XAU/USD spot gold, 5-minute OHLC bars, in UTC. The file is not committed
(`v4/research/data/*.csv` is in the repo `.gitignore`). Rebuild it with
`v4/research/tools/td_merge.py`.

- **Source:** Twelve Data `time_series`, symbol `XAU/USD`, interval `5min`,
  fetched through the Twelve Data MCP connector on 2026-12-02. The data came in
  67 overlapping requests of 5000 bars each (`outputsize=5000`), with
  `end_date` = 2026-12-02, then 2026-11-16, and back 16 days per request to
  2024-01-11. The feed has no volume.
- **Coverage:** 2023-12-12T21:05Z to 2026-12-01T13:00Z (the 00:00 Sydney bar
  of 2026-12-02). There are 210,223 bars across 769 New York session dates.
- **Columns:** `time_utc` (ISO 8601, bar open time, e.g.
  `2026-12-01T13:05:00Z`), `open`, `high`, `low`, `close`. The prices are the
  provider's strings, unchanged.

### Processing (`td_merge.py`)

1. **Time zone:** Twelve Data returns this symbol's timestamps as
   Australia/Sydney wall-clock time. They are converted to UTC with `zoneinfo`,
   which handles AEDT/AEST changes. The one ambiguous hour, when Sydney daylight
   saving ends, is resolved by row order and always falls on a weekend. Checks:
   from 2023-12 to 2025-04 the feed's daily gap lands at exactly 17:00-17:55
   New York time, and in the later 24/7 feed, trading resumes at 18:00 New York
   time.
2. **Merging:** overlapping chunks are merged on the UTC timestamp. 85,021
   duplicate rows were removed, and all of them had identical values. The rows
   are sorted ascending.
3. **Closed-hours filter:** judged in America/New_York time, so US daylight
   saving is handled. Bars are dropped:
   - from Friday 17:00 to Sunday 18:00 (the weekend),
   - in the daily 17:00-17:59 break.
   The timestamp is the bar open, so the 16:55 bar is kept and the 17:00 bar is
   dropped. Exchange holidays are **not** filtered (see below).

### Known feed artefacts (not corrected)

- **2025-04-14 06:05 to 2025-04-17 00:00 New York time:** about 2.6 sessions
  are missing at the provider. A direct request for that range returns no bars
  either. The price precision changes across this gap, which suggests a change
  of upstream source.
- **Before the gap:** the feed has no bars in closed hours. Some Fridays close
  early (14:55 ET in Dec 2023 to Feb 2024), and some Sundays open late (19:00 ET
  in Apr to Jun 2024).
- **After the gap:** the feed prints bars around the clock, including quiet
  filler bars in closed hours, which the filter removes. On full-day holidays
  (2025-12-25, 2026-01-01 and Good Friday 2026-04-03) the filler bars survive
  the filter as complete, very quiet sessions.
- **Holidays before the gap:** 2023-12-25, 2024-01-01, Good Friday 2024-03-29,
  2024-12-25 and 2025-01-01 have no bars at all. US holiday early closes show
  up as missing bars from 14:30 to 18:00 ET. Good Friday 2025-04-18 has 17
  mostly flat bars.

### Rebuild

```
python3 v4/research/tools/td_merge.py @chunks.txt      # one JSON dump path per line
python3 v4/research/tools/td_merge.py path/to/mcp-Twelve_Data-get_time_series-*.txt
```

The inputs are the JSON dumps (`{"result": "<csv>"}`) that the harness saved
for the large `get_time_series` responses. Use only the XAU/USD 5min dumps; the
script rejects rows whose timestamps are not on 5-minute marks.

## gld_m5_utc.csv and gld_m1_utc.csv (volume, Addendum L)

GLD (SPDR Gold Shares ETF) 5-minute and 1-minute bars **with exchange volume**, regular US hours only (bar opens
09:30–15:55 New York), in UTC. Not committed (`*.csv` is ignored). Rebuild with `tools/gld_merge.py`.

- **Why GLD:** the XAU/USD feed has no volume, and a CFD broker's XAUUSD volume (IC Markets on TradingView) is tick
  volume: the number of price changes, not contracts. GLD holds physical gold and trades on a US exchange with real,
  reported share volume. Its 5-minute moves track XAU/USD closely (return correlation 0.87 at the same time stamp,
  0.06 and 0.00 one bar either side), and XAU/USD has been 10.79–10.92 × the GLD price (1st–99th percentile).
- **Source:** Twelve Data `time_series`, symbol `GLD`, `interval` 5min (13 requests of 85 calendar days,
  2023-12-01 → 2026-12-03, 58,506 bars, 754 sessions, 78 bars a full session) and 1min (16-calendar-day requests,
  2023-12-12 → 2026-12-03). Fetched through the Twelve Data MCP connector on 2026-12-03 / 04 (Philippine time).
  Timestamps are New York wall-clock time and are converted to UTC with `zoneinfo`.
- **Limit:** GLD trades only 09:30–16:00 New York (22:30–05:00 Philippine time; 21:30–04:00 during US daylight
  saving). Outside those hours there is no volume in these files. Half-day sessions (24 Dec, the day after
  Thanksgiving) have fewer bars.
- **Columns:** `time_utc,open,high,low,close,volume` (GLD prices, not gold prices).

Dukascopy (`datafeed.dukascopy.com`) was tried first for 24-hour XAUUSD tick volume. Its tick files decode fine
(about 25,000 ticks an hour on 3 Dec 2026), but the service answered "429 Too Many Requests" to every request from
this cloud machine, even one request a second, so 3 years (about 17,000 hourly files) could not be downloaded.

## news_utc.csv (US news calendar, Addendum M)

`time_utc,event` for the US jobs report (NFP), CPI, PPI, GDP, PCE / personal income, retail sales and FOMC
statements. Not committed; rebuild with `tools/news_calendar.py` (one request a second, curl defaults).

- 2025–2026: FRED release calendar (`fred.stlouisfed.org/releases/calendar?rid=…&y=…`), date and time as shown
  there in US Central time, converted to UTC. It reflects the 2025 shutdown delays (no October 2025 jobs report;
  November 20 and December 16 instead).
- 2023–2024: ALFRED release dates (`alfred.stlouisfed.org/release/downloaddates?rid=…&ff=txt`), dates only, stamped
  08:30 New York. ALFRED and FRED list the same 2025 dates for all six reports (no extra or missing day). ALFRED's
  2024 jobs-report list has two extra dates (2024-01-10, 2024-08-21), kept as listed.
- FOMC: www.federalreserve.gov/monetarypolicy/fomccalendars.htm, the last day of each scheduled meeting at 14:00
  New York (2021–2027).
- In the gold data's range (2023-12-12 → 2026-12-01): 223 events at distinct minutes, 220 with a gold candle
  (no candle on 2024-03-29 and 2026-04-03, Good Fridays, and 2025-04-16).

## kaggle_m5_utc.csv, kaggle_m1_utc.csv, kaggle_m5_recent_utc.csv (older years + tick volume, Addendum N)

XAUUSD 5-minute and 1-minute candles with broker tick volume, from the Kaggle dataset
[novandraanugrah/xauusd-gold-price-historical-data-2004-2024](https://www.kaggle.com/datasets/novandraanugrah/xauusd-gold-price-historical-data-2004-2024)
(version 11, 2004-06-11 → 2026-01-30), downloaded on 2026-12-03 with Kaggle's own library (`pip install kagglehub`;
`kagglehub.dataset_download("novandraanugrah/xauusd-gold-price-historical-data-2004-2024")`, no login needed). The
plain web pages and `curl` got an empty "404" from Kaggle on this cloud machine; the library uses `api.kaggle.com`
and `storage.googleapis.com`. Not committed; rebuild with `tools/kaggle_merge.py`:

```
python3 tools/kaggle_merge.py --start 2009-11-01 --end 2023-12-12 -o data/kaggle_m5_utc.csv XAU_5m_data.csv
python3 tools/kaggle_merge.py --start 2009-11-01 --end 2023-12-12 -o data/kaggle_m1_utc.csv XAU_1m_data.csv
python3 tools/kaggle_merge.py --start 2023-11-01 --end 2025-09-13 -o data/kaggle_m5_recent_utc.csv XAU_5m_data.csv
```

- **Time zone:** the dataset's times are broker server time = New York time + 7 hours all year (UTC+2 in the
  northern winter, UTC+3 in summer). Found by shifting the closes against the Twelve Data XAU/USD M5 history: the
  best shift is 2 h in Jan 2024 and Jan 2025 and 3 h in Jul 2024 and Jul 2025, with a median close gap of $0.09–0.12
  (Kaggle about $0.10 lower: probably bid prices) before April 2025 and $0.53 after Twelve Data's source change.
- **Volume:** broker tick volume (number of price changes), not traded contracts. The dataset does not name the
  broker. Its level changes over the years (median per 5-minute candle: 155 in 2010, 412 in 2013, 154 in 2019,
  370 in 2024) and jumps about 8× after the October 2025 gap (2,844 in Oct 2025 vs 349 in Sep 2025), so tests use
  relative volume and stop before that.
- **Coverage:** 1-minute and 5-minute files both from 2004-06-11; thin before 2008 (26 % flat 5-minute candles in
  2004–2005, under 1 % from 2008); about 270 of 276 possible 5-minute candles per gold day from 2010.
  Missing: 2025-09-15 → 2025-10-14 and 2026-01-14 → 2026-01-21, besides holidays.
- **Conversion:** the same closed-hours filter as `td_merge.py` (Friday 17:00 → Sunday 18:00 and 17:00–17:59 New
  York). `kaggle_m5_utc.csv`: 974,260 candles, 2009-11-01 → 2023-12-11. `kaggle_m1_utc.csv`: 4,854,012 candles,
  same range. `kaggle_m5_recent_utc.csv`: 131,674 candles, 2023-11-01 → 2025-09-12, used only to compare the two
  feeds over the same dates.

## kaggle_full_m15_utc.csv, kaggle_full_m5_utc.csv, kaggle_full_m1_utc.csv (Addenda O and P, SP2 re-test)

The same Kaggle dataset (version 11), re-downloaded on 2026-12-07 with `kagglehub`, over its whole range, 15-minute
file included. Same time-zone shift and closed-hours filter as above. Not committed; rebuild with:

```
python3 tools/kaggle_merge.py --start 2004-06-01 --end 2026-02-01 -o data/kaggle_full_m15_utc.csv XAU_15m_data.csv
python3 tools/kaggle_merge.py --start 2004-06-01 --end 2026-02-01 -o data/kaggle_full_m5_utc.csv XAU_5m_data.csv
python3 tools/kaggle_merge.py --start 2004-06-01 --end 2026-02-01 -o data/kaggle_full_m1_utc.csv XAU_1m_data.csv
```

493,881 / 1,442,422 / 6,784,493 candles, 2004-06-11 → 2026-01-30. Used by `run_sp2.py`
(`reports/sp2_retest.md`). Thin data before 2008 (shown, never used for a decision).

## xauusd_m5_utc_latest.csv (session statistics; SP2 re-test on the months after the Kaggle data ends)

`xauusd_m5_utc.csv` plus the Twelve Data XAU/USD 5-minute bars from 2026-11-26 to 2026-12-04 17:25 UTC (one
`time_series` request on 2026-12-04, converted with `td_merge.py`; the 1,105 overlapping bars were identical). Used
only by `tools/session_stats.py` (`reports/session_stats.md`) and to replay the Scalper on 30 Nov – 4 Dec 2026; the
pre-registered tests before Addendum O keep using `xauusd_m5_utc.csv`. Addenda O and P use it for "TD-new"
(2026-02-02 → 2026-12-04, after the Kaggle data ends) and a feed check (2023-12-12 → 2026-01-30). Not committed.

## gbpusd_m5_utc.csv (Addendum Q, GBPUSD study)

Twelve Data GBP/USD 5-minute candles (their forex feed; no volume; the feed does not state bid, ask or mid), fetched on 2026-12-08
with the `time_series` request in windows of 15–23 days (5,000 rows at most per request, newest first). Timestamps
come in the account's time zone, Australia/Sydney, and are converted to UTC (DST aware; the 1-hour daylight-saving
overlap / gap is dropped). Recent years carry thin weekend quotes; they are cut as a retail broker shows the week:
Friday 17:00 New York to Sunday 17:00 New York. Windows that came back capped at 5,000 rows (nine in 2026, because of
the weekend quotes) were re-fetched from their start date and merged; duplicates are dropped. Not committed; rebuild
with:

```
python3 research/tools/fx_td_merge.py -o research/data/gbpusd_m5_utc.csv <the saved time_series dumps>
```

498,341 candles, 2020-03-18 15:05 → 2026-12-08 10:40 UTC; about 73,700 candles per full year (2021–2025), i.e.
about 98–99 % of a 24 × 5 week. Gaps longer than 30 minutes: Christmas / New Year each year; from March 2024 the
feed reopens on Sunday at 18:00–19:00 New York instead of 17:00 (rollover hours, never traded in the study); besides
those, 50 holes: 35 of 35 minutes to 2 hours, 9 of 2–6 hours (largest 4 h 40 m, 2021-04-15 05:00 UTC) and 6 holiday
closures of more than 6 hours (Christmas and New Year 2023–2026). Used only by `run_gbp.py` (`reports/gbp_study.md`).

## gbpusd_oanda_m5_utc.csv (Addendum R, the untouched 2010–2020 test period)

Oanda GBP/USD 1-minute candles (open, high, low, close, tick count) from the public repository
[FutureSharks/financial-data](https://github.com/FutureSharks/financial-data) (`pyfinancialdata/data/currencies/oanda/
GBP_USD/<year>/oanda-GBP_USD-<year>-<month>.csv`, 185 monthly files, 2005-01 → 2020-05-14), fetched on 2026-12-08 with
a sparse `git clone` of that folder (Hugging Face and Dukascopy could not be reached from this machine; Twelve Data's
GBP/USD 5-minute history starts on 2020-03-19). Timestamps are UTC (the week opens Sunday 22:00 UTC in the northern
winter = 17:00 New York). The repository does not say whether the prices are bid or mid. Not committed; rebuild with:

```
git clone --depth 1 --filter=blob:none --sparse https://github.com/FutureSharks/financial-data.git repo
git -C repo sparse-checkout set pyfinancialdata/data/currencies/oanda/GBP_USD
python3 research/tools/oanda_merge.py --start 2005-01-01 --end 2020-05-15 -o research/data/gbpusd_oanda_m5_utc.csv \
    repo/pyfinancialdata/data/currencies/oanda/GBP_USD
```

5,458,319 one-minute rows → 1,143,430 five-minute candles (weekend Friday 17:00 → Sunday 17:00 New York removed),
2005-01-02 22:00 → 2020-05-14 07:55 UTC; 73,800–74,900 candles per full year (about 99.6 % of a 24 × 5 week);
52 weekday gaps longer than 30 minutes, 23 longer than 4 hours (holidays).

Checked against Twelve Data where both exist (2020-03-18 → 2020-05-14, 11,645 candles at the same timestamps): same
clock (5-minute return correlation 0.84 at lag 0, 0.13 / −0.02 at lags ±1); opens agree (median difference 0.0 pip);
Oanda's 5-minute highs are higher and lows lower (median +0.5 / −0.7 pip; median candle range 6.8 vs 5.0 pips in those
crash weeks), so tight stops are hit somewhat more often on Oanda prices. Typical ranges by year are similar to the
Twelve Data years: median 5-minute range 3.3–5.6 pips in 2012–2019 (2.9–5.0 in 2021–2026), median daily range
80–128 pips (72–113). These range checks are the only statistics computed on the Oanda data before Addendum R was
frozen; no setup, warning or time-of-day result was looked at.

## gbpusd_oanda_m1_utc.csv (Addendum S, 1-minute timeframe)

The same Oanda files kept as 1-minute candles (weekend removed the same way):

```
python3 research/tools/oanda_merge.py --minutes 1 --start 2009-06-01 --end 2020-05-15 \
    -o research/data/gbpusd_oanda_m1_utc.csv repo/pyfinancialdata/data/currencies/oanda/GBP_USD
```
