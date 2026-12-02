# Academic and large-sample evidence behind the XAUUSD SMC grading claims (verification pass, accessed 2026-12-01)

Method and access note (applies to every finding below):
- Access date for every URL: **2026-12-01**.
- This session's network allows only `www.tradingview.com` and `pine-facade.tradingview.com`. Direct fetches of `www.newyorkfed.org`, `arxiv.org`, `davidhbailey.com`, `people.duke.edu` and `bis.org` failed (DNS blocked / proxy 403). Every quotation below therefore comes from **search-engine excerpts of the primary page** (the URL cited), not from a full-text read. Where a number appeared only in a search summary without a verbatim excerpt, or not at all, it is marked **VERIFY**. To finish verification, `www.newyorkfed.org`, `arxiv.org`, `www.bis.org`, `papers.ssrn.com`, `journals.plos.org`/`pmc.ncbi.nlm.nih.gov`, `www.davidhbailey.com` and `people.duke.edu` must be allowed in the session's network settings.
- Grade key: A = peer-reviewed or large-sample quantitative; B = credible practitioner data/backtest with stated method; C = convention/logic only; X = evidence against; ".T" = transferred from another market. Nothing here shows that any trading component "works"; the grades describe the evidence for a narrow empirical claim only.

## Q0. Grade summary: old grade → new grade

### Takeaway
Most A-grade claims survive, but several citations were wrong or overstated: SR150 is not "Currency Orders and Exchange-Rate Dynamics"; SSRN 2089463 is Moskowitz-Ooi-Pedersen, not Hurst-Ooi-Pedersen; the 2016 gold paper is Lucey (Michael E.) & O'Connor; Elder et al. name NFP *and* durable goods, not "NFP above all". Several specific numbers (Osler's "two hours"/"30 minutes", Sullivan et al.'s 7,846 rules and p = 0.341, Lucey & O'Connor's 20,452 fixes, Marney's per-pair r) could not be confirmed and stay VERIFY.

