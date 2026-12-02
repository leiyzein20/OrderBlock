# Intraday XAUUSD on a $159 MT5 account: trading costs, small-account risk and honest strategy evaluation

Method and source notes (read first):
- Date of research and access date for every web source: 2026-12-02. Live page fetching was blocked in this session: WebFetch failed with DNS errors for fxnx.com and papers.ssrn.com, so no further hosts were tried. Every web finding below comes from search-engine result excerpts, not from reading the full page. Text inside quotation marks is the excerpt wording as the search tool returned it. Tag **VERIFY** means the exact wording or number must be checked against the original document before anyone quotes it as final.
- **PROMO** marks a source with a commercial interest: a broker, an EA or indicator vendor, a prop firm, or a broker-affiliated blog.
- The market numbers are my own calculations ("Own calc."). They use Twelve Data XAU/USD bars pulled through the Twelve Data MCP on 2026-12-02 ([Twelve Data](https://twelvedata.com)).
  - Data: 1-minute bars for 23 Nov to 2 Dec 2026 (8,682 open-market bars after removing weekends and the daily 22:00–23:00 UTC break), and 5-minute bars for 16 Nov to 2 Dec 2026 (3,533 open-market bars).
  - The feed is timestamped UTC+11 and was converted to UTC. It is a composite mid-price feed, not any broker's bid/ask.
  - The sample is short (13 full trading days) and **unusually volatile**: the median daily range was $128.83, or about 3.6% of price. In a calmer regime with a 1–1.5% daily range, intraday ranges would be roughly 2–3 times smaller and every cost ratio below roughly 2–3 times worse.
  - Gold traded at about $3,530–$3,885 in this feed during the sample.
- Account facts used throughout:
  - Balance $159.34.
  - 0.01 lot = 1 oz, so a $1 move in gold = $1.00 profit or loss.
  - Typical spread $0.30, paid once per round trip.
  - Per-trade risk in dollars at 0.01 lot = chart stop distance + round-trip cost.

## 1. XAUUSD retail spreads, slippage and commissions by session and around NFP/CPI/FOMC; swaps for same-day trades

### Takeaway
No regulator or academic study publishes XAUUSD retail spreads by session. The usable figures come from broker-affiliated blogs and from one press-reported broker test.
- The consistent pattern: tightest spreads during the London/New York overlap, wider in Asia, and much wider at the 17:00 New York rollover and in the seconds after tier-1 US data.
- Indicative levels on standard accounts: about $0.10–$0.35 in normal hours, $0.80–$2.00+ at rollover, and $0.80–$3.00+ in the first seconds after NFP/CPI.
- Raw/ECN accounts typically add $7 per lot round turn, which is $0.07 per 0.01-lot trade.
- Swaps do not apply to positions closed before the broker's daily rollover, but Wednesday's rollover charges triple.

### Cited Findings
**Spreads by session (all blog or broker material; treat as indicative):**
- An FXNX post gives typical raw XAUUSD spreads on MT5 of "Asian session 20–35 points, London morning 12–18 points, London/NY overlap 8–15 points, and 80–200+ points at the NY settlement/rollover window." On a 2-decimal gold symbol, 1 point = $0.01, so these equal about $0.20–0.35, $0.12–0.18, $0.08–0.15 and $0.80–2.00+. — [FXNX, "XAUUSD Spread on MT5: Typical, Peak and Session Averages"](https://fxnx.com/en/blog/xauusd-spread-mt5-typical-peak-session-averages) (search excerpt; page unreachable; **PROMO**, **VERIFY**)
- Another FXNX post gives an average spread of "$0.35 for the Asian session and $0.15 for the London/NY overlap." The same site warns that point/cent conventions differ by broker: reading "250 points on a 3-decimal broker as a 250-cent spread" distorts position sizing. — [FXNX, "XAUUSD Trading Hours: Session Range, Spread and Cost Windows"](https://fxnx.com/en/blog/xauusd-trading-hours-session-range-spread-cost-windows) (search excerpt; **PROMO**, **VERIFY**)
- Broker education pages rank the London/New York overlap as "highest liquidity" with the "tightest spreads" and the Asian session as the widest. — [TMGM, "Gold trading hours"](https://www.tmgm.com/en/academy/trading-academy/gold-trading-hours) (search excerpt; **PROMO**)
- In BestBrokers' live cTrader testing, as reported by FX News Group, average gold spreads were:
  - Fusion Markets and FP Markets: 9 pips
  - BlackBull Markets: 12 pips
  - FxPro: 17.03 pips
  - IC Markets: 19 pips
  - Pepperstone: 23 pips

  The article notes that spreads "can expand sharply during periods of lower liquidity or elevated market risk." The test date and the pip definition were not visible; at $0.01 per pip these would be $0.09–$0.23 raw spreads before commission. — [FX News Group, "Gold CFD Spreads Vary by More Than 150% Between Major Brokers"](https://fxnewsgroup.com/forex-news/institutional/gold-cfd-spreads-vary-by-more-than-150-between-major-brokers/) (search excerpt; **VERIFY** units and date)
- FXBlue's spread-collection service charts a broker's average spread "across the whole of the collection period and also for individual market sessions." Its live diagnostics show "the average of the min and max spread recorded for each minute" to smooth news peaks. This is the most neutral public source for a named broker's session spreads. — [FXBlue, About spread collection](https://www.fxblue.com/spread/about-spread-collection); [FXBlue diagnostics example (FXOpen)](https://diagnostics.fxblue.com/spread/b6/fxopen) (search excerpts)

**Rollover:**
- A search excerpt said "most brokers with variable spreads widen considerably at end of day (5 PM ET) ± 30 minutes." Another excerpt put the worst window at 23:00–00:00 MT5 server time, "where gold spreads can jump from roughly 12 to 150 pips in seconds." — [FXNX, "Spread Widening at Rollover: The Hourly Cost Pattern Measured"](https://fxnx.com/en/blog/spread-widening-rollover-hourly-cost-pattern-measured) (attribution to this exact page uncertain; **PROMO**, **VERIFY**)

**Around NFP, CPI and FOMC (no measured tick study found):**
- "a 10–25 cent XAUUSD spread can blow out to $0.80–$3.00 within the first few seconds of a release." Liquidity typically returns "within 30 seconds to 3 minutes", and the figures are described as indicative. — [ForTraders, "How News Events Impact Forex and Indices Markets"](https://fortraders.com/blog/how-news-events-impact-forex-and-indices-markets) (search excerpt; prop-firm **PROMO**, **VERIFY**)
- "a normal 20–30 cent spread can jump to $1–$3 or more around NFP." — [Golden Viper EA blog](https://goldenviperea.com/blog/gold-trading/how-economic-news-affects-gold-spreads-ea-execution) (EA vendor **PROMO**, **VERIFY**)
- FXNX gives NFP spreads of "10 to 40 pips, or $1 to $4". Another post attributes the widening to "depleted COMEX futures liquidity and aggregator latency", describes a spread "blowout" lasting about 120 seconds, and advises waiting out the first spike. — [FXNX, "How Far Gold Moves on NFP"](https://fxnx.com/en/blog/how-far-gold-moves-nfp-release-release-pip-log); [FXNX, "Why gold spreads widen during news"](https://fxnx.com/en/blog/why-gold-spreads-widen-during-news-how-trade) (**PROMO**, **VERIFY**)
- Pro-Scalper recommends waiting "30 to 90 seconds after release". Its own pages disagree on pip figures (5–15 pips on one page, 30–50 on another), which shows how unreliable pip-denominated claims are. — [Pro-Scalper, News trading gold](https://www.pro-scalper.com/xauusd-strategies/news-trading-gold); [Pro-Scalper, NFP effect on gold](https://www.pro-scalper.com/gold-market/nfp-effect-on-gold) (**PROMO**)

**Commissions on raw/ECN accounts:**
- Pepperstone Razor gold: a raw market spread (advertised as low as 0.08) plus "One consistent commission of $3.50 per lot, per side." — [Pepperstone, Trade gold on Razor](https://pepperstone.com/en/go/trade-gold-on-razor) (search excerpt; **PROMO**)
- Blueberry lists XAUUSD.i at "$7 per round turn and $3.50 per side", charged per lot, with a worked example of $0.07 for 0.01 lots. — [Blueberry, Raw account commissions](https://intercom.help/blueberry-global/en/articles/12025411-raw-account-commissions) (search excerpt; **PROMO**)
- Exness Raw Spread is described as $3.5 per side per lot ($7 round trip) by third-party blog posts on issuu, which are low quality. Comparison sites list some raw tiers at $6 per round turn (VT Markets Raw ECN) and $3 (VT Markets Pro ECN). — [issuu Exness blog](https://issuu.com/exness_blog/docs/exness.docx/s/98358883); [Muddy River News broker comparison](https://muddyrivernews.com/product-placement/7-best-gold-xauusd-brokers-2026-spreads-execution/20260921153306/) (product-placement page: **PROMO**, **VERIFY**)

**Swaps:**
- FXCM applies "3X rollover on Wednesdays for XAU/USD and XAG/USD" to cover the weekend. — [FXCM CFD rollover calendar](https://www.fxcm.com/au/help/cfd-trading-cfd-rollover-calendar/) (search excerpt)
- Afterprime's gold feed uses 21:00 UTC on Wednesday for the rollover. Brokers set their own cutoff, and the search summary noted that "the exact cutoff shown to clients can differ by provider, platform and instrument." — [Afterprime trading hours](https://afterprime.com/trading-hours/xauaud) (search excerpt; **PROMO**)
- I found no source stating outright that a position opened and closed the same day is never charged swap. Swap is charged only on positions held through the broker's rollover time, so confirm this in the broker's contract specification. — (search result summary; **VERIFY** with broker)

**Gold leverage under EU rules:**
- ESMA's 2018 CFD measures included leverage limits, "A firm-specific risk warning, including the percentage of losses on a CFD provider's retail investor accounts", and other restrictions. From memory, not visible in the excerpt: the gold leverage cap is 20:1, and the measures add a 50% margin close-out and negative balance protection. — [ESMA press release](https://www.esma.europa.eu/node/84933); [ESMA notice of product intervention decisions](https://www.esma.europa.eu/sites/default/files/library/esma35-43-1135_notice_of_pi_decisions_on_cfds_and_binary_options.pdf) (search excerpts; 20:1 figure **VERIFY**)

### Inferences
- **Cost model.** For this account, use the stated $0.30 as the base round-trip cost during London, New York and the overlap. Use about $0.35–0.45 for Asia, $0.80–2.00 in the 22:00 UTC ±30–60 min rollover window, and $1.00–3.00 plus stop slippage in the first 1–3 minutes after NFP/CPI/FOMC. These are blog-level figures. The user should measure their own broker for 1–2 weeks: log the spread at each entry from MT5 (`SymbolInfoInteger(SYMBOL_SPREAD)`), or check FXBlue if the broker is listed.
- **Raw account comparison.** At 0.01 lot, a raw account costs about $0.07 commission plus a $0.08–0.20 raw spread, roughly $0.15–0.27 per round trip. That is only modestly cheaper than a $0.30 standard spread, and only in liquid hours.
- **Local times (PHT = UTC+8).** In US winter time (from November to mid-March), the 17:00 New York rollover is 22:00 UTC = 06:00 PHT. In US summer it is 21:00 UTC = 05:00 PHT. US 08:30 ET releases (NFP, CPI) fall at 21:30 PHT in winter and 20:30 PHT in summer. FOMC statements at 14:00 ET fall at 03:00 PHT in winter.
- **Swaps for intraday trades.** Swap is irrelevant to the backtest if every trade closes before the broker's rollover. Add a hard time exit about 15 minutes before rollover.
- **Margin.** One 0.01 lot at about $3,600 is roughly $3,600 of notional exposure, 22.6 times the $159.34 equity.
  - Under a 20:1 EU-style cap, the margin would be about $180, more than the whole balance. The trade could not be opened at a regulated EU/UK-style broker, so this account must be at a high-leverage, likely offshore, entity (see section 6).
  - At 1:500 the margin is about $7.20, so margin is not the binding constraint; the stop size is.

### Gaps
- No measured, broker-neutral XAUUSD spread series by hour or around NFP/CPI/FOMC was reachable; all event-spread numbers are vendor claims. Pulling FXBlue's page for the user's broker, or logging spreads in MT5, is the only reliable source.
- No data was found on stop-order slippage for retail gold CFDs: average fill versus stop price, in normal hours or on news.
- No primary source confirmed same-day positions are swap-free; this needs the broker's specification.
- The FXNX pages could not be opened (DNS-blocked), so their methodology and dates are unknown.

## 2. How big a $0.30–$0.60 round trip is versus M1/M5 gold moves, and the evidence that costs and short holding periods destroy retail edges

### Takeaway
In this sample the median 1-minute gold range was $1.82 and the median 5-minute range $4.48. A $0.30 round trip is about 17% of a median 1-minute bar and 7% of a 5-minute bar; at $0.60 it is 33% and 13%.

A random-entry test confirms the arithmetic: random trades lose about the cost divided by the stop per trade.
- With a $1.50 stop and a $0.30 cost, the loss is about −0.14 to −0.20R per trade.
- With a $10 stop it is about −0.03R.

Most retail day traders lose money: 97% of persistent Brazilian futures day traders, over 99% of Taiwan day traders, and 74–89% of EU CFD accounts. No regulator or academic source found here measures CFD losses directly by holding period.

### Cited Findings
**Gold ranges and cost share (Own calc., Twelve Data XAU/USD, open-market hours, UTC):**

| Horizon | 25th pct | Median | 75th pct | 90th pct | $0.30 as % of median | $0.60 as % of median | $1.00 as % of median |
|---|---|---|---|---|---|---|---|
| 1 min | $1.03 | $1.82 | $3.05 | $4.63 | 17% | 33% | 55% |
| 5 min | $2.88 | $4.48 | $6.76 | $9.77 | 7% | 13% | 22% |
| 15 min | $5.73 | $8.19 | $11.93 | $17.44 | 4% | 7% | 12% |
| 60 min | $12.23 | $17.26 | $24.80 | $38.24 | 2% | 3% | 6% |

— Own calc. from [Twelve Data](https://twelvedata.com) XAU/USD 1-min (23 Nov–2 Dec 2026) and 5-min (16 Nov–2 Dec 2026) bars

**Median range by session (Own calc., same data; UTC, US winter time):**

| Session (UTC) | 1 min | 5 min | 15 min | 60 min |
|---|---|---|---|---|
| Asia 23:00–07:00 | $2.16 | $5.30 | $9.73 | $20.19 |
| London 07:00–12:00 | $1.47 | $3.64 | $6.90 | $12.99 |
| London/NY overlap 12:00–16:00 | $2.34 | $5.30 | $10.27 | $24.15 |
| NY afternoon 16:00–21:00 | $1.53 | $3.80 | $7.22 | $15.18 |
| Pre-rollover 21:00–22:00 | $1.01 | $2.09 | $4.13 | $9.24 |

— Own calc. from [Twelve Data](https://twelvedata.com)

- Daily ranges were large in this sample: median $128.83 over 13 full days (minimum $54.87, maximum $167.33), or 1.4%–4.7% of price. The 3-hour blocks covering 01:00–04:00 UTC (Asian open) and 13:00–16:00 UTC (NY open) had the largest 5-minute ranges. — Own calc. from [Twelve Data](https://twelvedata.com) 5-min bars

**Random-entry placebo (Own calc.):**
- Setup: enter at every open-market 1-minute bar, both long and short, giving 17,362 simulated trades per row. Longs fill at the ask and exit at the bid; SL/TP are set from the fill price. A 240-minute time cap applies. When SL and TP fall in the same bar, the outcome is drawn 50/50; a stricter "SL first" rule is shown in brackets.

| Stop | R:R | Win % at $0 | Mean R at $0 | Win % at $0.30 | Mean R at $0.30 | Mean R at $0.60 | Cost ÷ stop at $0.30 | Median minutes to SL/TP |
|---|---|---|---|---|---|---|---|---|
| $1.50 | 1:1 | 49.9% | −0.003 | 43.1% | −0.136 (−0.197) | −0.275 (−0.333) | 0.20 | <1 (resolved inside the entry bar) |
| $1.50 | 1:2 | 36.8% | +0.099* | 31.5% | −0.058 (−0.100) | −0.202 (−0.249) | 0.20 | 1 |
| $3.00 | 1:1 | 49.9% | −0.001 | 45.7% | −0.084 (−0.100) | −0.176 (−0.189) | 0.10 | 3 |
| $3.00 | 1:2 | 35.2% | +0.036* | 31.9% | −0.057 (−0.063) | −0.153 (−0.157) | 0.10 | 4–5 |
| $5.00 | 1:1 | 50.0% | 0.000 | 47.2% | −0.053 (−0.056) | −0.108 (−0.111) | 0.06 | 8 |
| $5.00 | 1:2 | 34.3% | −0.002 | 32.2% | −0.060 | −0.118 | 0.06 | 13–15 |
| $10.00 | 1:1 | 50.0% | 0.000 | 48.2% | −0.031 | −0.064 | 0.03 | 31 (≈10% hit the 240-min cap) |
| $10.00 | 1:2 | 38.0% | +0.010 | 36.6% | −0.021 | −0.053 | 0.03 | 45–48 (≈19% hit the cap) |

\* The small positive zero-cost values at narrow stops are artifacts of 1-minute bar granularity, where both levels fall in one bar.

Entries overlap and are serially dependent, so the effective sample is far smaller than 17,362. — Own calc. from [Twelve Data](https://twelvedata.com) 1-min bars

**Retail outcome studies:**
- **Brazil (Chague, De-Losso & Giovannetti, "Day Trading for a Living?").** The authors conclude it is virtually impossible for individuals to day trade for a living and find no evidence of learning.
  - Among those who day-traded mini-Ibovespa futures on more than 300 days (about 1,551 people), 97% lost money net of fees.
  - Only 1.1% earned more than the Brazilian minimum wage, and 0.5% more than a bank teller's starting salary. An earlier version reports 0.4% for the bank-teller comparison.
  - Losses are after exchange and brokerage fees but before taxes, platforms and courses.

  — [IDEAS/RePEc entry](https://ideas.repec.org/p/fgv/eesptd/525.html); [Quantpedia summary](https://quantpedia.com/retail-day-trading-is-an-uphill-battle/) (search excerpts; the 1.1% figure comes from secondary write-ups, **VERIFY** against the paper)
- **Brazil, attrition.** A related FGV study says 98,378 individuals made a first day trade in 2013–2016 but only 554 kept going past 300 sessions. — [FGV EESP study (PDF)](https://portal.fgv.br/sites/default/files/uploads/eesp-pesquisa-day-trade-e-pandemia.pdf) (search summary; **VERIFY**)
- **Brazil, pandemic surge.** A 2025 *Brazilian Review of Finance* paper says the pandemic pushed day trading in Brazil to "around 100,000 active participants per day." — [RBFin article](https://periodicos.fgv.br/rbfin/article/view/94291) (search excerpt)
- **Taiwan (Barber, Lee, Liu & Odean, *Journal of Financial Markets* 2014).** "less than 1% of the day trader population is able to predictably and reliably earn positive abnormal returns net of fees."
  - Top-ranked day traders earn "61.3 (37.9) bps per day" before (after) fees.
  - Bottom-ranked earn "−11.5 (−28.9) bps per day."

  — [IDEAS/RePEc](https://ideas.repec.org/a/eee/finmar/v18y2014icp1-24.html); [Berkeley working paper PDF](https://faculty.haas.berkeley.edu/odean/papers/day%20traders/Day%20Trading%20Skill%20110523.pdf) (search excerpts)
- **Taiwan, learning paper (same authors).** Profitable day traders are "less than 3% of all day traders"; "97% of day traders can expect to lose money"; unprofitable experienced traders keep trading. — [Barber et al., day trading and learning (PDF)](https://faculty.haas.berkeley.edu/odean/papers/day%20traders/day%20trading%20and%20learning%20110217.pdf) (search excerpt; **VERIFY**)
- **EU, ESMA.** National regulators' analysis "shows that 74-89% of retail investor accounts typically lose money," with "average losses per client ranging from €1,600 to €29,000." — [ESMA notice of product intervention decisions](https://www.esma.europa.eu/sites/default/files/library/esma35-43-1135_notice_of_pi_decisions_on_cfds_and_binary_options.pdf) (search excerpt)
- **UK, FCA.** In a representative sample of client accounts, "82% of clients lost money" on CFD products; the earlier 2016 review found 76%. — [FCA CP16/40](https://www.fca.org.uk/publication/consultation/cp16-40.pdf); [FCA press release](https://www.fca.org.uk/news/press-releases/fca-proposes-stricter-rules-contract-difference-products) (search excerpts)
- **EU-regulated CFD firm (Peshev 2021).** More than 80% of clients lost money, and "low equity and high used margin-to-equity ratios" were among the determinants of holding-period returns. This matters for a $159 account. — [Peshev, Economic Studies 2021 (PDF)](https://www.iki.bas.bg/Journals/EconomicStudies/2021/2021-4/3_Peshev.pdf) (search excerpt)
- **US futures (CFTC staff paper, Ferko, Mixon & Onur, Feb 2024).** The paper covers 36,538 retail traders and finds they lose money in aggregate, with a left-skewed distribution of outcomes. — [CFTC OCE Staff Paper](https://www.cftc.gov/sites/default/files/2024-02/Retail_Traders_Futures_V2_website_ada.pdf) (search excerpt)
- **Individual currency traders (Abbey & Doukas).**
  - In the 2012 *Journal of Portfolio Management* paper, technical analysis was "negatively associated with performance."
  - The 2015 *Journal of International Money and Finance* paper, using the same 428 accounts, finds positive abnormal returns that are eroded by transaction costs.

  — [Abbey & Doukas working paper (PDF)](https://www.efmaefm.org/0DOUKAS/publications/pdf/IsTechnicalAnalysisProfitable_12-14-2011.pdf); [RePEc JIMF 2015](https://econpapers.repec.org/RePEc:eee:jimfin:v:56:y:2015:i:c:p:158-177) (search excerpts; **VERIFY**)
- **Retail FX versus random trading.** A retail-FX paper found "little if any evidence that retail FX traders, when viewed as a group, are achieving results better than that from random trading." — ["The Retail FX Trader: Rising Above Random" (PDF mirror on mql5)](https://c.mql5.com/forextsd/forum/210/The%20Retail%20FX%20Trader%20-%20Rising%20Above%20Random.pdf) (author and venue not confirmed; **VERIFY**)
- **France (AMF).** A study of 14,799 retail clients reportedly found that more trades went with bigger losses. This comes only from a secondary blog. — [Tradoshi blog](https://tradoshi.com/en/blog/scalping-strategy) (secondary, **PROMO**, **VERIFY** against the AMF report)
- No regulator or peer-reviewed study was found that measures retail CFD/forex profitability directly by holding period. The closest evidence concerns trade frequency and costs. — (search summary, [Enlightened Stock Trading compilation](https://enlightenedstocktrading.com/what-percentage-of-traders-lose-money/))

### Inferences
- **The cost is the expected loss.** With no edge, a trade's expected P&L equals minus the round-trip cost. In R terms that is −c/S, where c is the cost and S the stop.
  - The placebo matches this from a $3 stop upward (−0.084R measured versus −0.10R theoretical).
  - For a strategy to be worth trading, its true edge before costs must be clearly larger than c/S. At a $1.50 stop and $0.30 cost that is 0.20R per trade, which is very large. At $5 it is 0.06R; at $10 it is 0.03R.
- **Holding time follows the stop size.** Median minutes to SL/TP in this sample:

  | Stop | Median minutes to SL/TP |
  |---|---|
  | $1.50 | under 1 |
  | $3 | 3–5 |
  | $5 | 8–15 |
  | $10 | 30–50 |

  A $1.50 stop on M1 is decided within the same minute by noise, and a single 1-minute bar (median $1.82) is larger than the stop.
- **Session choice does not escape the cost.** Asia and the overlap have similar 5-minute ranges ($5.30) in this sample, but Asia is reported to carry wider spreads. Measured against range, cost is lowest in the overlap and highest in the pre-rollover hour: $0.30 is 14% of the $2.09 median 5-minute range there, plus wider spreads.
- **Volatility regime matters.** This sample was high-volatility. In a quieter month, a 1-minute range of about $0.60–$0.90 would make $0.30 equal to 33–50% of a median 1-minute bar, so M1 scalping is even less viable.
- **What the outcome studies imply.** The Brazil and Taiwan studies cover markets with much lower costs relative to moves than a $0.30 spread on 0.01 lot. They still show that fewer than 1–3% of day traders are reliably profitable. The base rate a beginner should assume is "no edge until proven".

### Gaps
- No study was found that splits retail CFD/FX profitability by holding time (seconds/minutes versus hours/days). The AMF frequency result is secondhand.
- The Twelve Data feed is a composite mid; true broker bid/ask, spread variation within each minute, and stop slippage are not in the data.
- 1-minute bars cannot resolve the order of SL and TP inside one bar for stops under about $3. Tick data, for example from the broker's MT5 real ticks, is needed for those sizes.

## 3. Minimum sensible stop and target sizes relative to cost, and break-even win rates after costs

### Takeaway
With S the chart stop distance, T the chart target distance and c the round-trip cost:
- Break-even win rate = (S + c) / (S + T).
- The net result is +(T − c) on a win and −(S + c) on a loss.

At the $0.30 cost:
- A 1:1 trade with a $1.50 stop needs 60% winners; with a $3 stop it needs 55%.
- A 1:2 trade with a $3 stop needs 36.7%.

Keeping cost at or below 10% of the stop means a stop of at least $3.00 at $0.30 cost, or $6.00 at a $0.60 stress cost.

### Cited Findings
**Break-even win rate (S + c)/(S + T) at costs of $0 / $0.30 / $0.60 (Own calc.):**

| Stop S | 1:1 | 1:1.5 | 1:2 | Cost ÷ stop ($0.30 / $0.60) |
|---|---|---|---|---|
| $1.50 | 50.0 / 60.0 / 70.0% | 40.0 / 48.0 / 56.0% | 33.3 / 40.0 / 46.7% | 20% / 40% |
| $2.00 | 50.0 / 57.5 / 65.0% | 40.0 / 46.0 / 52.0% | 33.3 / 38.3 / 43.3% | 15% / 30% |
| $3.00 | 50.0 / 55.0 / 60.0% | 40.0 / 44.0 / 48.0% | 33.3 / 36.7 / 40.0% | 10% / 20% |
| $5.00 | 50.0 / 53.0 / 56.0% | 40.0 / 42.4 / 44.8% | 33.3 / 35.3 / 37.3% | 6% / 12% |
| $10.00 | 50.0 / 51.5 / 53.0% | 40.0 / 41.2 / 42.4% | 33.3 / 34.3 / 35.3% | 3% / 6% |

— Own calc. (standard expectancy algebra)

- **Cost sensitivity in practice.** An MQL5 forum poster reported that an EA profitable at a fixed 10-point spread became "a slow loser" under variable spread, and treats a large fixed-versus-variable gap as a sign the strategy is too spread-sensitive. — [MQL5 forum, MT5 backtesting spread](https://www.mql5.com/en/forum/212322/page2) (forum anecdote, **VERIFY**)
- **Placebo check.** The random-entry results in section 2 match the break-even algebra. At a $3 stop and $0.30 cost, a no-edge 1:1 trade wins 45.7% of the time against a 55% break-even. — Own calc. from [Twelve Data](https://twelvedata.com)

### Inferences
**Worked arithmetic for this account (balance $159.34, 0.01 lot, $0.30 spread):**
- **Stop $1.50, target $1.50.** Win +$1.20, loss −$1.80. Break-even 60%. Cost is 20% of the stop. A no-edge entry wins about 40–43% and loses about $0.30 per trade, roughly −0.14 to −0.20R.
- **Stop $3.00, target $4.50 (1:1.5).** Win +$4.20, loss −$3.30 (2.07% of balance). Break-even 44%. Cost is 10% of the stop.
- **Stop $4.48, target $8.96 (1:2).** Win +$8.66, loss −$4.78 (3.0% of balance). Break-even 35.6%. Cost is 6.7% of the stop.
- **Stop $10, target $20.** Win +$19.70, loss −$10.30 (6.5% of balance). Cost is only 3% of the stop, but the risk is far too large for a $159 account (see section 4).

**Minimum stop and target rules:**
- Require cost ≤ 10% of the stop at base cost, so stop ≥ $3.00 at $0.30. The strategy should also stay profitable at stress cost ($0.60, which is 20% of a $3 stop).
- Stops of $2.00–$2.99 (cost 10–15% of stop) are marginal. Stops under $2.00 should be rejected outright for this cost level.
- Targets: at least 1.5 × stop, so at least $4.50 with a $3 stop, unless out-of-sample tests show a reliably high win rate. A 1:1 trade with a $3 stop needs 55% winners after costs just to break even.
- Holding time: in this volatility regime a $3–$4.50 stop resolves in a median of about 3–8 minutes. That is short-horizon trading on M1/M5 execution, but signals need to come from at least M5 structure, not M1 noise.

### Gaps
- No published source specifies a "cost ≤ X% of stop" rule. The 10% threshold is a design choice derived from the break-even table and the placebo, not an industry standard.

## 4. Risk of ruin, drawdown and sizing for $159.34 at the 0.01-lot minimum

### Takeaway
At the 0.01-lot minimum, the dollar risk is fixed by the stop: risk = stop + cost. The account therefore cannot do true fixed-fractional sizing.
- A 1% risk budget ($1.59) allows only a $1.29 stop, which is not cost-viable.
- 2% ($3.19) allows $2.89; 3% ($4.78) allows $4.48.
- Any stop wider than about $4.50 means risking more than 3% per trade.

Monte Carlo over 300 trades shows how thin the margin is:
- At a 50% win rate with 1:1, drawdowns of 50% or more are likely (73–78% of paths).
- At 45% with 1:1.5 and a $3 stop, a 25% or larger drawdown occurs in 68% of paths even though expectancy is slightly positive.
- Only clearly positive setups (for example 40–45% winners at 1:2) keep the probability of a 50% drawdown low.

Expect losing streaks of 5–8 trades.

### Cited Findings
**Dollar risk at 0.01 lot, including the $0.30 cost (Own calc.):**

| Stop | Loss incl. cost | % of $159.34 | Losses to −10% | Losses to −25% | Losses to −50% |
|---|---|---|---|---|---|
| $1.50 | $1.80 | 1.13% | 9 | 23 | 45 |
| $2.00 | $2.30 | 1.44% | 7 | 18 | 35 |
| $2.88 | $3.18 | 2.00% | 6 | 13 | 26 |
| $3.00 | $3.30 | 2.07% | 5 | 13 | 25 |
| $4.48 | $4.78 | 3.00% | 4 | 9 | 17 |
| $5.00 | $5.30 | 3.33% | 4 | 8 | 16 |
| $7.00 | $7.30 | 4.58% | 3 | 6 | 11 |
| $10.00 | $10.30 | 6.46% | 2 | 4 | 8 |
| $15.00 | $15.30 | 9.60% | 2 | 3 | 6 |

— Own calc.

**Maximum chart stop for a risk budget (Own calc.):**

| Risk budget | Dollars | Max stop at c = $0.30 | Max stop at c = $0.60 |
|---|---|---|---|
| 1.0% | $1.59 | $1.29 | $0.99 |
| 1.1% | $1.75 | $1.45 | $1.15 |
| 2.0% | $3.19 | $2.89 | $2.59 |
| 3.0% | $4.78 | $4.48 | $4.18 |

— Own calc.

**Monte Carlo (Own calc.).**
- Setup: 20,000 paths of 300 trades each with fixed dollar risk. Win = S·RR − $0.30; loss = S + $0.30. "Ruin" means equity falls below the cost of one more stop. Selected rows:

| Stop | R:R | Win rate | E[$/trade] | P(DD ≥ 25%) | P(DD ≥ 50%) | P(ruin) | Median final equity |
|---|---|---|---|---|---|---|---|
| $1.50 | 1:1 | 50% | −$0.30 | 99% | 73% | 0.5% | $69 |
| $1.50 | 1:1 | 55% | −$0.15 | 75% | 13% | 0% | $114 |
| $1.50 | 1:1.5 | 50% | +$0.07 | 15% | 0% | 0% | $182 |
| $1.50 | 1:2 | 40% | $0.00 | 44% | 4% | 0% | $159 |
| $2.88 | 1:1 | 55% | −$0.01 | 65% | 15% | 0.2% | $156 |
| $2.88 | 1:1.5 | 45% | +$0.06 | 68% | 17% | 0.4% | $177 |
| $2.88 | 1:2 | 40% | +$0.28 | 52% | 8% | 0.1% | $242 |
| $2.88 | 1:2 | 45% | +$0.71 | 11% | 0% | 0% | $372 |
| $4.48 | 1:1 | 50% | −$0.30 | 98% | 78% | 27% | $69 |
| $4.48 | 1:1.5 | 40% | −$0.30 | 99% | 81% | 34% | $69 |
| $4.48 | 1:2 | 35% | −$0.08 | 97% | 67% | 21% | $137 |
| $4.48 | 1:2 | 40% | +$0.60 | 66% | 15% | 0.9% | $338 |
| $4.48 | 1:2 | 45% | +$1.27 | 24% | 1% | 0% | $540 |

— Own calc.

**Losing streaks.** Probability of at least k consecutive losses somewhere in 100 trades (Own calc., exact recursion):

| Win rate | k = 4 | k = 5 | k = 6 | k = 8 | k = 10 |
|---|---|---|---|---|---|
| 35% | 100% | 100% | 96% | 69% | 37% |
| 45% | 99% | 92% | 73% | 31% | 10% |
| 55% | 92% | 65% | 36% | 8% | 2% |

— Own calc.

**Kelly fraction f\* = p − (1 − p)/b,** where b = net win ÷ net loss, with a $3 stop and $0.30 cost (Own calc.):

| Win rate, R:R | b | Full Kelly | Half-Kelly | Half-Kelly in dollars |
|---|---|---|---|---|
| 55%, 1:1 | 0.82 | 0 (no edge) | 0 | $0 |
| 50%, 1:1.5 | 1.27 | 10.7% | 5.4% | $8.54 |
| 45%, 1:2 | 1.73 | 13.2% | 6.6% | $10.48 |
| 40%, 1:2 | 1.73 | 5.3% | 2.6% | $4.19 |

Kelly assumes p is known exactly. With 100 trades, p is uncertain by about ±10 percentage points (95% CI; see section 5), which can turn Kelly negative. — Own calc. (Kelly formula)

- **Small accounts in the data.** CFD client data link "low equity and high used margin-to-equity ratios" to worse holding-period returns. — [Peshev 2021 (PDF)](https://www.iki.bas.bg/Journals/EconomicStudies/2021/2021-4/3_Peshev.pdf) (search excerpt)

### Inferences
- **Fixed dollar risk, not fixed fraction.** At the minimum lot the account cannot scale risk down after losses. Every stop costs its full dollar amount whatever the balance, so drawdowns compound faster in percentage terms as the balance shrinks.
  - The usable stop window is $3.00 (the cost floor) to $4.48 (the 3% cap), which means risking 2.1–3.0% per trade.
  - The commonly advised 1% risk is mathematically impossible with a cost-viable stop at this balance.
  - Only at about $330 equity does a $3 stop fit inside 1% risk ($3.30). Going from 0.01 to 0.02 lot at 2% risk with a $3 stop needs about $330; at 1% it needs about $660.
- **Wide stops do not fit.** A $10 structure stop (common for M15/H1 order blocks) costs 6.5% per loss: 4 losses take 25% of the account and 8 take 50%. Wide-stop signals should be skipped, not taken at 0.01 lot.
- **Suggested daily, weekly and drawdown limits:**
  - **Per day:** stop after 2 losing trades or −$8 (about 5%), whichever comes first. At 45% wins a 5-loss streak is 92% likely within 100 trades, so a daily stop keeps a streak from becoming a single-day 15% hole.
  - **Per week:** −$16 (10%) halts trading for the week.
  - **From the starting balance:** −25% (about $40, equity about $119) halts live trading and returns to demo and review.
- **Hidden leverage.** A 0.01-lot position is about $3,600 of notional on $159. The median daily range in this sample ($129) equals 81% of the account. A stop is mandatory on every order, and holding a position overnight or through news without one can wipe out the account.
- **Cent accounts.** If the user's broker offers a cent account or sub-0.01 lot sizes on gold (unverified; not researched here), that is the only way to get true 1% fixed-fractional risk with a $3–$5 stop at this balance.

### Gaps
- No academic or regulatory source gives risk-of-ruin tables specific to retail CFD accounts under $200. The tables above are my simulations under independent, identically distributed trade outcomes. Real trade outcomes cluster, so true drawdowns are likely worse.
- Brokers' stop-out levels (margin call and stop-out percentages) were not researched. They do not bind at 1:500 for 0.01 lot but would at low leverage.

## 5. How an intraday strategy should be evaluated honestly

### Takeaway
Treat any backtest result as overfit until it survives five checks:
1. Out-of-sample or walk-forward testing with walk-forward efficiency of at least 50%.
2. A random-entry (placebo) control using the same exits and costs.
3. Enough trades for the edge to be at least 2–3 standard errors above zero.
4. A multiple-testing haircut: t ≥ 3 (Harvey-Liu-Zhu), the deflated Sharpe ratio (Bailey & López de Prado), or White's Reality Check.
5. Bid/ask fill modelling with variable spreads, followed by a forward demo test.

A small edge needs a lot of data:
- +0.09R per trade (about 60% wins at 1:1 or 40% at 1:2 after costs) needs about 400–900 trades to reach t = 2 and 860–1,950 to reach t = 3.
- 100 trades pin the win rate down only to about ±10 percentage points (95% CI).

### Cited Findings
**Multiple testing and overfitting:**
- **Harvey, Liu & Zhu (*Review of Financial Studies* 2016).** "a newly discovered factor needs to clear a much higher hurdle, with a t-statistic greater than 3.0". The authors argue that most claimed research findings in financial economics are likely false. A later NBER paper by Harvey, Sancetta and Zhao says researchers should use "a t-statistic cutoff of at least 3.0." — [NBER w20592](https://www.nber.org/papers/w20592); [NBER w34898 (PDF)](https://www.nber.org/system/files/working_papers/w34898/w34898.pdf) (search excerpts)
- **Deflated Sharpe ratio (Bailey & López de Prado 2014).** The DSR corrects for selection bias under multiple testing and for non-normal returns: "Failing to account for the number of trials behind a discovery produces overly optimistic performance expectations." — [SSRN 2460551](https://papers.ssrn.com/abstract=2460551) (SSRN unreachable from this session; wording from search excerpt, **VERIFY**)
- **Backtest overfitting (Bailey, Borwein, López de Prado & Zhu, *Notices of the AMS* 2014, "Pseudo-Mathematics and Financial Charlatanism").**
  - "high performance is easily achievable after backtesting a relatively small number of alternative strategy configurations"; "The higher the number of configurations tried, the greater is the probability that the backtest is overfit."
  - They propose MinBTL, a minimum backtest length as a function of the number of trials, and find that under memory effects overfitting leads to negative expected out-of-sample returns, not zero.

  — [Paper PDF (carmamaths.org)](https://carmamaths.org/jon/backtest.pdf); [WMU ScholarWorks record](https://scholarworks.wmich.edu/math_pubs/40/) (search excerpts)
- **MinBTL formula.** One secondary source renders MinBTL ≈ 2 ln N / E[max]², where N is the number of trials. It notes that MinTRL (minimum track record length) does not depend on the number of trials, while MinBTL does. — [arXiv 2608.23808](https://arxiv.org/pdf/2608.23808) (secondary; **VERIFY** formula against the original)
- **White's Reality Check (Sullivan, Timmermann & White, *Journal of Finance* 1999).** The method tests the best of many rules against the full universe of rules tried, using a bootstrap. The paper applies it to 26 Brock-Lakonishok-LeBaron rules (extended to a larger universe) on 100 years of DJIA data, plus a 1987–1996 out-of-sample check. — [RePEc JF 1999](https://econpapers.repec.org/RePEc:bla:jfinan:v:54:y:1999:i:5:p:1647-1691); [FMG discussion paper 303 (PDF)](https://www.fmg.ac.uk/sites/default/files/2020-11/dp303.pdf) (search excerpts; result details **VERIFY**, see Gaps)

**Walk-forward testing:**
- TradeStation's Walk-Forward Optimizer compares annualized in-sample and out-of-sample returns and treats "a Walk-Forward Efficiency of 50% or more" as the rule of thumb for success. Secondary sources attribute the 50% threshold to Pardo, *Design, Testing and Optimization of Trading Systems*. — [TradeStation WFO help](https://help.tradestation.com/09_01/tswfo/topics/walk-forward_summary_out-of-sample.htm); [Backtrex, Walk Forward Efficiency Ratio](https://backtrex.com/en/blog/walk-forward-efficiency-ratio-thresholds) (search excerpts; **PROMO** for the Backtrex tool)

**Random-entry baseline:**
- Retail FX traders as a group show "little if any evidence" of beating random trading, which supports random-entry controls as the null benchmark. — ["The Retail FX Trader: Rising Above Random"](https://c.mql5.com/forextsd/forum/210/The%20Retail%20FX%20Trader%20-%20Rising%20Above%20Random.pdf) (**VERIFY**)
- My placebo (section 2) gives the no-edge baseline directly: mean ≈ −c/S per trade with the same stop, target and cost. — Own calc. from [Twelve Data](https://twelvedata.com)

**Realistic fill modelling in MT5:**
- MetaTrader 5's tester has an "Every tick based on real ticks" mode. In that mode the tester uses the broker's recorded bid/ask, so variable spread is included. "You can't adjust MT5 strategy tester's spread, because it downloads tick data from your broker server." History quality "should be at 99-100%." — [MetaTrader 5 help, tick generation](https://www.metatrader5.com/en/terminal/help/algotrading/tick_generation); [MQL5 forum thread](https://www.mql5.com/en/forum/212322/page2) (forum excerpts, **VERIFY**)

**Statistical precision (Own calc.):**

Standard error of the win rate:

| Trades | 1 SE at p = 0.5 | 95% CI |
|---|---|---|
| 30 | ±9.1 pp | ±17.9 pp |
| 50 | ±7.1 pp | ±13.9 pp |
| 100 | ±5.0 pp | ±9.8 pp |
| 200 | ±3.5 pp | ±6.9 pp |
| 400 | ±2.5 pp | ±4.9 pp |
| 1,000 | ±1.6 pp | ±3.1 pp |

Trades needed for the mean net R to sit t standard errors above zero, n = (t·σR/μR)², with a $3 stop and $0.30 cost:

| Setup | μR (net) | σR | n for t = 2 | n for t = 3 |
|---|---|---|---|---|
| 60% wins, 1:1 | +0.091 | 0.89 | 384 | 864 |
| 40% wins, 1:2 | +0.091 | 1.34 | 864 | 1,944 |
| 45% wins, 1:1.5 | +0.023 | 1.13 | 9,900 | 22,275 |
| 55% wins, 1:1 | 0.000 | 0.90 | never | never |

- With 200 out-of-sample trades and σR ≈ 1.1, the standard error of mean R is about 0.08R, so mean net R must be at least +0.16R for t = 2 and +0.23R for t = 3. With 500 trades the hurdles are +0.10R and +0.15R. — Own calc.

### Inferences
- The protocol below is my synthesis of the cited sources: the multiple-testing literature, Pardo-style walk-forward, and placebo logic.
  1. Freeze the rules in writing. Log every variant tried; N is needed for the deflated Sharpe ratio or the t ≥ 3 hurdle.
  2. Optimize on at most 60–70% of the data. Then run either a single untouched out-of-sample block covering the most recent 6–12 months, or rolling walk-forward with at least 4 folds.
  3. Compare against 1,000 random-entry runs with identical session filter, stop, target, time exit and costs. The strategy's mean net R must exceed the placebo's 95th percentile.
  4. Re-run at stress cost (2× spread plus slippage). The edge must stay at or above zero.
  5. Forward-test on demo for at least 50–100 trades with live spreads. The forward win rate must fall inside the backtest's 95% CI, and mean R must be above zero.
- **Why intraday SMC/ICT-style rules overfit easily.** Order block, FVG and liquidity rules have many free parameters: swing length, displacement threshold, session window, entry retracement level, stop buffer and target choice. Ten binary choices already give 1,024 variants. Results from forum or YouTube examples showing 20–50 trades carry no statistical weight; with 30 trades the 95% CI on win rate is ±18 percentage points.

### Gaps
- I could not open the Sullivan-Timmermann-White paper to confirm its result. My recollection, unverified, is that the best rule looked significant on 1897–1986 data even after the Reality Check, but did not outperform in 1987–1996.
- I could not confirm the commonly cited "Pseudo-Mathematics" example that with 5 years of daily data no more than about 45 independent configurations should be tried. This is from memory; **VERIFY** against [the paper](https://carmamaths.org/jon/backtest.pdf).
- No source was found giving an industry-standard minimum trade count for intraday strategies. The thresholds here are derived from standard-error arithmetic.

## 6. Philippine context for retail forex/CFD trading

### Takeaway
The Philippine SEC has repeatedly warned the public against online forex/CFD trading through foreign platforms that are not registered or licensed in the Philippines. It has named large retail brokers: OctaFX and MiTrade (2023), XM (2024), and Exness and HFM (January 2026). It also warns that money sent abroad to unlicensed platforms may be unrecoverable.

### Cited Findings
- **2018 advisory.** The SEC "urged the public to stop engaging in foreign exchange trading and similar activities", calling them illegal in the Philippines. It said the electronic platforms were "allegedly foreign-registered and accessible anywhere in the Philippines through the internet." — [Philstar, 5 Nov 2018](https://www.philstar.com/business/2018/11/05/1865871/sec-urges-public-stop-engaging-fx-trading) (search excerpt)
- **2019 posting.** An SEC page dated 11 November 2019 carries similar wording. It describes forex, commodity futures, contracts for difference and similar derivatives as highly volatile and high-risk, and cites brokers' non-registration. — [SEC advisory, 11 Nov 2019](https://sec.gov.ph/?p=31412) (search excerpt; **VERIFY** exact wording)
- **2021 advisory.** A September 2021 advisory covered unregistered "Foreign Currency (Forex) Brokers and Exchanges" and urged the public to "#CheckWithSEC". — [SEC advisory, 12 Sep 2021](https://sec.gov.ph/?p=98679); [Manila Bulletin, 13 Sep 2021](https://mb.com.ph/2021/9/13/sec-warns-about-dealing-with-foreign-firms-online) (search excerpts)
- **Named brokers:**
  - XM (2024): "not authorized to sell or offer securities" in the Philippines; promoters face possible criminal liability. — [SEC advisory against XM (PDF)](https://www.sec.gov.ph/wp-content/uploads/2024/04/2024Advisory-Against-XM.pdf)
  - OctaFX (2023): similar advisory. — [SEC advisory against OctaFX (PDF)](https://www.sec.gov.ph/wp-content/uploads/2023/11/2023Advisory-against-OctaFX.pdf)
  - MiTrade (2023): similar advisory. — [SEC advisory against MiTrade (PDF)](https://www.sec.gov.ph/wp-content/uploads/2023/11/2023Advisory-against-MiTrade.pdf)
  - Exness and HFM (January 2026): flagged for letting users trade unregistered investment products without Philippine registration; HFM was described as offering CFDs on currencies, bonds, metals and indices. — [Manila Bulletin, 8 Jan 2026](https://mb.com.ph/2026/01/08/exness-hfm-flagged-by-sec-for-unlicensed-trading)

  (all search excerpts)
- **Legal basis and recovery risk.** SEC advisories cite Section 32 of the Securities Regulation Code, which bars the use of unregistered exchanges. The SEC notes that with offshore unlicensed platforms, investors risk not getting their money back once funds leave the country. — [SEC search listing](https://www.sec.gov.ph/?s=crypto); [SEC advisory page](https://sec.gov.ph/?p=101458) (search summary; **VERIFY** citation details)

### Inferences
- A $159 account trading 0.01-lot gold at high leverage is, almost by construction, held at an offshore entity: EU-style 20:1 gold leverage would require about $180 margin per 0.01 lot. For a Philippine resident such an account sits outside Philippine regulatory protection.
- Practical implications:
  - Keep the account small.
  - Withdraw profits periodically.
  - Expect no local recourse in disputes about slippage, spread spikes or requotes.
  - Keep your own trade and spread logs as evidence.

### Gaps
- I did not find whether any entity is currently licensed by the Philippine SEC or BSP to offer retail spot-FX/CFD trading. The tax treatment of offshore CFD gains for Philippine residents was not researched.

## Rules for the backtest and the signals

### Takeaway
For a $159.34 account at 0.01 lot with a $0.30 spread, the only cost-viable and risk-tolerable window is:
- stop $3.00–$4.48, target at least 1.5 × stop;
- signals from M5 or higher structure, trades lasting minutes to about an hour;
- risk of $3.30–$4.78 per trade (2.1–3.0%);
- a 2-loss or −$8 daily stop.

A strategy earns live signals only after it beats a random-entry placebo out of sample:
- by at least t = 2, or t = 3 if many variants were tried;
- over at least 200 out-of-sample trades;
- while staying non-negative at stress costs;
- and then confirms on demo.

### Cited Findings
- **Cost algebra and placebo baseline (−c/S per no-edge trade).** — Own calc. (sections 2–3) from [Twelve Data](https://twelvedata.com)
- **Typical, rollover and news spreads.** Typical $0.10–$0.35; rollover $0.80–$2.00+; news $0.80–$3.00+. — [FXNX](https://fxnx.com/en/blog/xauusd-spread-mt5-typical-peak-session-averages) (**PROMO**, **VERIFY**); [ForTraders](https://fortraders.com/blog/how-news-events-impact-forex-and-indices-markets) (**PROMO**, **VERIFY**)
- **Raw-account commission.** $7 per lot round turn = $0.07 per 0.01 lot. — [Blueberry](https://intercom.help/blueberry-global/en/articles/12025411-raw-account-commissions); [Pepperstone](https://pepperstone.com/en/go/trade-gold-on-razor)
- **t ≥ 3 hurdle.** — [Harvey, Liu & Zhu](https://www.nber.org/papers/w20592)
- **Deflated Sharpe ratio and MinBTL.** — [Bailey & López de Prado](https://papers.ssrn.com/abstract=2460551); [Bailey et al. 2014](https://carmamaths.org/jon/backtest.pdf)
- **Walk-forward efficiency ≥ 50%.** — [TradeStation](https://help.tradestation.com/09_01/tswfo/topics/walk-forward_summary_out-of-sample.htm)
- **MT5 real-tick testing uses the broker's bid/ask.** — [MetaTrader 5 help](https://www.metatrader5.com/en/terminal/help/algotrading/tick_generation); [MQL5 forum](https://www.mql5.com/en/forum/212322/page2)
- **Base rates: fewer than 1–3% of day traders reliably profitable; 74–89% of CFD accounts lose.** — [Barber et al. 2014](https://ideas.repec.org/a/eee/finmar/v18y2014icp1-24.html); [ESMA](https://www.esma.europa.eu/sites/default/files/library/esma35-43-1135_notice_of_pi_decisions_on_cfds_and_binary_options.pdf)

### Inferences
These rules are recommendations derived from the findings above; they are not quoted from any source.

**A. Cost model (applied to every simulated trade)**
- **Fills.**
  - Longs enter at the ask (bid + spread) and exit at the bid; shorts the reverse. SL/TP trigger on the bid for longs and the ask for shorts. MT5 charts show the bid, so add the spread to short stops.
  - Entry is at the next bar's open after the signal bar closes, never at the signal bar's close or at an intrabar price that would require lookahead.
  - If SL and TP both fall inside one bar, count the SL. For stops under $5, use M1 bid/ask or MT5 "every tick based on real ticks" data.
- **Base cost.**
  - Spread $0.30, plus $0.05 slippage on market entries and on stop exits, for a total of about $0.40 per round trip on stop-outs and $0.35 on target exits.
  - Asia (23:00–07:00 UTC): spread $0.40.
  - Raw-account variant: measured raw spread + $0.07 commission + the same slippage.
- **Stress cost.**
  - Spread $0.60 everywhere; stop slippage $0.20.
  - Rollover window (21:30–23:30 UTC in US winter, 20:30–22:30 UTC in summer; 05:30–07:30 / 04:30–06:30 PHT): spread $1.50.
  - From 2 minutes before to 5 minutes after NFP, CPI or FOMC: spread $2.00 and stop slippage $1.00. Gaps fill at the first available price.
- **Required results.** The strategy must show positive net expectancy at base cost, and net expectancy of at least zero at stress cost.
- **Swaps.** None, provided every trade is force-closed by 21:45 UTC in winter (20:45 UTC in summer). Model the triple swap if the rules ever hold positions through Wednesday's rollover.

**B. Minimum stop, target and holding time**
- **Stop at least $3.00**, so cost is 10% or less of the stop at base. Reject any signal with a stop under $3.00; never take a stop under $2.00.
- **Stop at most (0.03 × equity) − $0.30**, which is $4.48 at $159.34. Signals with wider stops are shown as "too wide for account" and not traded, never taken with a "mental" stop.
- **Target at least 1.5 × stop** (net payoff ratio at least 1.27). Every signal label displays its break-even win rate, (S + c)/(S + T).
- **Signal timeframe M5 or higher;** M1 is used only to time execution. Expected holding is about 3–60 minutes. Time exit at 120 minutes, or 15 minutes before rollover, whichever comes first.
- **No new entries:**
  - in the rollover window;
  - from 15 minutes before to 15 minutes after tier-1 US releases;
  - when the live spread exceeds $0.45 (1.5 × typical).

**C. Risk limits ($159.34, 0.01 lot)**

| Limit | Value | Action |
|---|---|---|
| Per trade | $3.30–$4.78 (2.1–3.0%); hard cap 3% of current equity | Skip the signal |
| Max open positions | 1 | — |
| Per day | 2 losing trades or −$8 (about 5%), whichever first | Stop for the day |
| Per week | −$16 (10%) | Stop for the week |
| Total drawdown | −25% from start (equity about $119) | Stop live trading; return to demo and re-validate |
| Lot size | 0.01 only | Do not raise to 0.02 until equity ≥ $330 (2% rule with a $3 stop) |

**D. Evidence thresholds before signals are trusted**
1. **Data.** At least 2 years of M1 bid/ask or real-tick XAUUSD, preferably 2024–2026, so both calm and high-volatility regimes are covered. Use the broker's own history where possible.
2. **Sample size.** At least 500 trades in total and at least 200 in out-of-sample or walk-forward test segments. Results built on fewer than 100 trades are anecdotes.
3. **Out-of-sample design.** The parameters stay frozen before the out-of-sample segment, which must be the most recent 6–12 months. Alternatively, rolling walk-forward with at least 4 folds, where:
   - walk-forward efficiency (OOS annualized return ÷ IS annualized return) is at least 50%;
   - at least 3 of 4 out-of-sample folds have net R above zero.
4. **Significance.** Out-of-sample mean net R must reach t ≥ 2.0 if 5 or fewer variants were tried. If more variants were tried (all variants are logged), it must reach t ≥ 3.0, or a deflated Sharpe ratio probability of at least 0.95.
   - Guide: with 200 out-of-sample trades and σR ≈ 1.1, mean net R must be at least +0.16R for t = 2 and +0.23R for t = 3.
5. **Placebo.** The strategy's out-of-sample mean net R must exceed the 95th percentile of 1,000 random-entry runs with the same session filter, stop/target rule, time exit and costs. The placebo mean should come out near −c/S; if it does not, the simulator has a bug.
6. **Cost robustness.** Net expectancy must be at least zero at stress cost. Profit factor must be at least 1.2 at base cost.
7. **Win-rate sanity.** The out-of-sample win rate must exceed the break-even rate (S + c)/(S + T) by at least 2 standard errors. With 200 trades that is about 7 percentage points above break-even.
8. **Forward test.** At least 50–100 demo trades (or about 2 months) on the same broker, logging the live spread and slippage on every trade. The forward win rate must fall within the backtest's 95% CI, forward mean net R must be above zero, and the measured average cost must not exceed the base model. Only then trade live at 0.01 lot under section C.
9. **Kill switch.** Live mean R below zero after 50 trades, or a drawdown beyond the backtest's 95th-percentile maximum drawdown, means stop and re-validate.

### Gaps
- All spread levels in the cost model are blog or vendor figures (**PROMO**, **VERIFY**). The user's own broker spreads and slippage should replace them after 1–2 weeks of logging.
- The stop and risk window ($3.00–$4.48) is specific to $159.34 and $0.30. It moves with equity (the upper bound is 0.03 × equity − cost) and with the measured spread (the lower bound is about 10 × cost).
- The range and placebo statistics come from 13 high-volatility trading days of a composite feed. A 2024–2026 broker-feed study is needed to confirm session ranges and holding times across regimes.
