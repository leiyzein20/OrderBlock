# SMC/ICT component tests: primary-source re-check and new spot-gold evidence (access date for every source: 2026-12-02)

Grading key used here: A = peer-reviewed or large-sample quantitative; B = credible practitioner data or backtest with stated method; C = transcript claim, convention or logic only; X = evidence against the component's edge; ".T" = transferred from another market; "promo" = author sells a product; VERIFY = primary page could not be read in this session, so the claim is neither confirmed nor refuted.

**Network limits in this session (applies to every VERIFY below).** This cloud environment allows only `www.tradingview.com`, `pine-facade.tradingview.com` and `www.youtube.com`. Fetches to `www.mql5.com` failed (WebFetch: "getaddrinfo ENOTFOUND www.mql5.com"; curl: "CONNECT tunnel failed, response 403"). The same DNS failure hit `oxfordstrat.com`, `papers.ssrn.com`, `arxiv.org` and `tradeify.co`. The fetch tool also refused `web.archive.org` ("Claude Code is unable to fetch from web.archive.org"). To finish the VERIFY items, someone must allow those hosts in the session's network settings. Search-engine result text is reported below only to identify pages and is labelled "search-index text (not read)". It is never used to confirm a claim or to change a grade.

**Quote format.** The fetch tool extracts quotes from the rendered page and limits each one to about 125 characters, so some quotes are sentence fragments. Where a fragment is shown, the words are the page's own.

## Summary: old vs new grade for each claim

### Takeaway
Only the two TradingView placebo studies, (a) and (b), could be read. Their numbers match the claims, but both tested BTCUSDT, EURUSD and ES futures, not gold, so they move from X·B to X·B.T. Every MQL5 claim (c, d, e, f, h, i) and the Oxford Strat claim (g) is VERIFY because those hosts are blocked. The "Taylor 2026" Benjamini–Hochberg NQ preprint was not found anywhere, and the 46.9% figure may come from a prop-firm education page instead.

