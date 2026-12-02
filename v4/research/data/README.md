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
