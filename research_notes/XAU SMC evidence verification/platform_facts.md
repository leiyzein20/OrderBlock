# TradingView platform and Pine Script v6 facts for a multi-script XAU indicator system (Basic plan aware)

All official pages below were accessed on 2026-12-01 (raw HTML downloaded and searched, so quotes are verbatim). Status labels: CONFIRMED, REFUTED, STILL VERIFY. "Secondary" marks a non-TradingView source.

Method notes for the report writer:
- The pricing page comparison table shows ticks and crosses as icons. I read the cell state from the page HTML (`checkIcon` / `crossIcon`) and from the page's embedded plan JSON. The JSON uses internal plan keys: `free` = Basic, `pro` = Essential, `pro_realtime` = Plus, `pro_premium` = Premium, `pro_expert` = Expert (professional plan, not shown in the 5-column table), `pro_premium_expert` = Ultimate. I matched these keys to the visible table columns by their values.
- The Pine v6 Reference Manual (https://www.tradingview.com/pine-script-reference/v6/) is a JavaScript-rendered page. Neither curl nor WebFetch could get its content, and its script bundles on static.tradingview.com were blocked by the session proxy (HTTP 403). No quote below comes from the Reference Manual. Facts that only the Reference Manual would settle are marked STILL VERIFY.
- The pricing page was showing a "Cyber Monday" sale banner when it was read. The plan limits in it may differ by region or account.

## P1 — Alerts on the Basic (free) plan, including "Any alert() function call" alerts; per-plan alert counts; 2025–2026 changes

### Takeaway
REFUTED for Basic. The current pricing page gives Basic 3 active price alerts and **no technical alerts**. Any alert on an indicator, strategy or Pine script, including "Any alert() function call", is a technical alert. So a Basic user cannot run script alerts at all. The paid plans have separate price and technical alert pools: Essential 20 + 20, Plus 100 + 100, Premium 400 + 400, Expert 600 + 600, Ultimate 1,000 + 1,000. This is a change from mid-2023, when Basic had 5 price alerts and 1 technical alert. I found no official date for the change.

### Cited Findings
- CONFIRMED (counts, from the pricing page compare table). The "Active price alerts" row reads `3 | 20 | 100 | 400 | 1,000` (Basic, Essential, Plus, Premium, Ultimate). The "Active technical alerts" row reads `✗ | 20 | 100 | 400 | 1,000`, with the Basic cell rendered as `crossIcon`. — [TradingView Pricing](https://www.tradingview.com/pricing/), accessed 2026-12-01
- CONFIRMED (embedded plan JSON on the same page). `"id":"active_technical_alerts","title":"Active technical alerts","hint":"Receive notifications when your indicators, strategies, drawings, or chart patterns match your conditions. Alerts keep watching the market for you 24/7." … "free":{"available":false},"pro":{"available":true,"value":20},"pro_realtime":{…"value":100},"pro_premium":{…"value":400},"pro_expert":{…"value":600},"pro_premium_expert":{…"value":1000}`. The price alerts row is `"free":{"available":true,"value":3}`, then 20 / 100 / 400 / 600 (Expert) / 1000. — [TradingView Pricing](https://www.tradingview.com/pricing/)
- CONFIRMED (other Basic alert limits on the pricing page). "Webhook notifications" is ✗ on Basic and ✓ on Essential and above. "Multi-condition alerts" is ✗ on Basic and Essential and ✓ on Plus and above. "Second-based alerts" is Plus and above. "Alert duration" is `1 month | 2 months | 2 months | ∞ | ∞`. "Active watchlist alerts" is `✗ | ✗ | ✗ | 2 | 15`, with Expert at 10 in the JSON. — [TradingView Pricing](https://www.tradingview.com/pricing/)
- CONFIRMED (script alerts count as technical alerts). "An alert is considered Technical if any of the following conditions are met: the alert uses an overlay symbol, indicator, drawing or strategy …" and "Each type has a separate limit on the number of active alerts". — [Help Center: Alerts separation by type](https://www.tradingview.com/support/solutions/43000696403-alerts-separation-by-type/)
- CONFIRMED. "An alert is considered technical when it is set for an indicator, drawing, or strategy." and "For the alert() function, unlike other types of alerts, the triggering frequency and the message sent are controlled by the alert() function calls in the script, not through the Create alert dialog." — [Help Center: Getting started with technical alerts](https://www.tradingview.com/support/solutions/43000763315-getting-started-with-technical-alerts/)
- CONFIRMED (the UI option name). "To create an alert()-based alert for an indicator: Select the script in the Condition field of the Create alert dialog. Choose Any alert() function call (this is typically the first option)." — [Help Center: Alerts on alert() function](https://www.tradingview.com/support/solutions/43000597494-alerts-on-alert-function/)
- CONFIRMED (Premium and Ultimate totals). "Premium Plan: 800 active alerts (400 price alerts + 400 technical alerts). Ultimate Plan: 2000 active alerts (1000 price alerts + 1000 technical alerts)." — [Help Center: How to get more active alerts per subscription](https://www.tradingview.com/support/solutions/43000690941-how-to-get-more-active-alerts-per-subscription/)
- CONFIRMED (historical state, for the change history). The 13 Mar 2023 post says "we decided to split the alert limits into price and technical categories" and "As of June 2023, we have increased the number of active alerts for the Basic plan even further: now 6 alerts are available for this plan in total, with 5 price alerts and 1 technical alert." — [TradingView Blog: It's doubled now: more alerts for each plan!](https://www.tradingview.com/blog/en/more-alerts-for-each-plan-31701/)
- CONFIRMED. "The maximum lifetime of a standard alert is two months. However, for Premium and Ultimate plans, an open-ended option is available …" — [Help Center: Introduction to TradingView alerts](https://www.tradingview.com/support/solutions/43000520149-introduction-to-tradingview-alerts/). This sentence does not mention Basic's 1-month duration, which appears only on the pricing page.
- CONFIRMED. "When you switch to a lower-tier plan, all active alerts will be automatically stopped." — [Help Center: Stopping alerts when downgrading your plan](https://www.tradingview.com/support/solutions/43000766059-stopping-alerts-when-downgrading-your-plan/)
- Secondary (agrees with the above). 2026 third-party guides say the free tier now has price alerts only and no technical alerts. — [ChartWiseHub: TradingView Free Plan 2026](https://chartwisehub.com/tradingview-free-plan/)

### Inferences
- A Basic user cannot get alerts from `alert()` or `alertcondition()` in any of the system's scripts. The only alerts available are up to 3 manual price-level alerts, for example a "Crossing" alert at an order-block price the user types in. Script alert delivery has to be presented as a paid-plan feature, starting at Essential (20 technical alerts, webhooks included).
- Each script alert ("Any alert() function call" on one script and one symbol/timeframe) uses one technical alert slot. On Essential the whole system has 20 slots.
- The Basic technical-alert allowance dropped from 1 (June 2023) to 0 (current pricing page) sometime between mid-2023 and Dec 2026.

### Gaps
- I found no official announcement or release note giving the date Basic lost its technical alert. A search turned up only third-party 2026 articles.
- Basic alert-duration wording appears only on the pricing page (1 month). No Help Center sentence for it was found.

## P12 — Indicators per chart by plan; does a strategy() count?

### Takeaway
CONFIRMED: Basic 2, Essential 5, Plus 10, Premium 25, Expert 30, Ultimate 50 indicators per chart. Whether a `strategy()` script uses one of these slots is STILL VERIFY. No official sentence says so, although third-party guides say every script on the chart counts.

### Cited Findings
- CONFIRMED. The pricing compare row "Indicators per chart" reads `2 | 5 | 10 | 25 | 50`. The JSON gives `"free":2,"pro":5,"pro_realtime":10,"pro_premium":25,"pro_expert":30,"pro_premium_expert":50`, with the hint "Build a complete setup with technical, fundamental, on-chain, and exchange data. Add classic built-in and custom community indicators and fine-tune your view." — [TradingView Pricing](https://www.tradingview.com/pricing/)
- CONFIRMED (related Basic layout limits). "Charts per tab" is `1 | 2 | 4 | 8 | 16`, "Saved chart layouts" is `1 | 5 | 10 | ∞ | ∞`, "Custom indicator templates" is `1 | ∞ …`, and "Drawings per chart" is 30 on Basic. — [TradingView Pricing](https://www.tradingview.com/pricing/)
- STILL VERIFY (strategy counting). The Help Center article the pricing row links to (solution 43000543626) does not mention strategies or the per-chart count. — [Help Center: TradingView indicators: simple steps to get started](https://www.tradingview.com/support/solutions/43000543626-tradingview-indicators-simple-steps-to-get-started/)
- Secondary. Third-party guides say the per-chart limit counts every script on the chart, including community scripts and built-ins. A Reddit post citing TradingView support says hidden indicators also count. — [LuxAlgo: TradingView indicator limit](https://www.luxalgo.com/compare/tradingview/indicator-limit/); [ChartWiseHub: Why can't I add more indicators](https://chartwisehub.com/resolve/fix/cannot-add-more-indicators-to-tradingview-chart/)

### Inferences
- On Basic (2 indicators per chart, 1 chart per tab, 1 saved layout), a system of 3 or more scripts cannot all run on one chart. A Basic-compatible design needs at most 2 scripts, or 1 script plus 1 strategy if a strategy counts as an indicator, which is likely.

### Gaps
- No official TradingView statement says whether strategies, or hidden indicators, count toward "Indicators per chart". An empirical check is needed: on a Basic account, add 2 indicators and then a strategy.

## P2 — input.source(): source-input limits, "indicator on indicator" limits, removal behaviour, which plots appear in the dropdown

### Takeaway
CONFIRMED: one script can take external inputs from up to 10 other indicators. The "Indicators on indicators" allowance per plan is Basic 1, Essential 1, Plus 9, Premium 24, Expert 29, Ultimate 49. Sources must come from indicators, not strategies. A plot's title appears in the `input.source()` dropdown, and `display.none` plots are documented as suitable for external inputs. What happens when the source indicator is removed is only partly documented.

### Cited Findings
- CONFIRMED (limit of 10). "Scripts with an input of type input.source() can take a plot from another script (up to a maximum of ten) as an input." — [Pine FAQ: Indicators](https://www.tradingview.com/pine-script-docs/faq/indicators/)
- CONFIRMED (release notes). "Our 'Indicator on indicator' feature, which allows a script to pass another indicator's plot as a source value via the input.source() function, now supports multiple external inputs. Scripts can use a multitude of external inputs originating from up to 10 different indicators." By its position, this entry falls under the May 2023 heading. — [Pine Release notes](https://www.tradingview.com/pine-script-docs/release-notes/)
- Note on wording: the release note limits the number of different source *indicators* to 10, while the FAQ says "a plot from another script (up to a maximum of ten)". Neither source states a limit on the number of `input.source()` calls in a script.
- CONFIRMED (per-plan allowance). The "Indicators on indicators" row reads `1 | 1 | 9 | 24 | 49`. The JSON gives `"free":1,"pro":1,"pro_realtime":9,"pro_premium":24,"pro_expert":29,"pro_premium_expert":49`. — [TradingView Pricing](https://www.tradingview.com/pricing/)
- CONFIRMED (strategies cannot be sources). "The sources used as external inputs must originate from indicators; they cannot originate from strategies. However, plots originating from indicators can be used in strategies." — [Pine FAQ: Indicators](https://www.tradingview.com/pine-script-docs/faq/indicators/). The Help Center agrees: "Sources used as external inputs must come from indicators, not strategies." — [Help Center: How to apply an indicator or strategy to another indicator](https://www.tradingview.com/support/solutions/43000474048-how-to-apply-an-indicator-or-strategy-to-another-indicator/)
- PARTLY CONFIRMED (removal). "If the user removes the script from the chart and adds it again, they must select the correct inputs again." — [Pine FAQ: Indicators](https://www.tradingview.com/pine-script-docs/faq/indicators/)
- CONFIRMED (dropdown contents). A plot's `title` "appears: … In the Data Window. … In the dropdown of input.source() fields. … As the column header when exporting chart data to a CSV file." — [Pine User Manual: Plots](https://www.tradingview.com/pine-script-docs/visuals/plots/)
- CONFIRMED (hidden plots as sources). "When this parameter is set to display.none, the script calculates the plot values, but does not display them in the script pane, status line, or Data Window … This display option can be useful for plots intended for use as external inputs for other scripts". — [Pine User Manual: Plots](https://www.tradingview.com/pine-script-docs/visuals/plots/)
- CONFIRMED (what source inputs offer). Source inputs give a choice of "Price values, namely: open, high, low, close, hl2, hlc3, and ohlc4" and "The values plotted by other scripts on the chart. This can be useful to 'link' two or more scripts together". — [Pine User Manual: Inputs](https://www.tradingview.com/pine-script-docs/concepts/inputs/)

### Inferences
- `display.none` plots are documented as usable for external inputs. `display.data_window` plots are shown in more places than `display.none` plots, so they should be selectable too. The official text does not say this for `display.data_window` explicitly.
- Because Basic and Essential allow only 1 indicator-on-indicator link, a design where script B reads several plots from script A through `input.source()` may be blocked on those plans. It is unclear whether "1" means one dependent indicator or one link. Check this empirically. An "engine" script that is itself a strategy cannot feed other scripts.

### Gaps
- No official text says what the dependent script shows when the *source* indicator is deleted while it stays on the chart (error, `na`, fallback to `close`, or the dependent script being removed too). Needs an empirical test.
- The exact meaning of the plan's "Indicators on indicators" number (number of dependent scripts or number of source links) is not documented.

## P3 — Libraries: token accounting, total library limit, can a Basic user publish a private library?

### Takeaway
CONFIRMED: code imported from a library does **not** count toward the importing script's 100,256-token limit. All imported libraries together are capped at 1 million tokens. The whole library still counts toward the 5 MB compilation-request limit. Whether a Basic user can publish privately is STILL VERIFY. The pricing page denies Basic public and protected publishing and does not mention private publishing. Libraries must be published before any script can import them.

### Cited Findings
- CONFIRMED. "The IL form of each indicator, strategy, and library script can contain a maximum of 100,256 tokens. Libraries are compiled separately from the scripts that import them. In other words, code imported from a library does not directly affect a script's compiled size. However, the total size of all libraries that a script imports cannot exceed 1 million tokens." — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED. "The size of the compilation request for a script cannot exceed 5MB. … This information comprises the script itself and any libraries the script imports." and "Use smaller libraries. The entire library is sent for compilation, regardless of which functions are called." — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (request calls inside libraries count). "Note that when a script imports library functions containing request.*() calls within their scopes, those calls do count toward this limit, even if the script already calls the same request.*() function with the same arguments in its main scope." — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (a library must be published). "Before a script can import a library, the author must publish the library. Library publications can be public or private, but they are always open-source." and "Private scripts and personal scripts saved in the Pine Editor can also import public or private libraries." — [Pine User Manual: Libraries](https://www.tradingview.com/pine-script-docs/concepts/libraries/)
- CONFIRMED (Basic cannot publish publicly). The pricing JSON gives `"publish_public_ideas_and_scripts" … "free":{"available":false}` and `"publish_protected_scripts" … "free":{"available":false}`. Invite-only publishing is Premium and above. — [TradingView Pricing](https://www.tradingview.com/pricing/). The Publishing page says protected visibility "is available only to script authors with paid plans" and invite-only "only to script authors with Premium and higher-tier plans". — [Pine User Manual: Publishing scripts](https://www.tradingview.com/pine-script-docs/writing/publishing/)
- STILL VERIFY (Basic private publishing). The Help Center publishing rules describe private publishing in general ("You can publish an open-source, protected, or invite-only script publicly or privately …") without plan restrictions. — [Help Center: Script publishing rules](https://www.tradingview.com/support/solutions/43000590599-script-publishing-rules/). A search-engine summary attributed the sentence "users of all types of accounts on TradingView can publish scripts publicly or privately" to the Help Center, but I did not find it on the pages I fetched. The pricing page now contradicts it for *public* scripts.
- CONFIRMED (private publications are not rate-limited). "Private publications are not limited, and updating a script you have already published does not count." Public limits: "Up to 5 public scripts in any 24-hour period. Up to 15 public scripts in any 30-day period." — [Help Center: What are community scripts](https://www.tradingview.com/support/solutions/43000558522-what-are-community-scripts/)

### Inferences
- Moving shared logic into a library is an official way to get past the 100,256-token limit per script. It depends on the author being able to publish that library, at least privately. If Basic cannot publish privately, a Basic user cannot use their own library and has to copy the code into each script.

### Gaps
- Whether the "Publish private script" option is available on a Basic account. Check it in the Publish dialog on a free account.

## P4 — Pine Logs: copy/export, retention, filters

### Takeaway
CONFIRMED: the pane shows the most recent 10,000 logs from historical bars and appends realtime logs after them. Filters are by level, start date and time, and text search (match case, whole word, regex). Logs come only from personal (unpublished) scripts. No official source mentions copying or exporting logs: STILL VERIFY. The release-noted workaround is bottom-panel tables, whose text can be copied.

### Cited Findings
- CONFIRMED (retention). "The Pine Logs pane displays up to 10,000 logged messages from script executions on historical bars. It then appends a new log for each log.*() call executed on any realtime tick." — [Pine User Manual: Debugging](https://www.tradingview.com/pine-script-docs/writing/debugging/). The Help Center agrees: "Only the last 10,000 messages will display for historical bars; realtime messages are appended to those." — [Help Center: I'd like to learn more about Pine logs](https://www.tradingview.com/support/solutions/43000710876-i-d-like-to-learn-more-about-pine-logs/)
- CONFIRMED (filters). "the pane includes filters that isolate logs based on logging level, start date and time, or search queries. Users can apply these log filters individually or in combination". The Help Center adds: "The search field contains a sub-menu allowing you to match case, whole words, and use regex." and "When you hover over a log message, icons appear that allow you to view the source code that has generated the message, or jump to the corresponding chart bar". — [Pine User Manual: Debugging](https://www.tradingview.com/pine-script-docs/writing/debugging/); [Help Center: Pine logs](https://www.tradingview.com/support/solutions/43000710876-i-d-like-to-learn-more-about-pine-logs/)
- CONFIRMED (personal scripts only). "Only personal scripts can generate Pine Logs. A published script cannot create logs, even if its source code contains log.*() function calls. Published libraries can export functions containing log.*() calls for use in personal scripts, but they cannot generate logs directly." — [Pine User Manual: Debugging](https://www.tradingview.com/pine-script-docs/writing/debugging/). The Help Center adds that "privately or publicly published scripts cannot generate logs". — [Help Center: Pine logs](https://www.tradingview.com/support/solutions/43000710876-i-d-like-to-learn-more-about-pine-logs/)
- CONFIRMED (Deep Backtesting does not extend logs). "When using this mode, the strategy's trade markers, plots, alerts, and Pine Logs are calculated using only the available chart data, regardless of the specified testing range". — [Pine User Manual: Strategies](https://www.tradingview.com/pine-script-docs/concepts/strategies/)
- CONFIRMED (copyable tables, September 2026). "Users can now move tables drawn by a script into a separate tab in the chart's bottom panel … Additionally, users can select and copy the text from tables in the bottom panel, unlike tables displayed on the chart." — [Pine Release notes](https://www.tradingview.com/pine-script-docs/release-notes/)
- STILL VERIFY (copy/export). The Pine Logs sections of the User Manual, the Help Center article and the 2023 launch post describe no copy, download or export function. — [TradingView Blog: Debug your Pine Script code with Pine Logs (Aug 29, 2023)](https://www.tradingview.com/blog/en/pine-logs-in-pine-script-40490/)

### Inferences
- Relying on users copying Pine Logs is a fragile way to collect evidence. Two documented ways to get data out are a bottom-panel table (text can be copied, Sep 2026) and plots exported through "Export chart data" (Plus and above; see P5).

### Gaps
- Whether log text can be selected and copied from the pane (for example with Ctrl+C) is not documented. Test it in the UI.

## P5 and P18 (export) — Does "Export chart data" include `display.data_window` / `display.none` plots? CSV columns and time format; which plans

### Takeaway
CONFIRMED: the export contains time, OHLC and the script's plots, with each plot's title as the column header. `display.data_window` plots are explicitly included. Whether `display.none` plots are included is STILL VERIFY. The time column format (UNIX vs ISO) is not documented officially; secondary sources say the dialog offers both. The plan matrix is CONFIRMED: chart data export is **not** available on Basic or Essential, only on Plus, Premium, Expert and Ultimate.

### Cited Findings
- CONFIRMED (contents). "The option 'Export chart data…' in the dropdown menu at the top right corner of the chart exports a comma-separated values (CSV) file that includes time, OHLC data, and any plots generated by your script. This option can also export strategy data. To include specific information in the CSV file, ensure that it is plotted by the script." — [Pine FAQ: Indicators](https://www.tradingview.com/pine-script-docs/faq/indicators/)
- CONFIRMED (`display.data_window` included). "Here is an example plot that displays the close only in the Data Window. The plot title 'No chart display' becomes the column header for this value in the CSV file. plot(close * 0.5, "No chart display", display = display.data_window)" and "To determine if a condition is true or false, use the plotshape() function, which records a 1 (for true) or 0 (for false) in the CSV file." — [Pine FAQ: Indicators](https://www.tradingview.com/pine-script-docs/faq/indicators/)
- CONFIRMED (header = plot title). The title appears "As the column header when exporting chart data to a CSV file." — [Pine User Manual: Plots](https://www.tradingview.com/pine-script-docs/visuals/plots/)
- CONFIRMED (range = loaded data). "The data you export is what your chart shows you. If you need more data, scroll the chart left or drag the x-axis and then download a CSV." — [Help Center: How to export chart data](https://www.tradingview.com/support/solutions/43000537255-how-to-export-chart-data/)
- CONFIRMED (plans). In the pricing compare table, the Charts-section "Data export" row is `✗ | ✗ | ✓ | ✓ | ✓`. The JSON gives `"id":"export_chart_data","title":"Data export","hint":"Save charts as CSV files for further analysis." … "free":false,"pro":false,"pro_realtime":true,"pro_premium":true,"pro_expert":true,"pro_premium_expert":true`. The Essential plan card lists "Chart data export" with the `disableFeature` class. — [TradingView Pricing](https://www.tradingview.com/pricing/)
- Historical context (official, 2019): "This feature is available on PRO+ & Premium plans." — [TradingView Blog: You can now export & download data into a CSV file (Sep 25, 2019)](https://www.tradingview.com/blog/en/export-chart-data-in-csv-14395/)
- STILL VERIFY (time format), secondary only. A third-party guide says the export dialog offers a "UNIX timestamp" option and an "ISO time" option. The search snippet quotes it as: "The UNIX timestamp option specifies a date and time format of the bars in milliseconds starting the 1st of January 1970, and ISO time shows the date and time in a more human-friendly format (e.g. '2020-07-21T06:00:00Z')". The guide's UNIX example `1595311200` has 10 digits, which is seconds, not milliseconds. — [QuantNomad (secondary, via search result; direct fetch blocked by the session network)](https://quantnomad.com/how-to-grab-data-from-tradingview-charts-and-save-them-as-a-csv-file/). A forum user reported a 3-hour shift after switching to ISO format. — [Wealth-Lab forum (secondary)](https://wl6.wealth-lab.com/Forum/Posts/Converting-ASCII-data-to-UTC-timezone-39970)

### Inferences
- On Basic and Essential, a CSV-based verification workflow (exporting the system's plots to check against a Python reference) needs a different route. Options are a Plus-or-higher account, a trial, or reading values from the Data Window or a bottom-panel table.
- `display.data_window` is the safest choice for export-only columns, because the FAQ documents it.

### Gaps
- Whether `display.none` plots appear in the CSV is not stated anywhere official.
- The exact time-column format (seconds or milliseconds; which time zone ISO uses) needs a test export.

## P6 — Bar Magnifier ("Bar detalization: High"): plans, limits, intrabar timeframe for a 5-minute chart

### Takeaway
CONFIRMED: high historical bar detail (`use_bar_magnifier = true`) is available on Premium, Expert and Ultimate. Basic, Essential and Plus do not have it. It can request at most 200,000 lower-timeframe bars. On a 5-minute chart the Help Center table gives an intrabar timeframe of **30 seconds**, not 1 minute.

### Cited Findings
- CONFIRMED (plans). "Users with Premium and Ultimate plans can override the broker emulator's chart-based assumptions and increase the level of intrabar detail on historical bars … To enable high historical bar detail, select the 'High' option from the strategy's Bar detalization settings … Programmers can also configure a strategy to use high historical detail by default by including use_bar_magnifier = true in the strategy() declaration statement." — [Pine User Manual: Strategies](https://www.tradingview.com/pine-script-docs/concepts/strategies/)
- CONFIRMED (pricing). "High detalization of historical bars": `✗ | ✗ | ✗ | ✓ | ✓`. The JSON gives Premium, Expert and Ultimate as true, with the hint "Enhance historical data quality using lower-timeframe intrabar price movements to improve the accuracy of price behavior." and solution_id 43000669285, which is the Bar Magnifier Help Center article. — [TradingView Pricing](https://www.tradingview.com/pricing/)
- CONFIRMED (limit). "Note: The strategy can't request more than 200,000 bars from the lower timeframe. For symbols with a lot of historical data (where Num of Bars on the Chart × Num of Lower Timeframe Bars per Chart Bar > 200,000), the first trades on the chart might not be affected by the bar magnifier." The approximate first affected bar is `last_bar_index - (200000 / Num of Lower Timeframe Bars per Chart Bar)`. — [Help Center: What is bar magnifier backtesting mode](https://www.tradingview.com/support/solutions/43000669285-what-is-bar-magnifier-backtesting-mode/)
- CONFIRMED (intrabar table, "Chart timeframe (includes timeframes between it and the next one) → Intrabar timeframe used"): 1T→1T, 100T→10T, 1000T→100T, 1S→1S, 30S→5S, **1→10S, 5→30S, 10→1, 15→2, 30→5, 60→10, 240→30**, 1D→60, 3D→240, 1W→1D. — [Help Center: What is bar magnifier backtesting mode](https://www.tradingview.com/support/solutions/43000669285-what-is-bar-magnifier-backtesting-mode/)
- CONFIRMED (related, July 2026). "Each history tick execution" (`calc_on_every_history_tick`) "is available only to users who have a Premium or Ultimate plan. Additionally, the feature requires a standard chart type." — [Pine User Manual: Strategies](https://www.tradingview.com/pine-script-docs/concepts/strategies/); pricing row `✗ | ✗ | ✗ | ✓ | ✓` — [TradingView Pricing](https://www.tradingview.com/pricing/)

### Inferences
- On a 5-minute XAU chart, the magnifier uses 30-second bars, about 10 per chart bar. So only roughly the last 200,000 / 10 = 20,000 chart bars get magnified fills. That roughly matches Premium's 20K-bar chart.
- The magnifier's 200,000 cap is separate from the per-plan intrabar cap on `request.security_lower_tf()` (100K for Basic–Premium; see P15). They are different features.

### Gaps
- The Help Center article's code examples are Pine v5. The table was not cross-checked against a v6 Reference Manual entry for `use_bar_magnifier`, which could not be loaded.
- Whether the 30-second intrabar data exists for a given XAU feed (for example OANDA:XAUUSD or TVC:GOLD) depends on the data feed. Not verified.

## P9 — Do time(timeframe) / time_close(timeframe) count toward the 40 (64 Ultimate) unique request.*() limit?

### Takeaway
CONFIRMED (strong documentary evidence): no. The manual says `time()` and `time_close()` get higher-timeframe timestamps "without requiring request.*() function calls". The Limitations page lists the functions that count, and neither is among them.

### Cited Findings
- CONFIRMED. "The time() and time_close() functions allow scripts to retrieve UNIX timestamps for the opening and closing times of bars within a session on a specified timeframe, without requiring request.*() function calls." and "The timeframe parameter of the time() and time_close() functions specifies the timeframe of the bars in the calculation, allowing scripts to retrieve opening/closing UNIX timestamps from higher timeframes than the current chart's timeframe without requiring request.*() function calls." — [Pine User Manual: Time](https://www.tradingview.com/pine-script-docs/concepts/time/)
- CONFIRMED (functions covered by the limit). "A script can use up to 40 unique calls to the functions in the request.*() namespace, or up to 64 unique calls if the user has the Ultimate plan. … This limitation applies when using any of the following request.*() functions: request.security() request.security_lower_tf() request.currency_rate() request.dividends() request.splits() request.earnings() request.quandl() request.financial() request.economic() request.seed()". — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (Help Center wording). "If you have a non-professional plan, your scripts can execute no more than 40 unique data requests. If you upgrade to a Professional plan, whether Ultimate, your Pine v6 scripts can execute up to 64 unique requests." — [Help Center: "The script executes too many unique request.*() function calls" error](https://www.tradingview.com/support/solutions/43000745852-i-see-the-the-script-executes-too-many-unique-request-function-calls-error/)
- CONFIRMED (new parameter, October 2025). "The time() and time_close() functions feature a new parameter: timeframe_bars_back." — [Pine Release notes](https://www.tradingview.com/pine-script-docs/release-notes/)

### Inferences
- Session and HTF boundary detection with `time("D")`, `time("W")`, `time_close("240")` and similar uses none of the 40 request slots.

### Gaps
- The Help Center wording "Professional plan, whether Ultimate" is garbled. It probably means Expert or Ultimate, but the Limitations page names only Ultimate for 64.

## P10 — weekofyear convention

### Takeaway
STILL VERIFY. Official pages fetched today say only that `weekofyear` comes from the bar's opening time in the exchange time zone, and that the format token "w" gives week numbers 1–53. None of them says whether weeks follow ISO 8601 or US numbering, which day starts the week, or how week 1 is defined. That definition would be in the Reference Manual, which could not be loaded.

### Cited Findings
- CONFIRMED (basis). "The year, month, weekofyear, dayofmonth, dayofweek, hour, minute, and second variables hold calendar-based 'int' values calculated from the current bar's opening time, expressed in the exchange time zone." — [Pine User Manual: Time](https://www.tradingview.com/pine-script-docs/concepts/time/)
- CONFIRMED (overnight caveat). "Because weekofyear, month, and similar variables use time (the time of the bar open) in their calculations, they can give unexpected results." The FAQ recommends `weekofyear()` and `month()` with `time_tradingday` and the time zone fixed to "UTC". — [Pine FAQ: Times, dates, and sessions](https://www.tradingview.com/pine-script-docs/faq/times-dates-and-sessions/)
- CONFIRMED (format token). `"w"` = "Week of the year … Includes the week number of the year ("1" to "53")". — [Pine User Manual: Time](https://www.tradingview.com/pine-script-docs/concepts/time/)
- Secondary (definition only). ISO 8601 weeks start on Monday, and week 1 is the week containing the year's first Thursday. — [Wikipedia: ISO week date](https://en.wikipedia.org/wiki/ISO_week_date)

### Inferences
- A deterministic test that needs no chart bars: `weekofyear(timestamp("UTC", 2021, 1, 1, 12, 0), "UTC")`, the same for 2021-01-03 (Sunday) and 2021-01-04 (Monday), logged with `log.info`. ISO 8601 would give 53, 53, 1, since 2020 has 53 ISO weeks. A US/Java-default (Sunday-start, Jan-1-in-week-1) convention would give 1, 2, 2. Running `str.format_time(ts, "w", "UTC")` on the same timestamps checks whether the "w" token follows the same rule.
- For weekly session logic on XAU, which opens Sunday evening UTC, avoid `weekofyear` and detect week changes with `timeframe.change("W")` or `ta.change(time("W"))`. These match TradingView's own weekly bars.

### Gaps
- The Reference Manual entries for `weekofyear` (variable and function) could not be retrieved. Run the test above.

## P11 — Pricing row "Time limit for making calculations": values and scope

### Takeaway
CONFIRMED values: Basic **0.5 sec**, Essential 40 s, Plus 40 s, Premium 40 s, Expert 60 s, Ultimate 100 s. The row applies to indicator and strategy scripts: their total execution time on the dataset. It is separate from the 500 ms per-bar loop limit. The Basic value is unusually low and worth an empirical check.

### Cited Findings
- CONFIRMED. The compare row "Time limit for making calculations" reads `0.5 sec | 40 sec | 40 sec | 40 sec | 100 sec`. The JSON gives `"free":"0.5 sec","pro":"40 sec","pro_realtime":"40 sec","pro_premium":"40 sec","pro_expert":"60 sec","pro_premium_expert":"100 sec"`, with the hint "Extend script execution time to realize the most complex ideas." and solution_id 43000579793. — [TradingView Pricing](https://www.tradingview.com/pricing/)
- CONFIRMED (scope: scripts). The linked article (43000579793) says: "indicators and strategies must complete their calculations within the calculation limits. Visit the Pricing page to learn more about each plan's features and limitations. If a script can't complete its calculations during this allotted time, the 'Calculation takes too long to execute.' error will appear." Suggested fixes: "Split the script into multiple scripts so that each one calculates faster. Limit the number of bars the script runs on using date/time filtering. Optimize the script's code." — [Help Center: I see 'Calculation takes too long to execute' error](https://www.tradingview.com/support/solutions/43000579793-i-see-calculation-takes-too-long-to-execute-error/)
- CONFIRMED (manual wording). "The time allotted for the script to execute on all bars of a dataset varies with account types. See the 'Compare plans' section of the pricing page for details." and "The execution time for any loop on any single bar is limited to 500 milliseconds." — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)

### Inferences
- Under the pricing page's literal value, a heavy script (many arrays, boxes and labels over 5,000 bars) could hit "Calculation takes too long" on Basic far sooner than on paid plans. A Basic-compatible build should limit how far back it runs (for example with a time filter or `calc_bars_count`) and avoid per-bar loops over large collections.

### Gaps
- Whether "0.5 sec" is exact or a display error is not settled. No other official source gives the Basic value. Test the system on a Basic account with a full 5K-bar history.

## P13 — str.format_time() signature and format pattern language

### Takeaway
Signature CONFIRMED: `str.format_time(time, format, timezone) → series string`. The default format is ISO 8601 `"yyyy-MM-dd'T'HH:mm:ssZ"` and the default time zone is `syminfo.timezone`. That the tokens follow "Java SimpleDateFormat" is STILL VERIFY: the official manual never names SimpleDateFormat, although the token set (y, M, d, D, E, w, W, a, h, H, m, …) matches it.

### Cited Findings
- CONFIRMED. "The function has the following signature: str.format_time(time, format, timezone) → series string … If the function call does not include a format argument, it uses the ISO 8601 standard format: "yyyy-MM-dd'T'HH:mm:ssZ". … The timezone parameter … accepts a time zone string in UTC or IANA notation. If the call does not specify a timezone, it uses the exchange time zone (syminfo.timezone)." — [Pine User Manual: Time](https://www.tradingview.com/pine-script-docs/concepts/time/)
- CONFIRMED (token table, excerpt). "y" Year; "M" Month ("MMM" for "Jan", "MMMM" for "January"); "d" Day of the month; "D" Day of the year; "E" Day of the week ("EEEE" full name); "w" Week of the year ("1" to "53"); "W" Week of the month ("1" to "5"); "a" AM/PM; "h" 12-hour hour ("The included hour number from this token ranges from "0" to "11""); "H" 24-hour hour ("0" to "23"). — [Pine User Manual: Time](https://www.tradingview.com/pine-script-docs/concepts/time/)
- CONFIRMED (na handling). "The str.format_time() function replaces na values with 0 in its calculations". — [Pine User Manual: Time](https://www.tradingview.com/pine-script-docs/concepts/time/)
- No hit: the string "SimpleDateFormat" does not appear on the Time page. — [Pine User Manual: Time](https://www.tradingview.com/pine-script-docs/concepts/time/)

### Inferences
- The manual's statement that "h" runs 0–11 differs from Java SimpleDateFormat, where "h" runs 1–12 and "K" runs 0–11. Do not assume full SimpleDateFormat behaviour. Test "h" around noon and midnight if 12-hour output matters.

### Gaps
- The Reference Manual entry for `str.format_time` could not be retrieved.

## P14 and P15 — request.security() bar coverage; request.security_lower_tf() intrabar limits and tuple accounting

### Takeaway
CONFIRMED: intrabar caps for `request.security()` and `request.security_lower_tf()` are 100K (Basic, Essential, Plus, Premium), 125K (Expert) and 200K (Ultimate). All `request.*()` calls together may return at most 127 tuple elements. How many higher-timeframe bars `request.security()` loads by default is only stated generally: without `calc_bars_count`, a request covers "the number of chart bars available for the symbol and timeframe". How `security_lower_tf()` arrays count toward the 127 limit is STILL VERIFY.

### Cited Findings
- CONFIRMED (intrabar caps). "Scripts can retrieve up to the most recent 200,000 intrabars (lower-timeframe bars) via the request.security() or request.security_lower_tf() functions, depending on the user's plan: All non-professional plans – Basic, Essential, Plus, and Premium – can request up to 100K bars of data. Expert plans have access to 125K bars of data. Ultimate plans can request 200K lower-timeframe bars." — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (calc_bars_count default; the closest official statement on bar coverage). "The calc_bars_count parameter of the request.*() functions limits the intrabar data retrieved by a request. If a request.*() call does not include a calc_bars_count argument, the number of requested bars is the same as the number of chart bars available for the symbol and timeframe. Otherwise, the function retrieves up to the specified number of bars, depending on the span of the dataset." — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (worked example). "if a script running on a 60-minute chart uses a request.*() call that requests data from the 1-minute timeframe … If the call uses the argument calc_bars_count = 100000, the minimum number of chart bars covered by the request is 1666". — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (chart bars per plan; bounds HTF coverage). "40000 historical bars for the Ultimate plan. 25000 historical bars for the Expert plan. 20000 historical bars for the Premium plan. 10000 historical bars for Essential and Plus plans. 5000 historical bars for other plans." — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/). The Help Center gives the same figures for intraday intervals and adds: "We display all available data for daily-based intervals." — [Help Center: Historical intraday data: bars and limits explained](https://www.tradingview.com/support/solutions/43000480679-historical-intraday-data-bars-and-limits-explained/)
- CONFIRMED (tuple limit). "All the request.*() function calls in a script taken together cannot return more than 127 tuple elements. When the combined tuple size of all request.*() calls will exceed 127 elements, one can instead utilize user-defined types (UDTs) to request a greater number of values." — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (lower-TF tuples return arrays). "When passing a tuple … as the expression argument in request.security_lower_tf(), the result is a tuple of arrays … using a [float, string, color] tuple as the expression will result in [array<float>, array<string>, array<color>] data returned by the function." — [Pine User Manual: Other timeframes and data](https://www.tradingview.com/pine-script-docs/concepts/other-timeframes-and-data/)
- CONFIRMED (signatures). `request.security(symbol, timeframe, expression, gaps, lookahead, ignore_invalid_symbol, currency, calc_bars_count) → series <type>`; `request.security_lower_tf(symbol, timeframe, expression, ignore_invalid_symbol, currency, ignore_invalid_timeframe, calc_bars_count) → array<type>`. — [Pine User Manual: Other timeframes and data](https://www.tradingview.com/pine-script-docs/concepts/other-timeframes-and-data/)
- CONFIRMED (footprint, January 2026). "The request.footprint() function has unique limitations. A script can execute only one unique call to this function. Additionally, only users who have a Premium or Ultimate plan can use scripts that call it." — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- Secondary. A third-party Pine API mirror lists the `calc_bars_count` default as `na`. — [openpine.pages.dev (secondary)](https://openpine.pages.dev/api/stdlib/request). A Reddit user reports that without `calc_bars_count`, requests process the full history. — [r/pinescript thread (secondary, anecdotal)](https://axebps-redlib.hf.space/r/pinescript/comments/1kn9mow/the_calc_bars_count_parameter_doesnt_work)

### Inferences
- A tuple of N expressions in `request.security_lower_tf()` most likely counts as N tuple elements, one per returned array, not N × intrabars. The docs count elements per returned tuple member. Not explicitly stated.
- On Basic (5K chart bars) a 5-minute XAU chart covers about 17 trading days. A `request.security_lower_tf(…, "1", …)` request can fetch up to 100K one-minute bars, which more than covers those 5K × 5 = 25K intrabars.

### Gaps
- The exact number of HTF bars `request.security()` computes when `calc_bars_count` is omitted (the whole available HTF history, or the plan's bar cap on that timeframe) is not stated outside the intrabar section. The Reference Manual could not be retrieved.
- How `security_lower_tf` arrays count toward the 127-element limit.

## P18 — Plans for Deep Backtesting, strategy report export and chart data export

### Takeaway
CONFIRMED: Deep Backtesting is Premium, Expert and Ultimate. Strategy report export ("Export trades in CSV", "Export report in XLSX") and "Advanced report metrics" are Essential and above, not Basic. Chart data export is Plus and above, not Basic or Essential.

### Cited Findings
- CONFIRMED. The pricing compare table reads: "Basic report metrics" `✓ ✓ ✓ ✓ ✓`; "Advanced report metrics" `✗ ✓ ✓ ✓ ✓`; "Export trades in CSV" `✗ ✓ ✓ ✓ ✓`; "Export report in XLSX" `✗ ✓ ✓ ✓ ✓`; "Deep backtesting" `✗ ✗ ✗ ✓ ✓`; "Data export" (Charts section) `✗ ✗ ✓ ✓ ✓`. The JSON adds Expert = true for each of these. — [TradingView Pricing](https://www.tradingview.com/pricing/)
- CONFIRMED (Deep Backtesting definition). "Deep Backtesting is an additional mode of operation of the Strategy Report, which makes it possible to calculate the strategy on all historical data available for the selected symbol, and not only on those loaded on the chart." — [Help Center: What is Deep Backtesting?](https://www.tradingview.com/support/solutions/43000666199-what-is-deep-backtesting/). "Users with Premium and higher plans have access to the Deep Backtesting feature". — [Pine FAQ: Strategies](https://www.tradingview.com/pine-script-docs/faq/strategies/)
- CONFIRMED (export mechanics). "Use the 'Download data as XLSX' option from the context menu in the strategy report to export all the available report data. Alternatively, use the 'Download' button in the upper-right corner of the panel's 'Trades' tab to export only the list of trades data as a comma-separated values (CSV) file." — [Pine FAQ: Strategies](https://www.tradingview.com/pine-script-docs/faq/strategies/)
- CONFIRMED (trade limits). "A script can place a maximum of 9000 orders when backtesting strategies. … When using Deep Backtesting, the order limit is 1,000,000." — [Pine User Manual: Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/). "If a strategy uses the default testing range, it preserves individual data for up to the latest 9000 trades." — [Pine User Manual: Strategies](https://www.tradingview.com/pine-script-docs/concepts/strategies/)

### Inferences
- A Basic user can run a `strategy()` and see basic report metrics only. They cannot export trades, see advanced metrics, use Deep Backtesting or use the Bar Magnifier.

### Gaps
- None material.

## Other Pine limits to confirm

### Takeaway
Most limits in the brief are CONFIRMED verbatim on the Limitations page. Two corrections: tables are limited to **nine on the chart, one per position**, not nine per pane; and string values can now hold **40,960** characters (since August 2025). The 15-alerts-in-3-minutes halt is CONFIRMED. The alert() message limit is 40,960 characters, separate from the 4,000-character dialog message.

### Cited Findings
- CONFIRMED (tokens). "The IL form of each indicator, strategy, and library script can contain a maximum of 100,256 tokens." — [Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (drawings). "scripts will only show the last 50 lines, boxes, polylines, and labels on the chart by default. … The maximum number of line, box, and label IDs is 500, and the maximum number of polyline IDs is 100." and "when setting any of a drawing object's properties to na … its ID still exists and thus contributes to a script's drawing totals." — [Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED with correction (tables). "Scripts can display a maximum of nine tables on the chart, one for each of the possible locations: position.bottom_center, … position.top_right. When attempting to place two tables in the same location, only the newest instance will show on the chart." — [Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/). Since September 2026, tables can also be moved to the bottom panel, where "All tables stack vertically in order from first to last, regardless of the position and force_overlay arguments". — [Release notes](https://www.tradingview.com/pine-script-docs/release-notes/)
- CONFIRMED (plots). "A maximum of 64 plot counts are allowed per script." "One function call can generate up to seven plot counts". alertcondition(), bgcolor(), barcolor() and fill() with a series color all generate plot counts. hline(), line.new(), label.new(), table.new() and box.new() do not. — [Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (requests). 40 unique `request.*()` calls, or 64 on Ultimate, and 127 tuple elements (quotes in P9 and P14/P15). — [Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (compile). "A two-minute limit is imposed on compilation time … after three consecutive warnings a one-hour ban on compilation attempts is enforced." — [Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (loops). "The execution time for any loop on any single bar is limited to 500 milliseconds. The outer loop of embedded loops counts as one loop". — [Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (history buffer). "limited to a maximum of 5000 bars for most series. Some built-in series like open, high, low, close, and time have larger historical buffers that can reference up to 10,000 bars." and "Drawings using xloc.bar_index can be positioned a maximum of 10,000 bars in the past." "A maximum of 500 bars in the future can be referenced." — [Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (other memory limits). "Scripts can contain up to 1,200 variables in each scope." "Pine Script collections (arrays, matrices, and maps) can have a maximum of 100,000 elements. … maps can contain a maximum of 50,000 key-value pairs." — [Limitations](https://www.tradingview.com/pine-script-docs/writing/limitations/)
- CONFIRMED (strings, August 2025). "Previously, a 'string' value could not exceed 4,096 characters. Now, strings can contain up to 40,960 encoded characters." — [Release notes](https://www.tradingview.com/pine-script-docs/release-notes/)
- CONFIRMED (alert frequency halt). "If more than 15 alerts occur within three minutes, the system automatically halts further alerts. This frequency limit helps prevent excessive notifications and potential server overload." — [Pine FAQ: Alerts](https://www.tradingview.com/pine-script-docs/faq/alerts/). Also: "Note: To prevent system spam, if a script alert triggers more than 15 times within a three-minute window, it will automatically stop." — [Help Center: Alerts on alert() function](https://www.tradingview.com/support/solutions/43000597494-alerts-on-alert-function/)
- CONFIRMED (alert text limits). "300 characters is the maximum length of an alert name. 4000 characters is the maximum length of the message specified in the 'Message' field of the alert creation dialog. 40960 characters is the maximum length of the message specified in PineScript's alert() function or in the 'alert_message' argument. The same limits apply to the request body size as to the alert message size. Please note that emojis are encoded in multiple bytes, so one emoji counts as several characters." — [Help Center: Alert name and message size limits](https://www.tradingview.com/support/solutions/43000773947-alert-name-and-message-size-limits/)
- CONFIRMED (alert() frequencies). "alert.freq_once_per_bar: Only the first call per realtime bar triggers the alert (default value). alert.freq_once_per_bar_close: An alert is only triggered when the realtime bar closes … alert.freq_all: All calls during the realtime bar trigger the alert." Strategies use once-per-bar-close behaviour unless `calc_on_every_tick = true`. — [Pine User Manual: Alerts](https://www.tradingview.com/pine-script-docs/concepts/alerts/)
- CONFIRMED (alert log retention). "Alert triggers are deleted if they meet at least one of the following conditions: The trigger is older than 30 days. There are more than 100 trigger events for the same alert (only the most recent 100 are kept). If you need to keep old alert triggers, you can download log as CSV file in advance." — [Help Center: Automatic deletion of old alert triggers from the Log](https://www.tradingview.com/support/solutions/43000766116-automatic-deletion-of-old-alert-triggers-from-the-log/)
- CONFIRMED (alert snapshots). Creating an alert "saves a 'snapshot' of the script, its inputs, and the current chart's context … any changes to the script, its inputs, or the user's chart do not affect that created alert. To update an alert after making changes, delete the existing alert and create a new one." — [Pine FAQ: Alerts](https://www.tradingview.com/pine-script-docs/faq/alerts/)
- CONFIRMED (log.* personal-only). Quotes in P4. — [Debugging](https://www.tradingview.com/pine-script-docs/writing/debugging/)
- CONFIRMED (input.time time zone). "The input.time() function creates a time input, which converts a user-specified date and time, in the chart's time zone, into a time zone-agnostic UNIX timestamp." and "Changing the time zone in the chart's settings can change the values shown in the input fields. However, the underlying UNIX timestamp does not change". — [Pine User Manual: Inputs](https://www.tradingview.com/pine-script-docs/concepts/inputs/)
- CONFIRMED (alert placeholders' time zone). "{{time}} … Time is UTC, formatted as yyyy-MM-ddTHH:mm:ssZ". — [Pine User Manual: Alerts](https://www.tradingview.com/pine-script-docs/concepts/alerts/)

### Inferences
- Do not rely on the 9-table limit per pane. It is 9 per script on the chart, one per position, and a second table in the same position replaces the first.
- A design that fires `alert.freq_all` on intrabar ticks for many zones could cross 15 triggers in 3 minutes and have the alert halted. Use `alert.freq_once_per_bar_close` and combine several events into one message per bar.

### Gaps
- None material for the listed limits. All but the Reference-Manual-only items were verified verbatim on official pages accessed 2026-12-01.