### Cited Findings
| Claim | Old grade | New grade | Status | Basis |
|---|---|---|---|---|
| (a) Order-block placebo study | X·B | **X·B.T** | Numbers confirmed | Read; instruments are BTCUSDT, EURUSD and ES1!, with no gold — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/) |
| (b) FVG placebo study | X·B | **X·B.T** | Numbers confirmed | Read; markets are crypto, currencies and equity-index futures, with no gold mentioned — [TradingView Kbq3WncE](https://www.tradingview.com/script/Kbq3WncE/) |
| (c) ICT/SMC gold EA variants −0.10R to −0.22R | X·B | **VERIFY** (keep X·B provisionally) | Unreachable | [mql5 781354](https://www.mql5.com/en/blogs/post/781354) is blocked; search index gave no text |
| (d) 50 SMC tests vs random, 21/50, t 1.04 | X·B | **VERIFY** (keep X·B provisionally) | Unreachable; search-index title differs from the claim description | [mql5 779464](https://www.mql5.com/en/blogs/post/779464) |
| (e) London-break/NY-reversal 48.9% / 50.0% / 54% | X·B, promo | **VERIFY** (keep X·B promo provisionally) | Unreachable; search-index text matches two of the three numbers | [mql5 778873](https://www.mql5.com/en/blogs/post/778873), [mql5 779544](https://www.mql5.com/en/blogs/post/779544) |
| (f) NY killzone formed day high/low on 22% of days | B, promo | **VERIFY** | Unreachable; search-index text did not show the 22% | [mql5 780656](https://www.mql5.com/en/blogs/post/780656) |
| (g) ADX "does not add value" across 42 futures | B | **VERIFY** (B.T at best for gold) | Unreachable; search-index text matches the wording | [Oxford Strat](https://oxfordstrat.com/trading-strategies/average-directional-index/) |
| (h) Gold ADR $33.02 (2024) to $120.50 (2026) | B | **VERIFY** | Unreachable; search-index text reports medians, not the averages in the claim | [mql5 778649](https://www.mql5.com/en/blogs/post/778649) |
| (i) Gold H1 ATR(14) median $18.68 (2026) | B | **VERIFY** | Unreachable; no search-index text found | [mql5 780478](https://www.mql5.com/en/blogs/post/780478) |
| "Taylor 2026" NQ sweep preprint, BH-corrected, 46.9% | (not graded) | **VERIFY / not found** | No preprint located; 46.9% appears in search-index text of a prop-firm page | See the Taylor section below |

### Inferences
- The grades for (a) and (b) now have a stronger basis, because their numbers are confirmed from the primary page. They are weaker as gold evidence, because neither study tested XAUUSD or GC.
- Nothing graded "X" in the old table was overturned. Nothing was confirmed for gold either.

### Gaps
- Seven of the ten checks depend on hosts this session cannot reach. They need a re-run with `www.mql5.com`, `oxfordstrat.com`, `papers.ssrn.com`, `arxiv.org`, `tradeify.co` and `phidiaspropfirm.com` allowed.

## Claims (a) and (b): TradingView placebo studies by algolego (read)

### Takeaway
Both pages state the claimed numbers. Real order-block zones and real FVGs did not differ detectably from matched placebo zones of the same height, direction and distance from price. Every pooled confidence interval includes zero, and no gold data was used.

### Cited Findings
**(a) Order Block (OB) Statistics: Real Win Rate vs Random Levels.** Publisher: algolego ("Algolego Studio · independent, placebo-controlled reviews of backtested strategies"). Date shown: "Aug 17", with no year; the text sets date ranges up to 2026-08-01. The page has no sales offer: its only commercial items are TradingView's own banner and a Premium badge. Accessed 2026-12-02 via [www.tradingview.com/script/yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/); the claim's URL is [vn.tradingview.com/script/yFmy3VBi-…](https://vn.tradingview.com/script/yFmy3VBi-Order-Block-OB-Statistics-Real-Win-Rate-vs-Random-Levels/).
- Scope: "The study contains 31 runs and 23 distinct estimates." The variables are "…plus four timeframes, three time periods, three barrier widths and eight definition variants." The eight definitions are not listed. The only refinements named are "A displacement filter that discarded 56% of breaks, body-only zones, the mitigation requirement" — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)
- Instruments: "The three instruments are BTCUSDT, EURUSD and ES1!." Gold and XAUUSD are not mentioned anywhere on the page — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)
- Control design: "For every confirmed order block, it also places control zones of the same height, direction and distance from price"; "A placebo level is a matched comparison zone with no order-block event behind it." — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)
- Outcome definition: "Hit rate. The percentage of counted outcomes in which the target was reached before the stop." Further: "When price returns to the near edge of a zone, the entry is recorded at that bar's close." "A target and a stop are placed the selected number of risk units away, one in each direction." Unresolved outcomes: "The script counts such cases against the hit rate, which is the safe choice." — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)
- Claimed −0.87 pp, **confirmed with context**: "The mean of all 23 estimates is -0.87pp, while the same statistic on data built to contain no edge returned -0.44pp." Also: "Fifteen estimates are negative, seven are positive and one is exactly zero." — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)
- Claimed balanced pool, **confirmed**: "The balanced pool [...] gave -2.10pp at z -1.91, the largest combined deviation in the study"; "its interval of -4.3 to +0.1 also included zero, by a small margin." — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)
- Claimed 2-ATR displacement result, **confirmed**: "Order blocks filtered to 2 ATR of displacement produced a 46.7% hit rate and z -1.83 against a 50% comparison"; "Against the matched control, the same runs produced -0.6pp at z -0.29." — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)
- Other numbers: "The most precise combined estimate was -1.73pp, and its confidence interval included zero." "The combined real hit rate was 49.83% and the combined control hit rate was 50.26%." "differences smaller than about 1.2 percentage points cannot be separated from measurement noise." Placebo baselines: "ranged from 47.3% to 52.3% overall." Example cell: "EURUSD 30m returned -4.9pp at z -2.69." — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)
- Calibration on synthetic data: "Eight seeds were tested - starting values for the random generator, each producing a different artificial price series." Note that the "eight" in the claim refers to the definition variants, not these seeds — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)
- Replication rule: "a single configuration had to reach an absolute z score above 2 (|z| > 2) and then repeat on two other instruments." — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)
- Conclusion: "The study therefore did not detect a reliable positive or negative order-block effect under the tested conditions." Framing: "On real price data, a 54% win rate can be worse than random, and a 46% win rate can be better." — [TradingView yFmy3VBi](https://www.tradingview.com/script/yFmy3VBi/)

**(b) Fair Value Gap (FVG) Statistics with Placebo Control.** Same publisher (algolego). Date shown: "Aug 12", with no year; "The sample ends 1 August 2026." No sales offer was seen. Accessed 2026-12-02 via [www.tradingview.com/script/Kbq3WncE](https://www.tradingview.com/script/Kbq3WncE/); the claim's URL is [de.tradingview.com/script/Kbq3WncE-…](https://de.tradingview.com/script/Kbq3WncE-Fair-Value-Gap-FVG-Statistics-with-Placebo-Control/).
- Scope: "Across three asset classes, three timeframes, and two separate periods — fourteen measurements in total —". The asset classes are "crypto, currencies, and equity index futures" and the timeframes "5 minutes, 30 minutes, and 1 hour". Pooled cell: "Three markets, 30-minute charts, 2025-01-01 to 2026-08-01." Gold is not named — [TradingView Kbq3WncE](https://www.tradingview.com/script/Kbq3WncE/)
- Control design: "it also generates placebo zones of the same height, direction, and distance from price," which are "anchored at bars where no fair value gap occurred." — [TradingView Kbq3WncE](https://www.tradingview.com/script/Kbq3WncE/)
- Outcome definition: "When price returns to a zone, the entry is recorded at that bar's close, not at the zone edge." "Two exits are then placed at equal distances on either side of the entry." "Zones that reach neither exit within the time limit are excluded from the hit-rate calculation." The rendered page did not show the default barrier size, time limit or placebo count, because those values sit in code blocks that were stripped — [TradingView Kbq3WncE](https://www.tradingview.com/script/Kbq3WncE/)
- Claimed −0.04 pp, **confirmed**: "Pooled across three independent markets, the estimate was -0.04 percentage points," "with a 95% interval of approximately -1.2 to +1.1 points." — [TradingView Kbq3WncE](https://www.tradingview.com/script/Kbq3WncE/)
- Multiple-testing context: "Across fourteen separate estimates of real minus placebo, the largest result was 1.49 standard errors from zero." By chance alone, "the largest absolute result would be expected to reach roughly 1.9 standard errors." "none of the fourteen individual measurements reached conventional statistical significance." — [TradingView Kbq3WncE](https://www.tradingview.com/script/Kbq3WncE/)
- Placebo baseline drift: "Across the three markets tested here, it ranged from roughly 45% to 55%." Raw hit rates can mislead: one cell "produced a raw hit rate of 48.4% with a z-score of -2.25". Sample-size warning: "Below roughly 1000 resolved zones, the confidence interval is usually too wide to conclude much." — [TradingView Kbq3WncE](https://www.tradingview.com/script/Kbq3WncE/)

### Inferences
- **(a) old X·B → new X·B.T.** The numbers are confirmed. The method states its controls, synthetic-data calibration and a replication rule, so it is credible practitioner evidence (B), but it is not peer reviewed. It is transferred evidence because no gold was tested. Treat it as "no detectable edge, at about ±1.2 pp resolution, under one symmetric-barrier entry design", not as proof of a negative edge, because every interval includes zero.
- **(b) old X·B → new X·B.T.** Same reasoning. The pooled CI, about −1.2 to +1.1 pp, rules out an FVG hit-rate edge larger than about 1 pp in those markets under that design.
- Both studies enter at the close of the bar that touches the zone and use symmetric target and stop distances. They do not test the common SMC execution: a limit entry at the zone edge, a stop beyond the far edge, and a 2R+ target. The null result applies to the tested design only.

### Gaps
- The study does not list the eight OB definition variants, the per-cell sample sizes or the barrier defaults.
- No equivalent run on XAUUSD or GC was found.

## Claims (c), (d), (e), (f), (h), (i): MQL5 blog posts (unreachable)

### Takeaway
None of the six MQL5 claims could be checked against the primary page, because `www.mql5.com` is blocked by the session proxy (403 on CONNECT) and was not resolvable by WebFetch. Search-index text is consistent with parts of (e) and (g) but gives other numbers, or framing, for (d), (f) and (h). It cannot confirm anything.

### Cited Findings
- **(c) VERIFY.** Fetching [mql5 781354](https://www.mql5.com/en/blogs/post/781354) failed with "getaddrinfo ENOTFOUND www.mql5.com". No search-index text was found for the −0.10R/−0.22R or 20→8 losing-streak figures. The old grade X·B stays provisional.
- **(d) VERIFY.** Fetching [mql5 779464](https://www.mql5.com/en/blogs/post/779464) failed in the same way. Search-index text (not read): the post's listed title is "Is your edge real? Testing 49,000 rule variants after spread and swap - and the one gold timing rule that survived." The search summary said five SMC entries (BOS, MSS, liquidity sweep, FVG retrace, OB retest) were coded with shared exits against a random-entry control. It did **not** show "21 of 50", "t 1.04" or "first 60%" — [search index entry for mql5 779464](https://www.mql5.com/en/blogs/post/779464). The old grade X·B stays provisional.
- **(e) VERIFY.** The fetch was blocked. Search-index text (not read): [mql5 778873](https://www.mql5.com/en/blogs/post/778873) is titled "ICT Power of Three and the Judas swing, tested on 18 years of gold". The search summary repeated "48.9% of 2,026 days" and "50.0% over 1,761 days", and a Judas-swing figure of "50.0% over 4,841 days" out of 4,844 trading days. The "54% of 4,268 days" continuation figure did not appear, and [mql5 779544](https://www.mql5.com/en/blogs/post/779544) produced no text. The promo flag cannot be re-checked.
- **(f) VERIFY.** The fetch was blocked. Search-index text (not read) for [mql5 780656](https://www.mql5.com/en/blogs/post/780656) described about 40,600 XAUUSD H1 bars from January 2020 to mid-November 2026, a median H1 range of $5.10 across all hours, and hour of day mattering more than weekday. No 22%/14% killzone figure and no $9.59–10.32 hourly medians appeared. The overall $5.10 median does not by itself contradict higher medians for 08:00–11:00 NY.
- **(h) VERIFY.** The fetch was blocked. Search-index text (not read) for [mql5 778649](https://www.mql5.com/en/blogs/post/778649), "Average Daily Range of XAUUSD in 2026, and How Often Gold Stays Inside Its ATR Range", described a 2026 **median** daily range of about $100 (2.20%), roughly three times the 2024 median. It also said a band of about 1.3 × ATR(14) around the prior close contained the next day's high and low on 88.6% of days. The claim's **averages** ($33.02 to $120.50) were not shown. A mean above the median is possible in a right-skewed range distribution, so the two do not necessarily conflict, but the claim is unconfirmed.
- **(i) VERIFY.** Fetching [mql5 780478](https://www.mql5.com/en/blogs/post/780478) was blocked, and no search-index text was found.
- Related MQL5 posts found only in search titles (not read): [mql5 781288](https://www.mql5.com/en/blogs/post/781288), "Monte Carlo Permutation Test for Trading Strategies: Why My Placebo Was Blind to Long-Only Systems", which is relevant to whether placebo tests are valid on trending gold; [mql5 780305](https://www.mql5.com/en/blogs/post/780305), "Should You Chase the London Open on Gold? 2,158 Days of XAUUSD M5 Data"; and [mql5 777540](https://www.mql5.com/en/blogs/post/777540), "London Breakout on Gold: 3.7 Years of Backtests, What Works and What Does Not".

### Inferences
- For (d), the post may be a broader 49,000-variant study with an SMC section rather than a dedicated "50 SMC tests" post. The claim should be re-checked for whether 21/50 and t = 1.04 refer to that SMC section.
- For (h), anyone quoting $120.50 should check whether the source reports a mean or a median, and over which date range.

### Gaps
- All six claims need a direct read of www.mql5.com. The promo status of the (e) and (f) authors could not be re-checked.

## Claim (g): Oxford Strat ADX (unreachable)

### Takeaway
VERIFY. The page could not be fetched. Search-index text repeats the quoted wording and the 42-market scope, but that is not a primary read. Even if confirmed, the evidence would be B.T for gold, and ADX is not an SMC component.

### Cited Findings
- Fetching [oxfordstrat.com/…/average-directional-index](https://oxfordstrat.com/trading-strategies/average-directional-index/) failed with "getaddrinfo ENOTFOUND oxfordstrat.com" (2026-12-02).
- Search-index text (not read): "The Average Directional Index (ADX) does not add value to the base case trend-following model" (Donchian-channel base case), on "42 futures markets from four major market sectors (commodities, currencies, interest rates, and equity indexes)". A related directional-movement page cites "42 futures markets; 34 years (1980/01/01−2014/9/30)" — [Oxford Strat ADX](https://oxfordstrat.com/trading-strategies/average-directional-index/), [Oxford Strat directional movement](https://oxfordstrat.com/trading-strategies/directional-movement/)

### Inferences
- **Old B → new VERIFY, and B.T if confirmed.** The test filters a Donchian trend-following system across a multi-asset futures portfolio, not gold-specific chop filtering, so any use in an XAU SMC context is a transfer.

### Gaps
- The exact ADX thresholds, metrics and Oxford Strat's commercial status were not checked.

## "Taylor 2026": NQ ICT session-sweep preprint with Benjamini–Hochberg correction

### Takeaway
Not found. Three searches for an ICT sweep preprint with a Benjamini–Hochberg correction and "46.9%" returned no such paper. The 46.9% figure appears in search-index text of a prop-firm education page about NQ previous-day-high sweeps, which suggests a possible misattribution. Nothing here could be read.

### Cited Findings
- Searches combining "ICT session liquidity sweep NQ futures Benjamini-Hochberg preprint", "Taylor 2026 … Benjamini-Hochberg 46.9%" and arXiv terms returned no preprint by a Taylor. The Benjamini–Hochberg hits were unrelated statistics papers (e.g., [arXiv 1606.02386](https://arxiv.org/pdf/1606.02386)).
- Search-index text (not read; `phidiaspropfirm.com` is outside the allowed hosts; prop-firm page, so treat as promo): over 10 years of NQ daily data, a swept previous-day high was followed by a lower close the next day 46.9% of the time, against 43.6% on any day, over 631 cases. The author reportedly called the 3.3-point gap too small to count as an edge and said the count "is not a backtest" — [Phidias "Liquidity Sweep (ICT) 2026"](https://phidiaspropfirm.com/education/liquidity-sweep)
- Two arXiv entries appeared in search titles only, and `arxiv.org` is blocked: "Evaluating the Predictive Validity of ICT's…" (ICT AMD model on NQ 15-minute data, Monte Carlo permutation testing according to the snippet) — [arXiv 2610.35887](https://arxiv.org/pdf/2610.35887); and "Structural Limits of OHLCV-Based Intraday Signals in MNQ" (14 signal families including liquidity-grab reversals, walk-forward, described in the snippet as a null result) — [arXiv 2605.04004](https://arxiv.org/pdf/2605.04004v1). Neither could be opened, so neither is cited for findings, and neither can be matched to "Taylor".

### Inferences
- The "Taylor 2026, BH-corrected, bullish sweep right 46.9%" citation should not be used until the paper is located. The only 46.9% NQ sweep figure found is from a prop-firm page that reportedly calls it not an edge. That page appears to measure a bearish outcome (lower close after a previous-day-high sweep), not a "bullish sweep right".

### Gaps
- Author, title, venue and full text are all unknown. Opening arXiv 2610.35887 would show whether it is the intended source.

## New evidence: spot-XAUUSD or GC placebo / random-entry tests of SMC components

### Takeaway
No spot-gold or GC placebo, random-entry or matched-control test of order blocks, FVGs, sweeps, BOS/CHoCH/MSS, killzones, Judas swing, Silver Bullet, premium/discount/OTE or inducement could be read in this session. The only readable placebo-controlled SMC tests on TradingView are the two algolego studies (non-gold). The gold-specific scripts found publish no outcome statistics.

### Cited Findings
- The TradingView script search for "placebo" returned 10 scripts. The only SMC-component placebo studies were the algolego OB and FVG scripts. algolego also has "Machine Learning Statistics: kNN Win Rate vs Random Entries", which is not SMC. No result text mentions gold or XAUUSD — [TradingView placebo search](https://www.tradingview.com/scripts/search/placebo/)
- The TradingView search for "xauusd statistics" returned "Nothing here, yet" — [TradingView search](https://www.tradingview.com/scripts/search/xauusd%20statistics/)
- "Gold Session Expansion Ledger" (AutomatedTrader101, "Sep 16", 2026 example data) "compares the developing 08:20-13:30 New York gold range with the average range at the same elapsed point" in prior sessions. It states: "It is a context indicator for GC and MGC on standard five-minute charts, with no orders or strategy performance claims," and calls its checks "implementation checks, not profitability tests or an independent market-data audit." No results — [TradingView i0T2TvMY](https://www.tradingview.com/script/i0T2TvMY-Gold-Session-Expansion-Ledger/)
- The TradingView search for "sweep statistics" found six scripts, for example "Liquidation Levels - Sweep Statistics [Dots3Red]" and "Liquidity Sweep Detector [forexobroker]". None described a random or base-rate control, and none mentioned gold — [TradingView search](https://www.tradingview.com/scripts/search/sweep%20statistics/)
- MQL5 gold posts that may contain random-entry comparisons, (d) [779464](https://www.mql5.com/en/blogs/post/779464) and the "honest statistics table … beat random candles" posts [778507](https://www.mql5.com/en/blogs/post/778507) and [778523](https://www.mql5.com/en/blogs/post/778523), were found by search only and could not be read.
- Non-gold practitioner tests found by search only (not read): "I Backtested ICT / Smart Money Concepts — What Survives" — [StatOasis](https://statoasis.com/overfit/research/ict-backtest-what-survives); an NQ sweep-reversal test, reportedly 3,179 trades with a profit factor of 1.02 after costs — [ripbacktest](https://ripbacktest.com/posts/liquidity-sweep-reversal-strategy-nq/); and ES/NQ base rates from a prop firm (promo) — [Tradeify](https://tradeify.co/education/ict-trading-concepts-explained).

### Inferences
- The gold-specific SMC evidence base remains the MQL5 posts (c)–(f), which are self-published, partly promotional and unverifiable this session, plus transferred non-gold placebo studies (a) and (b).

### Gaps
- No readable XAUUSD or GC placebo test exists for any component. The algolego scripts are open-source and could be run on XAUUSD in TradingView. This would be first-party measurement, not a literature finding.

## New evidence: is a CHoCH/MSS at a liquidity level more often a sweep than a reversal?

### Takeaway
No source was found, readable or otherwise, that measures CHoCH/MSS outcomes conditioned on happening at a liquidity level (equal lows, previous-day low, session low, round number) against the same signal elsewhere. The nearest material is unconditional sweep base rates on NQ/ES from prop-firm pages, which could not be read, and a round-number control script that publishes no results.

### Cited Findings
- "Round Number Levels - Response and Control" (SG_Group, "Sep 20") classifies outcomes after price contacts a round level as "R, Return" or "T, Through". It builds controls as "Reference A is shifted by 37% of the interval by default" and "Reference B uses the exact complementary tick offset, normally close to 63%". The page calls these "observational reference grids, not randomized placebos." It names no instrument and reports **no results**: "Negative differences, disagreement between the references and insufficient data are all possible results." — [TradingView 5CWZnvTH](https://www.tradingview.com/script/5CWZnvTH-Round-Number-Levels-Response-and-Control/)
- Search-index text only (not read, `tradeify.co` blocked, prop-firm promo): 502 daily ES/NQ sessions from 5 Nov 2024 to 3 Nov 2026. NQ swing-high sweeps reportedly closed back inside 40.32% of the time against a 43.21% baseline, and follow-through after five sessions was 45.90% (28/61) against 45.52% (127/279). The page reportedly concluded that a sweep was not a reversal signal on its own — [Tradeify](https://tradeify.co/education/ict-trading-concepts-explained)
- The TradingView "sweep statistics" search found one script name pairing a swing failure pattern with MSS ("Strong SFP MSS | ProjectSyndicate"), but its description reports no statistics — [TradingView search](https://www.tradingview.com/scripts/search/sweep%20statistics/)

### Inferences
- If the NQ figures above are confirmed, they point toward sweeps of swing levels **not** reversing more often than baseline, but they are transferred (.T) and promo. No data could be read that answers the CHoCH-at-liquidity question in either direction.

### Gaps
- A conditional test (CHoCH at a liquidity level vs not, sweep-and-reverse vs continuation, against matched controls) on XAUUSD appears not to exist in the reachable literature.

## SSRN 7430998 (Mahadzva) and other academic tests

### Takeaway
SSRN 7430998 is **unreadable** in this session (`papers.ssrn.com` is blocked) and is not cited for any finding. Its search-index title names G10 FX, so its results would be transferred (.T) for gold even once read. No peer-reviewed or readable preprint testing ICT/SMC on gold was found.

### Cited Findings
- Fetching [SSRN 7430998](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=7430998) failed with "getaddrinfo ENOTFOUND papers.ssrn.com" (2026-12-02). Google Scholar and ResearchGate are also outside the allowed hosts; curl to both returned no connection. For identification only, the search-index title is "Smart Money or Costly Folklore? A Systematic Evaluation of ICT/Smart-Money-Concepts Trading Rules in G10 FX" by Shepherd Mahadzva. A search engine summarised an abstract, but because I did not read the abstract myself, its content is not reported here.
- The arXiv entries 2610.35887 (ICT AMD on NQ) and 2605.04004 (MNQ OHLCV signals) appeared in search titles only and are unreadable here; see the Taylor section above.
- A broader search for 2026 SSRN or arXiv empirical tests of order blocks or FVGs returned only blogs and vendor pages, for example a secondhand report of an EURUSD FVG revisit test attributed to "Curupira" that could not be traced to a primary source — [chartwhisperer.ca](https://chartwhisperer.ca/blog/order-blocks-fair-value-gaps-smart-money-guide)

### Inferences
- Even if the Mahadzva and arXiv items are confirmed, their markets (G10 FX, NQ/MNQ) make them ".T" evidence for XAUUSD.

### Gaps
- The Mahadzva abstract and text, and both arXiv papers, need a read with `papers.ssrn.com` and `arxiv.org` allowed.