### Cited Findings
| Claim | Old | New | Reason (details and quotes in sections below) |
|---|---|---|---|
| (j) Osler stop/take-profit clustering at round numbers | [A·T] | **A·T** (citation corrected; "≥2 h" and "≤30 min" VERIFY) | 9,655 orders and the 59.3% vs 54.8% figures confirmed in SR150 excerpts. SR150's title is "Stop-Loss Orders and Price Cascades in Currency Markets" (JIMF 2005); "Currency Orders and Exchange-Rate Dynamics" is SR125 (JF 2003). The reversal effect is not significant for dollar-pound — [NY Fed SR150](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf) |
| (k) Gold psychological barriers | [A] | **A** (gold-native; detail VERIFY) | Aggarwal & Lucey 2007 confirmed. Lucey & O'Connor 2016 found gold barriers but none for silver. The 20,452-fix count and the $100/$10-by-test split were not confirmed — [IDEAS](https://ideas.repec.org/a/eee/finlet/v17y2016icp135-140.html) |
| (l) Osler 2000 published S/R levels | [A·T] | **A·T** | 60.8% vs 56.2% confirmed verbatim. Strength/agreement "not useful / too small" is only partly confirmed (snippets garbled). The decay is 1.7 pp after 5 days — [NY Fed EPR](https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.pdf) |
| (m) Bounce probability rises with prior bounces | [A·T] | **A·T** for the finding; **X·T** for the SMC rule "first touch is best" | Garzarelli et al. was published in *Scientific Reports* (peer-reviewed). Chung & Bellotti is an arXiv preprint (B·T on its own) — [Nature](https://www.nature.com/articles/srep04487), [arXiv](https://arxiv.org/abs/2101.07410) |
| Kavajecz & Odders-White 2004 | (none given) | **A·T** | "support and resistance levels coincide with peaks in depth on the limit order book". The paper says the rules locate depth that is already there; it does not show they create it — [SSRN](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=315660) |
| (n) Marney tick vs real volume | [B·T] | **B·T** (per-pair r VERIFY) | Not peer-reviewed. r = 0.9683 seen in a copy. The method buckets trades into 24 hours of the day. Pairs found were EUR/USD, GBP/USD, USD/JPY, EUR/CHF — [varianse.com copy](https://varianse.com/wp-content/uploads/2022/07/fxvolume-tick-volume-vs-real-volume-study-1.pdf) |
| (o) Dukascopy "volume" = quoted size at best bid/ask | [C] | **C** (staff statement on a forum; official doc VERIFY) | "Volumes shown are volumes quoted on the best bid and ask levels" — [Elite Trader](https://www.elitetrader.com/et/threads/interpreting-dukascopy-tick-data.352792/) |
| (p) News: Elder et al., Cai et al., Batten et al. | [A] | **A** (gold-native; one wording fix) | Elder: "8:30am announcements, in particular nonfarm payrolls and durable goods orders". Cai: "employment reports, gross domestic product, consumer price index, and personal income". Batten: "bid-ask spread is at its lowest when European markets are open" (pooled across the four metals) |
| (q) Multiple testing / overfitting | [A] | **A** (STW figures VERIFY) | HLZ t > 3.0, PBO/CSCV and DSR all confirmed; SSRN 2460551 confirmed. STW's out-of-sample failure is confirmed, but the 7,846 and 0.341 figures were not found — [SSRN 2249314](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2249314) |
| (r) Retail CFD loss disclosures | [A] | **A** | ESMA 74–89%. 2026 aggregator: 51% (eToro) to 82% (Plus500) across 49 EU/FCA brokers. IG IE 75%. The Philippine SEC does not register forex/CFD brokers — [ESMA](https://www.esma.europa.eu/press-news/esma-news/esma-agrees-prohibit-binary-options-and-restrict-cfds-protect-retail-investors) |
| Time-series momentum | (none given) | **A** at monthly horizon (multi-asset including gold futures); **intraday XAU: no US/COMEX study found**, only Chinese gold futures (A·T) | SSRN 2089463 is Moskowitz, Ooi & Pedersen (JFE 2012), not Hurst et al. |
| BIS FX execution algorithms vs "institutions must mitigate orders" | (none given) | BIS: **A** (central-bank study). The "must return to mitigate" narrative: **C** at best; it has no empirical support, and the documented execution practice (order slicing by algorithms) works against the claim that a return to the zone is necessary | BIS Markets Committee Papers No 13 (Oct 2020) |

### Inferences
- The strongest transferred evidence (Osler; Kavajecz & Odders-White; Garzarelli; Chung & Bellotti) concerns **round numbers and observed price-extreme S/R levels**. None of it tests SMC order blocks, FVGs or "mitigation". Applying it to SMC zones is a second transfer, beyond the market transfer.
- The effect sizes that were found are small: about 4.5–4.6 percentage points of extra bounce/reversal frequency (Osler 59.3 vs 54.8; 60.8 vs 56.2). The data are from the late 1990s, before electronic and algorithmic FX trading dominated.

### Gaps
- No full-text read was possible, so table and page numbers are missing for every paper.

## Q1 (j). Osler: stop-loss vs take-profit clustering at round numbers, continuation and reversal

### Takeaway
Confirmed: 9,655 orders (> $55bn); stop-loss orders cluster just beyond round numbers; take-profit orders cluster exactly at round numbers; trends are faster and last longer after stop-loss levels are crossed ("significant for hours, although not for days"); reversal frequency for dollar-mark is 59.3% at round numbers vs 54.8% at arbitrary numbers. The claim's title/report pairing is wrong. The "at least two hours" figure is supported only by a search summary and a secondary site. "Fading within 30 minutes" was **not found** (VERIFY).

### Cited Findings
- SR150 is titled "STOP-LOSS ORDERS AND PRICE CASCADES IN CURRENCY MARKETS" (C. L. Osler); published as *Journal of International Money and Finance* 24(2), 2005, 219–241 — [NY Fed SR150 PDF](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf); [IDEAS](https://ideas.repec.org/a/eee/jimfin/v24y2005i2p219-241.html)
- "Currency Orders and Exchange-Rate Dynamics: Explaining the Success of Technical Analysis" is **Staff Report 125**, published in *Journal of Finance* 58(5), October 2003, pp. 1791–1819 — [NY Fed SR125](https://www.newyorkfed.org/research/staff_reports/sr125.html); [IDEAS](https://ideas.repec.org/a/bla/jfinan/v58y2003i5p1791-1819.html)
- Sample (SR150): 9,655 orders "with aggregate value in excess of $55 billion"; three pairs (dollar-yen, dollar-…; the excerpt was cut off) — [NY Fed SR150](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf)
- Sample (SR125/JF): "detailed information on almost 9,700 stop-loss and take-profit orders placed at a large dealing bank over September 1, 1999 through April 11, 2000 … dollar-yen, dollar-pound, and euro-dollar" — [NY Fed SR125 PDF](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.pdf)
- Clustering: "executed stop-loss sell orders cluster just below round numbers; stop-loss buy orders cluster just above round numbers"; "executed take-profit orders cluster more strongly at the exact round numbers than do stop-loss orders" — [NY Fed SR150](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf)
- SR125 mechanism: "Take-profit orders cluster particularly strongly at round numbers, which could explain the first prediction. Stop-loss orders cluster strongly just beyond round numbers, which could explain the second prediction." "Take-profit orders should tend to reflect or reverse existing price trends, while stop-loss orders should tend to propagate or intensify them." — [NY Fed SR125 PDF](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.pdf)
- Continuation: exchange-rate trends "are unusually rapid when rates reach levels where stop-loss orders have been documented to cluster"; the response to stop-loss orders is larger than the response to take-profit orders and lasts longer; "Most results are statistically significant for hours, although not for days." — [IDEAS abstract, JIMF 2005](https://ideas.repec.org/a/eee/jimfin/v24y2005i2p219-241.html); [SSRN 920687](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=920687)
- "At least two hours": a search summary said the paper reports the round-number crossing effect "remains statistically significant for at least two hours"; one secondary site says the move extends "about two hours". **No verbatim excerpt from the PDF was seen → VERIFY** — [NY Fed SR150](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf); [orderflowfutures.com (secondary)](https://orderflowfutures.com/en/questions)
- Reversal frequency: "Using dollar-mark to illustrate once again, the average reversal frequency is 59.3 percent at round numbers and 54.8 percent at arbitrary numbers." Method: "I compare the proportion of times the rate reverses course, or 'reversal frequency,' at round numbers with the corresponding proportion at 10,000 sets of 30 arbitrary numbers." The null is rejected "at high levels of significance" for dollar-mark and dollar-yen, **not for dollar-pound** — [NY Fed SR150](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr150.pdf)
- "Fading within 30 minutes": **not found** in any excerpt; no source confirmed a 30-minute window → **VERIFY**.
- Causality caveat: "statistical analysis cannot prove that the connection is causal" — [NY Fed SR125](https://www.newyorkfed.org/medialibrary/media/research/staff_reports/sr125.pdf)

### Inferences
- The reversal test uses **dollar-mark** quote data, so it must predate the euro (1999). It is a different dataset from the 1999–2000 order book that produced the 9,655 orders. "Sample of 9,655 orders" should not be attached to the 59.3/54.8 reversal statistic.
- Old [A·T] → New **A·T**. The source is peer-reviewed (JF 2003, JIMF 2005), but it is single-bank FX order-book data from 1999–2000, and no gold equivalent was found. The reversal edge is about 4.5 pp and is not significant in one of three pairs.

### Gaps
- Exact horizon (hours) table, the "≥2 h" sentence and the "30 min" fade are not verified (full text blocked).

## Q2 (k). Psychological barriers in gold (Aggarwal & Lucey 2007; Lucey & O'Connor 2016)

### Takeaway
Gold-native, peer-reviewed evidence of round-number barrier effects exists. The 2016 paper is **Lucey, M. E. & O'Connor, F. A.** (not "O'Connor & Lucey"). It finds barriers for gold but not for silver. The specific figures (20,452 fixes; $100 levels on the price-level test vs $10 on the conditional-returns test) were **not confirmed**.

### Cited Findings
- Aggarwal, R. & Lucey, B. M. (2007), "Psychological barriers in gold prices?", *Review of Financial Economics* 16(2), 217–230, DOI 10.1016/j.rfe.2006.04.001: the paper "examines for the first time the existence of psychological barriers in a variety of daily and intra-day gold price series" and finds evidence of barriers. A search summary says barriers shift both the conditional mean and the conditional variance near round levels (VERIFY wording) — [EconPapers](https://econpapers.repec.org/RePEc:eee:revfin:v:16:y:2007:i:2:p:217-230); [IDEAS](https://ideas.repec.org/a/eee/revfin/v16y2007i2p217-230.html)
- Lucey, M. E. & O'Connor, F. A. (2016), "Mind the gap: Psychological barriers in gold and silver prices", *Finance Research Letters* 17, 135–140, DOI 10.1016/j.frl.2016.03.009 — [IDEAS](https://ideas.repec.org/a/eee/finlet/v17y2016icp135-140.html); [SSRN 2733605](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2733605); [York St John open copy](https://ray.yorksj.ac.uk/id/eprint/1438/)
- A later survey summarises it as: "While evidence is found for the existence of psychological barriers in the price of gold, no such evidence is observed for silver"; the data run from 1975 to 2015 — [White Rose survey PDF](https://eprints.whiterose.ac.uk/id/eprint/116085/1/The%20Financial%20Economics%20of%20White%20Precious%20Metals%20-%20A%20Survey%20Final%20Draft.pdf)
- "20,452 London fixes" and "barrier effects at $100 multiples (price-level test) vs $10 (conditional-returns test)": **not found → VERIFY** (search confirmed only that barriers are tested at prices ending in 0 and 00).

### Inferences
- Old [A] → New **A**. These are gold-native and peer-reviewed, but they cover daily/fix data. A barrier effect is a distributional or conditional-return anomaly, not a tested intraday trading rule.

### Gaps
- Full text of FRL 2016 not read (VERIFY the count, the series used (AM/PM fix vs intraday) and the test-by-test barrier levels).

## Q3 (l). Osler 2000 "Support for Resistance" (FRBNY EPR)

### Takeaway
Confirmed verbatim: published levels bounced 60.8% vs 56.2% for arbitrary levels. Predictive power lasts at least five business days, about 1.7 pp lower by day 5. Strength ratings and agreement among firms are reported as not useful or too small to matter (snippets partly garbled, so exact wording is VERIFY).

### Cited Findings
- Citation: *FRBNY Economic Policy Review* 6(2), July 2000, pp. 53–68 — [IDEAS](https://ideas.repec.org/a/fip/fednep/y2000ijulp53-68nv.6no.2.html); [SSRN 888805](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=888805)
- "Exchange rates bounced off arbitrary support and resistance levels 56.2 percent of the time on average. By contrast, they bounced off the published levels 60.8 percent of the time on average (Table 8)." — [NY Fed EPR PDF](https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.pdf); [mirror](http://support-and-resistance.technicalanalysis.org.uk/Osler2000.pdf)
- Abstract: "The author offers strong evidence that the levels help to predict intraday trend interruptions." "Predictive power is found to vary across the exchange rates and firms examined." The levels came from six firms active in FX in 1996–98 — [NY Fed EPR page](https://www.newyorkfed.org/research/epr/00v06n2/0007osle.html)
- Persistence: "The predictive power of the support and resistance levels appears to last at least five business days after the levels are first communicated to the firms' customers"; "five days after publication, rates bounced at published levels 1.7 percentage points less frequently than they did on the actual publication day" — [NY Fed EPR PDF](https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.pdf)
- Strength/agreement: excerpts say that agreement among firms gives additional predictive power that is "too small to be of practical use", and that the "strength of the levels do not seem to be useful" (snippets garbled, **VERIFY exact sentence**) — [NY Fed EPR PDF](https://www.newyorkfed.org/medialibrary/media/research/epr/00v06n2/0007osle.pdf)
- One secondary source says the published levels beat arbitrary levels in all 16 firm-currency combinations, and that a "bounce" meant the rate stayed on the near side of the level 15 minutes after touching it (**VERIFY**, secondary) — [tradicted.com](https://www.tradicted.com/lessons/support-and-resistance/)

### Inferences
- Old [A·T] → New **A·T**. "Decayed over days" should read "still present after five business days, about 1.7 pp weaker". The edge is about 4.6 pp, in FX from 1996–98, and the levels came from human analysts, not SMC zones.

### Gaps
- Table 8 per-currency figures and the exact bounce definition were not read.

## Q4 (m). Do bounce probabilities rise with prior bounces? (Garzarelli et al.; Chung & Bellotti)

### Takeaway
Both studies find that the probability of a bounce **increases** with the number of earlier bounces at a level, and Chung & Bellotti find it **decays with time since the last bounce**. This contradicts the SMC heuristic "the first touch (fresh zone) is best" in the markets studied.

### Cited Findings
- Garzarelli, Cristelli, Pompa, Zaccaria & Pietronero, "Memory effects in stock price dynamics: evidences of technical trading", *Scientific Reports* 4, 4487 (2014), DOI 10.1038/srep04487 (arXiv 1110.5197; PMC3967202). The paper asks whether technical trading produces detectable signals "and if some kind of memory effects are introduced in the price dynamics". It defines p(b|b_prev) as the probability of a bounce given b_prev earlier bounces, finds that this probability rises with b_prev while shuffled series stay roughly constant, and uses a χ² test of independence. The search summary also said the effect was significant on time scales up to 60–90 s (**VERIFY**) — [Nature](https://www.nature.com/articles/srep04487); [PMC](https://pmc.ncbi.nlm.nih.gov/articles/PMC3967202/); [EconPapers arXiv listing](https://econpapers.repec.org/paper/arxpapers/1110.5197.htm)
- Chung, K. & Bellotti, A. (2021), "Evidence and Behaviour of Support and Resistance Levels in Financial Time Series", arXiv 2101.07410: "The minute intraday price series in 2018 for 3 financial assets are analysed" (EURUSD, Lloyds LLOY, Brent). The method: "determine local minima and maxima to be local support and resistance levels, then count the number of bounces these levels have in the recent past". Abstract: "asset price entering SR levels with higher number of price bounces before are more likely to bounce on such SR levels again". Coefficients show a "negative correlation with bounce probability and time from previous bounce". On EURUSD: "The comparatively quicker decay of support levels to a bounce probability of less than 0.5 can be attributed to a general bear market in 2018 for EURUSD." — [arXiv abs](https://arxiv.org/abs/2101.07410); [arXiv HTML](https://arxiv.org/html/2101.07410v1)
- No journal version of Chung & Bellotti was found (preprint) — [EconPapers](https://econpapers.repec.org/paper/arxpapers/2101.07410.htm)

### Inferences
- Garzarelli (peer-reviewed, LSE stocks) stays **A·T**. Chung & Bellotti on its own is **B·T** (preprint with a stated method).
- For the SMC claim "first touch is best": **X·T** (evidence against, transferred). The caveat is that both studies define levels from price extrema, not from order-block or FVG constructions.

### Gaps
- Effect sizes (bounce probability by b_prev) were not seen in excerpts.

## Q5. Kavajecz & Odders-White 2004 (RFS): technical levels and limit-order-book depth

### Takeaway
Confirmed: S/R levels coincide with peaks in limit-order-book depth. The authors read this as technical rules *locating* depth that already exists, not causing it.

### Cited Findings
- *Review of Financial Studies* 17(4), 2004, 1043–1071. "support and resistance levels coincide with peaks in depth on the limit order book and moving average forecasts reveal information about the relative position of depth on the book"; "these relationships stem from technical rules locating depth already in place on the limit order book" — [SSRN 315660](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=315660); [working-paper copy](http://technicalanalysis.org.uk/support-and-resistance/KavajeczOdders-White2002.pdf)

### Inferences
- Grade **A·T** (equity limit-order book; spot XAUUSD has no consolidated book). This supports "levels mark resting liquidity". It does not support "levels cause reversals", and it does not support any claim that resting depth sits in SMC order-block zones.

### Gaps
- Market and sample details (NYSE, period) not seen in excerpts.

## Q6 (n). Marney 2011: tick volume vs real volume

### Takeaway
A non-peer-reviewed practitioner study with a stated method (trades bucketed into 24 hour-of-day groups). One copy shows r = 0.9683. Forum and secondary figures give R² of 93.8% for EURUSD and 97.9% for GBPUSD. The claimed "0.96–0.99 across 4 pairs" is plausible but **not verified pair by pair**. The pairs named by one source are EUR/USD, GBP/USD, USD/JPY and EUR/CHF.

### Cited Findings
- Method: "the timestamp for each trade in any currency pair was used to determine which hour of the day the trade took place within"; "The r value of 0.9683 tells us that 93.8% of the variance of tick volume…" — [varianse.com copy](https://varianse.com/wp-content/uploads/2022/07/fxvolume-tick-volume-vs-real-volume-study-1.pdf); [paracurve.com copy](https://paracurve.com/wp-content/uploads/2018/10/volume-profile-r2-paper.pdf)
- Secondary: correlation "over 90%" for the pairs studied — [MoneyShow](https://www.moneyshow.com/articles/currency-26591/). Forum: "EURUSD 93.8% the GBPUSD 97.9%" — [ForexFactory](https://www.forexfactory.com/thread/1131559-is-forex-education-misleading-or-everyone-is-stupid?page=39)
- Different benchmark (secondary, VERIFY): retail tick volume vs CME EUR/USD futures volume on hourly bars, about 0.85–0.90 — [tradingblog.it](https://tradingblog.it/en/tick-volume-is-not-volume/)

### Inferences
- Old [B·T] → New **B·T**. The correlation is between **24 hour-of-day averages**, which smooths out noise and inflates r. It supports using tick volume for *timing* (session activity). It says nothing about volume at price levels, which is what volume profiles need. No gold-specific or XAUUSD-vs-GC equivalent was found (see Q15).

### Gaps
- Exact per-pair r values (0.96–0.99) and whether AUD/USD or EUR/CHF was the fourth pair: VERIFY in the original PDF.

## Q7 (o). Dukascopy "volume" definition

### Takeaway
The only attributable statement is a Dukascopy staff answer on a forum: the volumes are quoted sizes at the best bid and ask, and ticks are quotes, not trades. No official field definition was reached.

### Cited Findings
- "Volumes shown are volumes quoted on the best bid and ask levels"; ticks are quotes from liquidity providers, "neither orders nor trades" (attributed to Dukascopy staff) — [Elite Trader thread](https://www.elitetrader.com/et/threads/interpreting-dukascopy-tick-data.352792/)
- Dukascopy's export page lists bid/ask prices and "volumes" without defining them — [Dukascopy historical data export](https://www.dukascopy.com/api/data/get/historical-data-export); the official overview page exists but was not read — [Dukascopy wiki](https://wiki.dukascopy.com/en/development/strategy-api/historical-data/overview-historical-data/)
- Third-party downloaders let users pick TOTAL, BID, ASK or tick-count volume, so a "volume" column depends on how it was built — [GitHub dukascopy-downloader](https://github.com/Praveens1234/dukascopy-downloader); one guide warns that for metals and index CFDs volume is "unreliable" — [theorycraft guide](https://theorycraft-trading.ai/en/docs/guides/dukascopy)

### Inferences
- Grade stays **C**; it would become B with an official Dukascopy definition. In every reading, Dukascopy XAUUSD "volume" is not traded volume.

### Gaps
- Official JForex `IBar.getVolume()`/tick-volume documentation not read (VERIFY; units also unclear).

## Q8 (p). Macro news, intraday gold volatility and liquidity periodicity

### Takeaway
Confirmed, gold-native and peer-reviewed. The 08:30 ET releases dominate (NFP **and** durable goods). Positive surprises lower gold. Employment, GDP, CPI and personal income are the top announcements for COMEX gold volatility. Spreads are lowest while European markets are open (finding pooled across metals).

### Cited Findings
- Elder, Miao & Ramchander (2012), *Journal of Banking & Finance* 36(1), 51–65; intraday data 2002–2008 for gold, silver, copper futures: "Metal futures respond to economic news surprises quickly and significantly, with the 8:30am announcements, in particular nonfarm payrolls and durable goods orders, having the largest impact." "Announcements reflecting an unexpected economic improvement tend to have a negative impact on gold and silver prices, but a positive effect on copper prices." "Realized volatility and volume for all three metals are positively influenced by economic news." — [EconPapers](https://econpapers.repec.org/RePEc:eee:jbfina:v:36:y:2012:i:1:p:51-65); [open copy](https://api.mountainscholar.org/server/api/core/bitstreams/21623442-a01d-45a6-879d-d645e781e52a/content)
- Cai, Cheung & Wong (2001), *Journal of Futures Markets* 21(3), 257–278; COMEX gold futures, 5-minute returns 1994–1997: "Among the 23 U.S. macroeconomic announcements, we identify employment reports, gross domestic product, consumer price index, and personal income as having the greatest impact." — [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1002/1096-9934%28200103%2921%3A3%3C257%3A%3AAID-FUT4%3E3.0.CO%3B2-W); [Semantic Scholar](https://www.semanticscholar.org/paper/What-moves-the-gold-market-Cai-Cheung/fb07759f023f987bbb442bf34aa2b874dad8556c)
- A citing paper adds: "the impact of macroeconomic announcements is much smaller on gold compared to the impact on Treasury bond or currency markets" — [ResearchGate (citing paper)](https://www.researchgate.net/publication/274265609_Examining_the_impact_of_macroeconomic_announcements_on_gold_futures_in_a_VAR-GARCH_framework)
- Batten, Lucey, McGroarty, Peat & Urquhart (2017), "Stylized facts of intraday precious metals", *PLoS ONE* 12(4): e0174232: "This paper considers the intraday patterns in the returns, volatility, volume and the bid-ask spread of gold, silver, platinum and palladium at a 5-minute frequency from May 2000 to April 2015." "Returns and volume both experience strong intraday periodicity linked to the opening and closing of major markets around the world while the bid-ask spread is at its lowest when European markets are open." "the bid-ask spread has narrowed over time, indicating an increase in liquidity and price efficiency." — [PMC5407636](https://www.ncbi.nlm.nih.gov/pmc/articles/PMC5407636/); [PLoS](https://journals.plos.org/plosone/article?id=10.1371%2Fjournal.pone.0174232)

### Inferences
- Grade stays **A** (gold-native). Corrections: "NFP above all" should read "NFP and durable goods orders had the largest impact". Batten's spread finding is stated for the four metals together, so the gold-specific spread ranking is VERIFY.

### Gaps
- Elder et al. coefficient table (NFP vs durable goods magnitude) not read.

## Q9 (q). Multiple testing and backtest overfitting

### Takeaway
All four frameworks are confirmed with their publication details. The DSR SSRN ID 2460551 is confirmed. STW's out-of-sample failure of the best rule is confirmed, but the exact "7,846 rules / nominal p 0.004 / Reality Check p 0.341" figures were **not found** (VERIFY).

### Cited Findings
- Harvey, Liu & **Heqing** Zhu (2016), "…and the Cross-Section of Expected Returns", *RFS* 29(1), 5–68: a newly discovered factor needs a t-ratio above 3.0 rather than 2.0 (the SSRN listing shows "Caroline Zhu", an indexing inconsistency) — [SSRN 2249314](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2249314); [OUP](https://academic.oup.com/rfs/article/29/1/5/1843824)
- Counterpoint: one paper argues the implied hurdle is about 2.8 at a 5% false-discovery bound — [arXiv 2206.15365](https://arxiv.org/pdf/2206.15365)
- Harvey & Liu (2015), "Backtesting", *Journal of Portfolio Management* 42(1), 13–28: it is "routine to discount the Sharpe ratio from a historical backtest"; the paper gives a method for "the appropriate haircut for any given reported Sharpe ratio" and "a profit hurdle that any strategy needs to achieve in order to be deemed 'significant'"; the haircut is non-linear — [SSRN 2345489](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2345489); [Duke programs](https://people.duke.edu/~charvey/backtesting/)
- Bailey, Borwein, López de Prado & Zhu, "The Probability of Backtest Overfitting", *Journal of Computational Finance* 20(4), 39–69 (2017): a framework for estimating PBO using "combinatorially symmetric cross-validation (CSCV)"; hold-out checks are "unreliable and inaccurate in the context of investment backtests" — [SSRN 2326253](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2326253); [eScholarship](https://escholarship.org/uc/item/4w1110bb)
- Bailey & López de Prado, "The Deflated Sharpe Ratio: Correcting for Selection Bias, Backtest Overfitting and Non-Normality", *JPM* 40(5), 94–107 (2014); SSRN ID confirmed as 2460551 — [SSRN 2460551](https://papers.ssrn.com/abstract=2460551); [Wikipedia](https://en.wikipedia.org/wiki/Deflated_Sharpe_ratio)
- DSR formula. The structure is corroborated by secondary sources: the DSR is a PSR with the benchmark set to the expected maximum Sharpe ratio of N unskilled trials; the PSR denominator adjusts for skewness and kurtosis; the benchmark uses the Euler–Mascheroni constant and Φ⁻¹ at 1−1/N and 1−1/(Ne); V is the cross-sectional variance of the trials' Sharpe estimates; the Sharpe ratio is not annualised; DSR reduces to PSR when N = 1 — [quantt.co.uk](https://www.quantt.co.uk/resources/deflated-sharpe-ratio); [interactiveml.org](https://interactiveml.org/blog/deflated-sharpe-ratio). The standard written form is below; **check exact terms against the primary PDF (VERIFY)**:
  - DSR = Φ( (SR̂ − SR₀)·√(T − 1) / √(1 − γ̂₃·SR̂ + ((γ̂₄ − 1)/4)·SR̂²) )
  - SR₀ = √V[{SR̂ₙ}] · ( (1 − γ)·Φ⁻¹[1 − 1/N] + γ·Φ⁻¹[1 − 1/(N·e)] ), with γ ≈ 0.5772 (Euler–Mascheroni), T = number of returns, γ̂₃ = skewness, γ̂₄ = kurtosis (non-excess), N = number of independent trials.
- Sullivan, Timmermann & White (1999), "Data-Snooping, Technical Trading Rule Performance, and the Bootstrap", *Journal of Finance* 54(5), 1647–1691: the authors "expand their universe of 26 trading rules, apply the rules to 100 years of daily data on the Dow Jones Industrial Average"; "the best technical trading rule does not provide superior performance when used to trade in the subsequent 10-year post-sample period"; in-sample, "the results of BLL appear to be robust to data-snooping". The universe is described secondarily as "nearly eight thousand" rules. **The 7,846 count and the p-values 0.004 / 0.341 were not found (VERIFY)** — [IDEAS](https://ideas.repec.org/a/bla/jfinan/v54y1999i5p1647-1691.html); [Wiley](https://onlinelibrary.wiley.com/doi/abs/10.1111/0022-1082.00163); [course PDF copy](https://www.kevinsheppard.com/files/teaching/mfe/advanced-econometrics/Sullivan_Timmermann_White.pdf)

### Inferences
- Grade stays **A**. Any SMC parameter sweep (swing length, FVG size, OB filter, session windows) counts as N trials. Report DSR/PBO, or a t-hurdle around 3, rather than a single best backtest.

### Gaps
- STW Table values; exact DSR equation numbering in the primary text.

## Q10 (r). Retail CFD account loss rates

### Takeaway
Large-sample, regulator-mandated disclosures. ESMA's 2018 basis is 74–89% of retail accounts losing money. Current broker disclosures range from about 51% (eToro) to 82% (Plus500); a 2026 aggregate of 49 EU/FCA brokers gives a median of 71.7%. Philippine residents mostly use brokers that are not registered locally, and those brokers publish no comparable figure.

### Cited Findings
- ESMA (March 2018): "NCAs' analyses on CFD trading across different EU jurisdictions shows that 74-89% of retail accounts typically lose money on their investments, with average losses per client ranging from €1,600 to €29,000." — [ESMA press release](https://www.esma.europa.eu/press-news/esma-news/esma-agrees-prohibit-binary-options-and-restrict-cfds-protect-retail-investors); [ESMA product-intervention analysis PDF](https://www.esma.europa.eu/sites/default/files/library/esma50-162-215_product_intervention_analysis_cfds.pdf)
- FCA template: "[insert percentage per provider]% of retail investor accounts lose money when trading CFDs with this provider" — [FCA COBS 22.5](https://www.handbook.fca.org.uk/handbook/COBS/22/5.html)
- IG (Ireland): "75% of retail investor accounts lose money when trading spread bets and CFDs with this provider" — [IG IE risks](https://ig.com/ie/cfd/risks)
- BrokerRank 2026 (49 EU/FCA brokers): range "51.00% (eToro) to 82.00% (Plus500)", median 71.7%, average 71.1% — [brokerrank.net](https://brokerrank.net/research/retail-loss-rates)
- TIC UK aggregate (14 FCA brokers, April 2026): eToro UK 51%, Saxo 59%, Spreadex 65%, IG 68%, CMC 68%, City Index 68%, XTB UK 71%; mean 69.9% — [theinvestorscentre.co.uk](https://www.theinvestorscentre.co.uk/trading/statistics/cfd-trading/)
- Plus500 figures vary by date and entity on secondary pages (76% Plus500UK Oct 2026; 80–82% elsewhere) — [generationmoney.co.uk](https://generationmoney.co.uk/etoro-vs-plus500/); a 65-broker ranking also exists — [forex.in.rs](https://www.forex.in.rs/regulated-forex-brokers/retail-cfd-accounts-losing-money/)
- Philippines: "It must be clear that the SEC does not allow the registration of foreign exchange, commodity futures contract, CDFs and other similar derivatives nor their brokers" — [Philstar 2018](https://www.philstar.com/business/2018/11/05/1865871/sec-urges-public-stop-engaging-fx-trading). Jan 2026: the SEC flagged Exness and HFM as not registered or licensed — [Manila Bulletin](https://mb.com.ph/2026/01/08/exness-hfm-flagged-by-sec-for-unlicensed-trading). Advisory vs XM — [SEC PH PDF](https://www.sec.gov.ph/wp-content/uploads/2024/04/2024Advisory-Against-XM.pdf). Advisories also cover OctaFX and MiTrade — [SEC PH OctaFX](https://www.sec.gov.ph/wp-content/uploads/2023/11/2023Advisory-against-OctaFX.pdf)

### Inferences
- Grade stays **A** as a base rate. The disclosures are self-reported, count accounts not money, and cover all CFDs, not just gold. Offshore brokers used by Philippine traders do not publish ESMA/FCA-style figures, so the base rate for that population is unknown and is unlikely to be lower.

### Gaps
- Broker pages for Plus500 and eToro were not fetched directly (figures from aggregators).

## Q11. Time-series momentum: monthly evidence and any intraday gold evidence

### Takeaway
Strong, peer-reviewed **monthly-horizon** trend evidence (1–12 months, including gold futures within commodities). SSRN 2089463 is **Moskowitz, Ooi & Pedersen** (JFE 2012); Hurst, Ooi & Pedersen wrote the separate "Century of Evidence" paper. No intraday momentum study on COMEX/US gold was found; Chinese gold futures studies exist.

### Cited Findings
- Moskowitz, Ooi & Pedersen, "Time Series Momentum", SSRN 2089463, *JFE* 104(2), 228–250: "significant time series momentum in equity index, currency, commodity, and bond futures for each of the 58 liquid instruments we consider"; "persistence in returns for 1 to 12 months that partially reverses over longer horizons" — [SSRN 2089463](https://papers.ssrn.com/sol3/papers.cfm?abstract_id=2089463); [AQR](https://www.aqr.com/Insights/Research/Journal-Article/Time-Series-Momentum)
- Hurst, Ooi & Pedersen (2017, *JPM*), "A Century of Evidence on Trend-Following Investing": strategy built back to 1880; "consistently profitable over the next 110 years"; monthly returns, 67 markets — [AQR](https://www.aqr.com/insights/research/journal-article/a-century-of-evidence-on-trend-following-investing); [Yale-hosted copy](https://fairmodel.econ.yale.edu/ec439/hurst.pdf)
- Intraday (transferred): Gao et al. (2018, US ETFs): "the first half-hour return of the trading day significantly predicts the last half-hour return". Chinese commodity futures (Jin, Kearney & Li): the first half-hour return significantly predicts the last half-hour. Chinese gold/silver futures (2025): "Before the launch of night trading, the first half-hour return in the daytime is the efficient predictor"; night trading changed the patterns — [QUB PDF](https://pureadmin.qub.ac.uk/ws/files/194643805/Intraday_Time_series_Momentum_Evidence_from_China.pdf); [ScienceDirect 2025](https://www.sciencedirect.com/science/article/abs/pii/S1044028325000110); [Gao et al. copy](https://c.mql5.com/forextsd/forum/173/intraday_momentum_-_the_first_half-hour_return_predicts_the_last_half-hour_return.pdf)

### Inferences
- Monthly TSMOM: **A** (gold futures are part of the sample). Using it to justify intraday "trend-following" on XAUUSD is a horizon transfer, so **C** for that use. Intraday gold momentum: **A·T** (Chinese exchange-traded gold, session-open structure that a 24-hour spot CFD lacks).

### Gaps
- No COMEX/LBMA intraday gold momentum study found.

## Q12. BIS on FX execution algorithms vs the "institutions must mitigate orders" narrative

### Takeaway
The BIS documents that large FX orders are routinely executed by algorithms that slice and spread them over time and venues. Execution algorithms were about 10–20% of global FX spot in 2020. Nothing in this evidence requires price to "return" to an order-block zone to fill or "mitigate" leftover institutional orders.

### Cited Findings
- BIS Markets Committee Papers No 13, "FX execution algorithms and market functioning" (30 Oct 2020): execution algorithms "support price discovery and market functioning in an increasingly fragmented market"; they may "create self-reinforcing loops and exacerbate sharp price moves" — [BIS press release](https://www.bis.org/media-releases/20201030-fx-execution-algorithms-contribute-market-functioning-bring-new-challenges); [BIS PDF](https://www.bis.org/publications/fx-execution-algorithms-and-market-functioning.pdf); [IDEAS](https://ideas.repec.org/p/bis/bismcp/13.html)
- A later BIS publication cites the 2020 report: execution algorithms were about 10–20% of global FX spot trading in 2020, and they help users slice orders into smaller pieces across venues (summary-level; **VERIFY verbatim in mktc13**) — [BIS Quarterly Review Dec 2022](https://www.bis.org/publications/qr-202212/global-foreign-exchange-market-higher-volatility-environment)

### Inferences
- BIS evidence: **A** (central-bank survey) for the existence of order-splitting algorithms. The SMC "mitigation" story has no empirical support found (**C** at best). Because large orders are filled by slicing them over time and venues, the claim that a return to a specific zone is *necessary* runs against documented practice; it is not a test of order-block outcomes.

### Gaps
- Verbatim child-order and slicing language from the BIS PDF was not read.

## Q13. NEW: volume profile (POC reversion, value-area acceptance, "80% rule", HVN/LVN)

### Takeaway
No peer-reviewed or controlled study was found. The available tests are vendor and blog backtests with small samples, and their results run against the name of the "80% rule" (roughly 40–60%).

### Cited Findings
- Search across practitioner pages found these statements: "VPVR strategies are popular and almost untested"; a Bitcoin daily-profile test produced the 80%-rule setup 364 times and completed it 154 times (42.3%); the prior-day POC was revisited 68.4% of the time the next day, "slightly less often than the day's plain midpoint"; another test found the 80% rule worked about 4 times in 10. **Exact page-to-number attribution was not confirmed → VERIFY.** Candidate pages: [eltraderfinanciado.com](https://www.eltraderfinanciado.com/en/blog/volume-profile), [coinperps.com](https://www.coinperps.com/learn/vpvr-explained), [tradeify.co](https://tradeify.co/education/volume-profile), [phemex.com](https://phemex.com/academy/why-volume-profile-works)

### Inferences
- Volume profile on XAUUSD: **C**, or **X** for the literal "80%" figure if the blog results replicate. A prior-day POC revisited less often than a naive midpoint is the kind of control that removes the apparent edge. On Dukascopy/broker XAUUSD data, volume-at-price is built from tick or quote counts (Q6–Q7), which weakens it further.

### Gaps
- No academic test of POC/VA/HVN/LVN found in any market.

## Q14. NEW: supply/demand zones and "fresh zone first touch"

### Takeaway
The only test with a random-level control (QuantInsti, US stocks) finds zone reaction rates barely above matched random levels, and the difference is not clearly beyond chance. The "fresh 62% / first retest 48% / second 33%" figures are anecdotal. The academic S/R work (Q4) points the other way: more prior bounces means a higher bounce probability.

### Cited Findings
- QuantInsti, US stocks, first revisit vs random same-size levels: supply zones reacted 40.6% and demand zones 47.6%; random supply 35.8% and random demand 46.4%; the supply edge is about 5 pp on 217 trades with a standard error of 3.3 pp — [QuantInsti](https://www.quantinsti.com/articles/supply-demand-trading/)
- Trader journal (no method or controls): "fresh zone entries winning at approximately 62%, first-retest entries at 48%, and second-retest entries at 33%" (>200 futures trades) — [proptradingvibes.com](https://proptradingvibes.com/blog/supply-and-demand-trading)
- Method guidance: define FRESH as "not revisited since formation (touch_count == 0)", then test out-of-sample with costs — [realbacktesting.com](https://realbacktesting.com/academy/supply-and-demand-zones-explained.html)

### Inferences
- "Fresh zone first touch" edge: **C** (anecdote). With controls, QuantInsti gives B-level evidence that S&D zones are close to random levels (≈ X·T), and Garzarelli and Chung & Bellotti give **X·T** against first-touch superiority.

### Gaps
- QuantInsti fresh-vs-tested breakdown not seen in excerpts.

## Q15. NEW: XAUUSD tick volume vs COMEX GC futures volume

### Takeaway
No study measuring the correlation between spot XAUUSD tick volume and COMEX GC volume was found. The related evidence is that futures lead spot in price, and a weak volatility–tick-count correlation in gold futures.

### Cited Findings
- CME gold futures prices lead spot XAUUSD (co-integration and volume tests) — [DergiPark paper](https://dergipark.org.tr/en/download/article-file/1185252)
- Gold futures: correlation of 0.28 between 10-minute volatility and tick count (**VERIFY**: attribution from search summary) — [ResearchGate](https://www.researchgate.net/publication/46527871_Volatility_in_the_gold_futures_market)

### Inferences
- Using XAUUSD tick volume as a stand-in for GC volume: **C** (no direct evidence); Marney (FX) gives **B·T** for hour-of-day timing only.

### Gaps
- No XAUUSD-vs-GC volume study found. It would need a direct computation on matched data.
