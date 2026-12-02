# Source-video verification, part 1 of 2: eight YouTube videos vs the XAUUSD SMC strategy documents

Scope: videos RjR2kTErlq4, n0twdDnSJRQ, 1NQ5U9CHL-4, TUke1NybhrM, 9ENIonag6N8, Xa2fB097ajs, -FgLuB67STc, f5P3jnPzFZg. Research date: 1 Dec 2026.

**Read this first: method and access limits**
- **YouTube itself could not be reached from this session.** `www.youtube.com` (watch page and oEmbed) failed: the WebFetch DNS lookup returned ENOTFOUND, and curl got `403 agent proxy: no rule or network setting allows this host`. The transcript and metadata mirrors tried (`noembed.com`, `youtubetranscript.com`, `videohighlight.com`, `www.trancy.org`) failed the same way. To verify the videos directly, `www.youtube.com` and a transcript host must be allowed in the session's network settings.
- **So no transcript, description, chapter list, upload date or length was read first-hand.** What exists falls into two groups:
  1. Web-search index entries. These are search-engine metadata (title, sometimes author or date). They are second-hand, and the search tool's summariser can be wrong.
  2. The transcript quotes inside **Course 2**, file `/root/.claude/uploads/af2dfee5-ddd5-505b-a56f-11a77c7df5b4/cbea99fb-SMC_liquidity_and_market_structure_course.md` (cited below as **C2**, with lesson numbers). Course 2 was written from transcripts the user supplied. Its quotes cover only five of the eight videos, and I could not re-check them against the videos. **Every timestamped quote below is "as quoted in C2" and should be treated as VERIFY until checked against the video.**
- The other strategy documents are cited as:
  - **v4** = `/root/.claude/uploads/af2dfee5-ddd5-505b-a56f-11a77c7df5b4/204a694f-XAUUSD_SMC_unified_strategy_v4.md`
  - **v3** = `/root/.claude/uploads/af2dfee5-ddd5-505b-a56f-11a77c7df5b4/0f0e45f9-XAUUSD_M5_strategy.md`
  - **REL** = `/root/.claude/uploads/af2dfee5-ddd5-505b-a56f-11a77c7df5b4/4a40eaad-XAU_SMC_unified_strategy_reliability.md`
- **Three of the eight videos (Xa2fB097ajs, -FgLuB67STc, f5P3jnPzFZg) are about volume profile and supply and demand.** No strategy document on disk cites them by ID. They are most likely Course 3 sources, but the Course 3 document (`SMC Course 3 volume profile and supply demand.md`, listed in the v4 prompt) is not on disk. Their rules therefore cannot be compared beyond their titles.

---

## Q1. Identity of each video: title, channel, upload date, length, topic, transcript status

### Takeaway
Seven of the eight titles are now identified from search-index metadata; TUke1NybhrM is not in the search index. Only one channel name is confirmed by metadata, and it is **"Trading Notes" (-FgLuB67STc), not Smart Risk**. The "Smart Risk" attribution of four Course 2 videos rests only on spoken intros quoted in C2. No video length could be read; upload dates exist for three videos only, all second-hand. C2's title for 9ENIonag6N8 conflicts with the search index.

### Cited Findings

| # | ID | Key used in docs | Title (source) | Channel | Upload date | Length | Topic | Transcript available to me |
|---|---|---|---|---|---|---|---|---|
| 1 | RjR2kTErlq4 | **SOF** | "Smart Money Concepts: How I Combine Liquidity Sweeps, FVGs & Order Blocks (Full Strategy)" ([search index](https://www.youtube.com/watch?v=RjR2kTErlq4)). C2 says "title not captured" | Smart Risk per C2 (spoken intro); not confirmed by metadata, VERIFY | VERIFY (not found) | VERIFY. C2 calls the transcript "Complete" and cites up to 12:35 | Higher-timeframe (HTF) sweep → break of structure (BOS) → order block (OB) → lower-timeframe (LTF) market structure shift (MSS) + fair value gap (FVG) 50% limit, or inversion FVG (IFVG) 50% limit | No; C2 quotes only |
| 2 | n0twdDnSJRQ | **ALC** | "Advanced Liquidity Concepts Explained", with the index snippet "Advanced Liquidity Concepts Explained \| Smart Money Trading" ([search index](https://www.youtube.com/watch?v=n0twdDnSJRQ)) | Smart Risk per C2; VERIFY | Index says "about 339 days old" (index date unknown, so roughly early 2026); VERIFY | VERIFY. C2: complete, cites up to 13:52 | Trading range, external vs internal liquidity, sweep types, session sweeps, FVG respect | No; C2 quotes only |
| 3 | 1NQ5U9CHL-4 | **AMS** | "Advanced Market Structure Course (Full Tutorial)" ([search index](https://youtube.com/watch?pp=0gcJCdgAo7VqN5tD&v=1NQ5U9CHL-4)) | Smart Risk per C2; VERIFY | Index summary: "about 1,000+ days old", so roughly 2024 or earlier; VERIFY | VERIFY. C2: transcript truncated at about 14:59 | Major vs internal structure, valid BOS, minor vs major change of character (CHoCH) | No; C2 quotes only |
| 4 | TUke1NybhrM | **TDA** | **Not found in the search index** (an ID search returned unrelated "Tuke" channels) ([search](https://www.youtube.com/channel/UC1UQbP3WeF1ct0hr6AT_xYA)). C2: "Top-down analysis (title not captured)" | Smart Risk per C2: the video names "the Smart Risk top-down analysis technique" (TDA 03:55–04:00); VERIFY | VERIFY | VERIFY. C2: truncated at about 15:00, inside the outro | Weekly → daily → 4H/1H top-down; key levels; supply and demand strength; protected low | No; C2 quotes only |
| 5 | 9ENIonag6N8 | **LTG** | Index: **"Liquidity Concepts Explained: BEST Strategies Revealed"** ([search index](https://www.youtube.com/watch?v=9ENIonag6N8)). **C2: "The BEST 'Liquidity Trading' Guide You'll EVER FIND"**. Conflict; VERIFY (a retitle is possible) | C2: "Not Smart Risk; channel unidentified". Not in the index result | **23 May 2025** per index metadata; VERIFY | VERIFY. C2: truncated at about 12:41, inside the outro | Liquidity above the zone; stacked minor/major demand; blind limit | No; C2 quotes only |
| 6 | Xa2fB097ajs | (Course 3? not cited by ID) | "The BEST Volume Profile Trading Guide You'll EVER FIND" ([search index](https://www.youtube.com/watch?v=Xa2fB097ajs)) | VERIFY (not in the index result) | Index snippet: **15 Sep 2026**; VERIFY | VERIFY | Volume profile (the snippet mentions a gap-down open after a close inside the value area) | No |
| 7 | -FgLuB67STc | (Course 3? not cited by ID) | "How to MASTER Volume Profile Trading in Less Than 15 Minutes And Never GUESS Market Direction Again" ([search index](https://www.youtube.com/watch?v=-FgLuB67STc)) | **"Trading Notes"** (index author field) | **23 Dec 2025** (index metadata) | VERIFY; the title implies under 15 min | Volume profile: Point of Control, value area, volume distribution. Chapters include "Volume profile basics" and "Tradingview profile tools" | No (chapter names only, via index) |
| 8 | f5P3jnPzFZg | (Course 3? not cited by ID) | "Supply and Demand Trading (Beginner to Pro Guide)" ([search index](https://www.youtube.com/watch?v=f5P3jnPzFZg)) | VERIFY | Index: "posted about 17 days ago" (index date unknown, so probably Nov 2026); VERIFY | VERIFY | Identifying high-quality supply and demand zones; buy setups | No |

- C2 says the user supplied six transcripts, RjR2kTErlq4 twice, giving five unique videos. Four are Smart Risk, because three open with "welcome back to another episode of Smart Risk". 9ENIonag6N8 "is not a Smart Risk video… its channel could not be identified". "None of the five uses gold: the examples are USDCHF, EURUSD and unnamed charts" (C2 Lesson 0.1, lines 29–39).
- C2 records which transcripts are cut short (C2 Lesson 0.2):
  - **AMS** "stops just as it starts the bearish change-of-character (CHoCH) section". Its promised "keys and tips for market structure mapping" never appear ([AMS 00:31–00:37, 14:53–14:59](https://www.youtube.com/watch?v=1NQ5U9CHL-4)).
  - **TDA and LTG** are cut inside their sign-off pitches.
- C2 records the commercial content (C2 Lesson 0.3):
  - **ALC:** FundedNext sponsorship ([ALC 06:20–06:56](https://www.youtube.com/watch?v=n0twdDnSJRQ)).
  - **AMS:** BingX promotion ([AMS 05:51–06:32](https://www.youtube.com/watch?v=1NQ5U9CHL-4)) and TraderEdge promotion ([AMS 10:26–10:47](https://www.youtube.com/watch?v=1NQ5U9CHL-4)).
  - **TDA:** Telegram/Discord and membership pitch (14:47–15:00).
  - **SOF:** none.

### Inferences
- **The AMS and TDA transcripts both end at about 15:00.** That looks like a 15-minute cap in the transcript tool, so both videos are probably longer than 15 minutes. Their true lengths are VERIFY.
- **The title formats suggest a shared channel.** Xa2fB097ajs is titled "The BEST … Guide You'll EVER FIND", the same pattern C2 uses for 9ENIonag6N8. Either C2's title for 9ENIonag6N8 is an older or alternate title, or C2 conflated titles. Both videos may come from the same non-Smart-Risk channel; this is unconfirmed.
- **The premise that these videos are "from the channel Smart Risk" holds for at most four of the eight, and none is confirmed by metadata.** At least two are from other channels: -FgLuB67STc (Trading Notes, per metadata) and 9ENIonag6N8 (per C2).

### Gaps
- Exact lengths, view counts, descriptions and chapters for all eight; upload dates for RjR2kTErlq4, n0twdDnSJRQ, 1NQ5U9CHL-4 and TUke1NybhrM; the TDA title; the channel of videos 5, 6 and 8. All blocked by YouTube access (VERIFY).
- No transcript at all exists in my sources for videos 6–8, so their rules cannot be recorded.

---

## Q2. Core trading rules taught in each video (as quoted in C2; timestamps are C2's; all VERIFY against the video)

### Takeaway
The five Course 2 videos teach one consistent sequence:
1. Define a range on a timeframe above entry.
2. Wait for an external-liquidity sweep that closes back inside.
3. Require a body-close BOS.
4. Mark the OB that launched it.
5. Enter on the lower timeframe with a limit at the 50% line of an FVG or IFVG (SOF), or with a blind limit at the zone (LTG).
6. Target the next liquidity.

**SOF gives no stop loss.** No video gives bar counts, ATR thresholds, killzone clock times or risk percentages. Videos 6–8 could not be read.

### Cited Findings

**SOF, RjR2kTErlq4 (entry model)**
- **Setup timeframe pairs:** 30m or 15m setup, then down "to the 5-minute" from 30m or "to the one minute" from 15m ([SOF 03:09–04:03](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L1.2.
- **Sweep then BOS:** price must "take out a key level, immediately reverse, and then confirm with a break of structure" ([SOF 04:12–04:22](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L5.1, L9.1.
- **Zone:** the OB "that initiated both the liquidity sweep and the break of structure" ([SOF 04:22–04:30](https://www.youtube.com/watch?v=RjR2kTErlq4)); then wait for price to retrace into it ([SOF 04:36–04:44](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L9.1.
- **Sweep levels:** "the lows of a key demand zone, a major low, or a cluster of lows"; on the bearish side, "a cluster of equal highs". The best zones "already swept sellside liquidity of a key level before" ([SOF 01:24–02:07](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L4.4, L6.2.
- **Conservative entry:** wait on the LTF for "a market structure shift or a clear change of character". Then find "a bullish fair value gap that forms within the market structure shift leg" and "place a buy limit order at the midpoint or 50%", targeting "the higher time frame buy side liquidity" ([SOF 04:53–05:48](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L9.2.
- **Aggressive entry:** "a violated fair value gap that transforms into an inversed fair value gap". MSS at the same time "adds another powerful layer of confluence". "Buy limit order at the midpoint of the newly formed inversed fair value gap" ([SOF 05:51–06:47](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L9.2.
- **Body-close BOS and IFVG:** BOS = "breaking and closing above the most recent swing high" ([SOF 07:36–07:44](https://www.youtube.com/watch?v=RjR2kTErlq4)). IFVG = "breaking and closing below" a bullish FVG ([SOF 11:35–11:48](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L2.3, L10.1.
- **OB candle:** bullish = "this down close candle, the opposite color candle", "a fresh unmitigated demand zone" ([SOF 07:56–08:22](https://www.youtube.com/watch?v=RjR2kTErlq4)). Bearish = "this last up-close candle before price initiated the bearish expansion move" ([SOF 10:47–10:59](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L8.1.
- **Targets:** "the nearest higher time frame buy side liquidity" ([SOF 06:36–06:47](https://www.youtube.com/watch?v=RjR2kTErlq4)). Bearish trade: "this swing low that is formed just above the gap" ([SOF 12:13–12:21](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L4.5.
- **Rationale:** zones are "manipulation areas that form before the main institutional orders are executed", where "institutions often step in again to defend their positions" ([SOF 02:42–03:04](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L9.1.
- **Omissions:** no bar count for "immediately", no rule for choosing among several FVGs, no limit-order expiry, and "no stop loss anywhere in the video" ([SOF](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L9.3. MSS and CHoCH are used interchangeably ([SOF 05:04–05:14](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L2.5.
- **Slip:** says "15-minute chart" while describing the 5-minute MSS ([SOF 08:56–09:05](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L0.4.

**ALC, n0twdDnSJRQ (liquidity and range)**
- **Range timeframe:** "one or two time frames higher than your entry time frame… Never define your trading range from your entry time frame" ([ALC 01:42–02:08](https://www.youtube.com/watch?v=n0twdDnSJRQ)) — C2 L1.2.
- **Range validity, test 1 (50% retrace):** the BOS "is valid because before the price pushed higher, it retraced into the discount area, tapping below the 50% Fibonacci level" ([ALC 02:10–02:32](https://www.youtube.com/watch?v=n0twdDnSJRQ)). Counter-example: no 50% retrace means "this move is not a valid BOS. This breakout is fake" ([ALC 03:03–03:30](https://www.youtube.com/watch?v=n0twdDnSJRQ)) — C2 L3.2.
- **Range validity, test 2 (inducement):** the top is confirmed only when "price later pushes below the most recent internal low at the premium area, which acts as an inducement" ([ALC 02:35–02:51](https://www.youtube.com/watch?v=n0twdDnSJRQ)) — C2 L3.2.
- **External vs internal liquidity:** external sits "above major swing highs or below major swing lows". "Your trading range high and trading range low are the most important external liquidity levels." Manipulation happens "especially around major session highs and lows". Internal liquidity = FVGs, volume imbalances, internal swings, trend lines and consolidations, and "is not meant to be the final target" ([ALC 04:26–05:58](https://www.youtube.com/watch?v=n0twdDnSJRQ)) — C2 L4.2.
- **"Dynamic liquidity":** price rotates internal ↔ external ([ALC 07:15–08:38, 09:58–10:57](https://www.youtube.com/watch?v=n0twdDnSJRQ)) — C2 L4.3.
- **FVG respect and disrespect:** respecting the midpoint with rejection → move higher. Disrespect → the gap becomes an IFVG; a retrace into it that respects the midpoint → continuation lower ([ALC 09:08–09:56](https://www.youtube.com/watch?v=n0twdDnSJRQ)) — C2 L10.1.
- **Sweep definition:** "takes liquidity above or below a key level, then immediately closes back inside that level's range, and from there it drives price toward the opposite side's liquidity" ([ALC 11:06–11:20](https://www.youtube.com/watch?v=n0twdDnSJRQ)) — C2 L5.1.
- **Sweep types:** external sweeps are "the highest probability sweeps"; internal ones are "much lower probabilities… where most traders get trapped". Internal swing sweeps "are not real liquidity sweeps" ([ALC 11:43–13:24](https://www.youtube.com/watch?v=n0twdDnSJRQ)). Exception: an internal sweep "right before tapping into an unmitigated fair value gap on the opposite side" ([ALC 13:31–13:52](https://www.youtube.com/watch?v=n0twdDnSJRQ)) — C2 L5.2.
- **Session sweeps:** high-quality sweeps occur "right before or right after a major session opens". London sweeps the Asia high and then takes the Asia low; New York sweeps the London high and then heads for the London low ([ALC 12:06–12:58](https://www.youtube.com/watch?v=n0twdDnSJRQ)) — C2 L5.3. **No killzone clock times are quoted from any video**; C2's NY-time windows come from Audacity Capital and GrandAlgo (C2 L11.1).

**AMS, 1NQ5U9CHL-4 (structure)**
- **Market states:** trend vs consolidation; an uptrend "ends when the price breaks one of the major lows" ([AMS 01:06–02:36](https://www.youtube.com/watch?v=1NQ5U9CHL-4)) — C2 L2.1.
- **Major vs internal structure:** major high = the extreme before the retracement; major low = "the lowest point of the bullish wave that initiated the upward movement leading to the formation of a break of structure". Everything between them is internal ([AMS 03:44–04:42](https://www.youtube.com/watch?v=1NQ5U9CHL-4)). The new major low after a BOS is "the last low created before the price initiated an upward movement leading to the break of structure" ([AMS 05:09–05:44](https://www.youtube.com/watch?v=1NQ5U9CHL-4)) — C2 L2.2.
- **Valid BOS:** "breaks and closes above the most recent higher high with the body of a candle… even if the price immediately moves downward" ([AMS 08:31–08:52](https://www.youtube.com/watch?v=1NQ5U9CHL-4)) — C2 L2.3.
- **Wick-then-exceed exception:** a wick break followed by a candle whose "Wick exceeding the first candle's Wick" counts as a valid BOS ([AMS 09:04–09:58, 11:33–11:42](https://www.youtube.com/watch?v=1NQ5U9CHL-4)) — C2 L2.3.
- **Minor vs major CHoCH:** "each time the price breaks any internal low it signifies a minor change of character… a minor change of character alone cannot be regarded as a sign of a shift in the market structure". Novices who shorted it were stopped out; "They shouldn't have entered a short position until the price broke the last major low" ([AMS 12:47–14:07](https://www.youtube.com/watch?v=1NQ5U9CHL-4)). A major CHoCH needs a body close; a long wick that "closes within the high's range" is invalid ([AMS 14:10–14:53](https://www.youtube.com/watch?v=1NQ5U9CHL-4)) — C2 L2.4.
- **Zones:** every BOS "establishes a demand Zone associated with the BOS wave" ([AMS 02:41–02:46](https://www.youtube.com/watch?v=1NQ5U9CHL-4)) — C2 L8.1.

**TDA, TUke1NybhrM (top-down analysis, key levels, zones)**
- **Timeframe roles:** start from weekly and daily; "The main chart analysis is done on the 4hour and 1 hour charts… 15-minute and 5-minute charts… optional" ([TDA 04:00–04:13](https://www.youtube.com/watch?v=TUke1NybhrM)). Weekly = key levels only ([TDA 04:31–04:47](https://www.youtube.com/watch?v=TUke1NybhrM)). The 1H is "the main time frame we trade" ([TDA 12:55–12:59](https://www.youtube.com/watch?v=TUke1NybhrM)) — C2 L1.2.
- **4H and 1H disagree:** 1H CHoCH down while 4H is bullish with demand below → "wait and see which side takes control". Trade only once both agree ([TDA 13:01–13:47](https://www.youtube.com/watch?v=TUke1NybhrM)). Trades run "until the price reaches the next important level ahead" ([TDA 14:24–14:30](https://www.youtube.com/watch?v=TUke1NybhrM)) — C2 L1.4.
- **Protected low:** the uptrend holds while price stays above the protected swing low ([TDA 09:20–09:35](https://www.youtube.com/watch?v=TUke1NybhrM)). A CHoCH needs price to "break and close below the protected low" ([TDA 09:43–09:52](https://www.youtube.com/watch?v=TUke1NybhrM)) — C2 L2.2, L2.3.
- **Key-level strength criteria:** support/resistance flip, drastic move away, multiple rejections ("do not guarantee"), turning points, recently respected ([TDA 05:00–06:30](https://www.youtube.com/watch?v=TUke1NybhrM)). Treat levels as zones; drawing from bodies or wicks "doesn't matter" ([TDA 06:41–07:11](https://www.youtube.com/watch?v=TUke1NybhrM)) — C2 L7.1.
- **Supply/demand strength:** "Inefficiency, break of structure, and the push distance" ([TDA 10:15–11:06](https://www.youtube.com/watch?v=TUke1NybhrM)). Mark "the first candle that started this move… or… the last red candle before buyers stepped in" ([TDA 11:08–11:31](https://www.youtube.com/watch?v=TUke1NybhrM)) — C2 L8.1.
- **Liquidity:** "exists below every swing high and swing low" (the transcript wording) ([TDA 11:36–11:47](https://www.youtube.com/watch?v=TUke1NybhrM)). Liquidity above a demand zone raises "the chance of that demand zone working" ([TDA 11:47–11:57](https://www.youtube.com/watch?v=TUke1NybhrM)). Valid grab = trigger the stops "and then quickly comes back above the range" ([TDA 12:00–12:10](https://www.youtube.com/watch?v=TUke1NybhrM)) — C2 L4.1, L5.1, L6.2.

**LTG, 9ENIonag6N8 (liquidity-in-front-of-zone setup)**
- **BOS:** "whenever the previous high gets broken and price forms a new higher high that's what we call a break of structure" ([LTG 03:12–03:25](https://www.youtube.com/watch?v=9ENIonag6N8)). "Wait for a candle to actually close above the previous highs… wicks alone don't count" ([LTG 03:45–03:55](https://www.youtube.com/watch?v=9ENIonag6N8)) — C2 L2.1, L2.3.
- **Demand zone:** "the last candle right before that sharp move… from the candle's low to its high" ([LTG 04:33–04:47](https://www.youtube.com/watch?v=9ENIonag6N8)) — C2 L8.1.
- **Four-step setup:** BOS → demand zone → "any type of liquidity level that's located above our demand zone" (double or triple bottoms, multiple rejections). "Price will break below that level, sweeps the liquidity below it, and then bounces off our demand zone". This is "the most important step in the entire strategy" ([LTG 04:52–05:31](https://www.youtube.com/watch?v=9ENIonag6N8)) — C2 L6.2.
- **Entry, stop and target:** blind limit at the zone, stop "slightly below the zone", target 2R or "the previous highs" ([LTG 06:08–06:25](https://www.youtube.com/watch?v=9ENIonag6N8)) — C2 L4.5, L9.2, L9.3.
- **Advanced version:** a "minor demand zone sitting just above a major demand zone". Major vs minor is decided by "a large obvious price swing" vs "a small short-term move" ([LTG 09:23–10:26](https://www.youtube.com/watch?v=9ENIonag6N8)). Entry at "the top of the major demand zone, a stop-loss slightly below it, and a take-profit target at the previous highs" ([LTG 11:04–11:25](https://www.youtube.com/watch?v=9ENIonag6N8)) — C2 L6.2.

**Xa2fB097ajs, -FgLuB67STc, f5P3jnPzFZg (volume profile, supply and demand)**
- The only content available is index metadata. -FgLuB67STc's description says it covers the volume profile indicator that "reveals where institutional money is positioned" and setups "using Point of Control levels, value areas, and volume distribution analysis" ([search index](https://www.youtube.com/watch?v=-FgLuB67STc)). f5P3jnPzFZg covers "how to identify high-quality supply and demand zones" and buy setups ([search index](https://www.youtube.com/watch?v=f5P3jnPzFZg)). For Xa2fB097ajs, a viewer question about a gap-down open after a day that closed inside the value area ([search index](https://www.youtube.com/watch?v=Xa2fB097ajs)).

### Inferences
- **Every numeric parameter in the strategy documents is non-video:** ATR multiples, bar windows, `penMin`, `nBOS`, killzone hours, the $0.40 buffer, the $1.50 minimum stop, risk %. The videos supply only qualitative rules.
- **SOF and LTG enter differently.** SOF uses an LTF-confirmed limit at the 50% line; LTG uses an unconfirmed blind limit at the zone. TDA treats the LTF as optional.

### Gaps
- Exact wording beyond C2's excerpts. The rules of videos 6–8 entirely. The cut-off portion of AMS after about 14:59. Any SOF stop rule spoken outside C2's excerpts (C2 says none exists; VERIFY).

---

## Q3. Performance claims and whether any test uses a control

### Takeaway
**None of the five videos C2 quotes presents a test with a control, a sample size or a statistic.** Their claims are qualitative frequency statements, hand-picked winning examples, or marketing. Nothing is known about videos 6–8.

### Cited Findings
- **ALC:** the London/NY session-raid model is "one of my favorite liquidity models because the market does this every single day" ([ALC 11:28–11:41](https://www.youtube.com/watch?v=n0twdDnSJRQ)). No data is given (C2 L5.3). C2 cites an 18-year XAUUSD H1 test (Dukascopy 2008–2026): reversal followed a London break of the Asian range on 48.9% and 50.0% of days, and the breakout continued on 54% ([Karakanchev, MQL5](https://www.mql5.com/en/blogs/post/778873); self-published, no significance tests) — C2 L5.4, Module 13 claim 1.
- **ALC:** external sweeps are "the highest probability sweeps"; internal ones are "much lower probabilities" ([ALC 11:43–12:04](https://www.youtube.com/watch?v=n0twdDnSJRQ)). No numbers — C2 Module 13 claim 4.
- **SOF:** "the aggressive entry approach tends to be more effective" on 15m→1m, while "both… work well" on 30m→5m ([SOF 06:51–07:05](https://www.youtube.com/watch?v=RjR2kTErlq4)). Its two worked trades are both FX winners, with "no losing example and no statistics" ([SOF 07:14–12:35](https://www.youtube.com/watch?v=RjR2kTErlq4)) — C2 L0.4, L9.5.
- **SOF:** institutions "defend their positions" at zones ([SOF 02:42–03:04](https://www.youtube.com/watch?v=RjR2kTErlq4)). This is an unsupported causal story, no test — C2 Module 13 claim 13.
- **TDA:** a 5m breakdown against a bullish 1H "will end up being a failed breakout" (C2 paraphrases this as "more often than not") ([TDA 02:22–02:56](https://www.youtube.com/watch?v=TUke1NybhrM)). No data — C2 L1.1.
- **TDA:** more rejections make a level stronger "but they do not guarantee it will hold again" ([TDA 05:42–06:02](https://www.youtube.com/watch?v=TUke1NybhrM)). Fresh levels are "generally stronger" ([TDA 06:19–06:30](https://www.youtube.com/watch?v=TUke1NybhrM)). No data — C2 L7.1.
- **AMS:** a sponsor read recommends you "back test it at least 100 times" ([AMS 10:26–10:47](https://www.youtube.com/watch?v=1NQ5U9CHL-4)). This is advice, not a result — C2 L0.3, Module 13 claim 15.
- **LTG:** the strategy "is able to generate $500 per day" and "helped me earn $500 per day" ([LTG 00:00–00:07, 08:56–09:04, 12:35–12:41](https://www.youtube.com/watch?v=9ENIonag6N8)). There is no account statement, sample, period or account size; LTG's examples are two hand-picked winners — C2 L0.3, L6.4.
- **The v4 "Smart Risk 100-OB claim (p ≈ 0.054, no costs)" is not from any video in this list.** C2 says Course 1 "covered… the 100-OB backtest" from a different Smart Risk video (v4 line 548; C2 line 1301). Out of scope for part 1.

### Inferences
- **Controlled evidence exists only in the documents, not the videos.** The documents' evidence grades (C/X) come from third-party placebo and random-entry tests, such as OB −0.87 pp vs random levels and FVG −0.04 pp (REL line 3; C2 L8.2).

### Gaps
- Any performance claims in videos 6–8 (VERIFY). Any claims in AMS after about 14:59, and in the TDA and LTG outros beyond the cut.

---

## Q4. Do the strategy documents represent the videos faithfully?

### Takeaway
C2 is a careful and mostly faithful secondary source. It labels its own additions as [DESIGN]/[CONVENTION] and flags where it overrides a video. v3 and v4 inherit C2, with four kinds of drift:
- **Defaults that contradict the videos:**
  - Market entry at the trigger close, where SOF teaches limit entries.
  - ALC's 50%-retrace BOS validity test, made optional.
  - AMS's wick-then-exceed BOS, made optional.
  - ALC's internal-sweep exception, switched off.
  - TDA's "15m/5m optional", made a mandatory M5 trigger.
- **Additions with no video basis:** killzone gate hours, every ATR and bar threshold, the stop anchor, the minimum stop, the 2R exit and the risk caps.
- **A timeframe pair that is neither of SOF's pairs** (M15→M5).
- **Labelling that blurs sources:** v4 attributes these defaults to "Co2" without separating video rules from design choices.

### Cited Findings

**A. Faithful representations**
1. **Body-close BOS and CHoCH.**
   - Videos: [AMS 08:31–08:52](https://www.youtube.com/watch?v=1NQ5U9CHL-4), [LTG 03:45–03:55](https://www.youtube.com/watch?v=9ENIonag6N8), [SOF 07:36–07:44](https://www.youtube.com/watch?v=RjR2kTErlq4), [TDA 09:43–09:52](https://www.youtube.com/watch?v=TUke1NybhrM).
   - Docs: v4 DEF-GEN-06 "`close > level` (strict)" and DEF-STR-08 `bosMode` = Close (v4 lines 280, 299).
2. **Two-layer structure; only a close through the protected or major low flips the trend.**
   - Videos: [AMS 03:44–05:44, 12:47–14:53](https://www.youtube.com/watch?v=1NQ5U9CHL-4), [TDA 09:20–09:52](https://www.youtube.com/watch?v=TUke1NybhrM).
   - Docs: v4 DEF-STR-02/04/05 (internal swings "never change the main trend"; a CHoCH = `close < PL.level`) (v4 lines 292–295); CONF-02.
3. **Inducement locks the range high.**
   - Video: [ALC 02:35–02:51](https://www.youtube.com/watch?v=n0twdDnSJRQ).
   - Docs: v4 DEF-STR-03 `rangeLockRule` IDM_RECENT, "the most recent internal low" (v4 line 293).
4. **External vs internal sweeps; only external sweeps count; a sweep must close back inside.**
   - Videos: [ALC 11:06–13:24](https://www.youtube.com/watch?v=n0twdDnSJRQ), [TDA 12:00–12:10](https://www.youtube.com/watch?v=TUke1NybhrM).
   - Docs: v4 DEF-SWP-02/08 (v4 lines 337, 343). The session-high/low levels follow ALC 12:13–12:58.
5. **OB = last opposite-colour candle at the origin of the move that made the sweep and the break; fresh/unmitigated; first tap.**
   - Video: [SOF 04:22–04:30, 07:56–08:22](https://www.youtube.com/watch?v=RjR2kTErlq4).
   - Docs: v4 DEF-OB-02/03 and SET-SWEEP "first tap" (v4 lines 316–317, 517); LIQ-10 branch (a) "at the OB's origin" (v4 line 408).
6. **SOF's two limit entries are present** as `LIMIT_FVG_CE` and `LIMIT_IFVG_CE`, tagged [SOURCED] SOF, with SOF's "more effective" claim correctly marked as resting on two winners (v3 lines 325–326; v4 ENT-06).
7. **TDA's H4/H1 agreement rule and weekly/daily key levels.**
   - Video: [TDA 13:01–13:47](https://www.youtube.com/watch?v=TUke1NybhrM).
   - Docs: v3 gate 1 "[SOURCED] Course 2 Rulebook 1 (from TDA 13:01–13:47)" (v3 lines 72, 174); v4 DEF-KL-01 uses TDA's five criteria, used only as a room filter.
8. **ALC's range timeframe is one step above entry.** v3/v4 put the M15 range above the M5 entry (v3 line 106; v4 DEF-RNG-01). This matches "Never define your trading range from your entry time frame" ([ALC 01:42–02:08](https://www.youtube.com/watch?v=n0twdDnSJRQ)).
9. **Video claims are reported honestly in the evidence sections.**
   - ALC's session raid is tagged JUDAS with evidence X "(48.9–50.0% reversal)" (v4 DEF-SWP-09, line 344).
   - The FVG respect/disrespect cue is a TEST log only (v4 DEF-FVG-04).
   - LTG's stacked-zone blind limit is retired as "Stops too wide at $159; evidence is two hand-picked winners" (v4 line 1331).

**B. Rules added that are not in any of the five videos (per C2's quotes)**
1. **Killzone hours as a hard gate.**
   - Docs: London 02:00–05:00 NY, NY AM 07:00–10:00 NY, "A trigger or limit placement is allowed only inside a killzone" (v4 TIME-04/05, lines 252–253).
   - Videos: ALC says only "right before or right after a major session opens" ([ALC 12:06–12:13](https://www.youtube.com/watch?v=n0twdDnSJRQ)). C2 takes the hours from Audacity Capital and GrandAlgo, not from a video (C2 L11.1).
2. **The stop rule.**
   - Docs: `LTF_SWING` = lowest M5 low since the tap − $0.40, minimum $1.50 (v4 SET-SWEEP, line 520; v3 lines 333–343).
   - Videos: SOF gives no stop at all (C2 L9.3). LTG's "slightly below the zone" applies to a different (blind-limit) entry.
3. **Numeric thresholds:**
   - FVG ≥ 0.25 × ATR14 (DEF-FVG-01);
   - MSS = CHoCH + FVG ≥ 0.25 ATR (DEF-STR-06);
   - `penMin`, reclaim within 2 bars, `confirmBars` 5, `sweepTravelMin` 0.5 ATR (DEF-SWP-01–04);
   - `nBOS` 6 M15 bars from sweep to break (LIQ-10);
   - OB look-back 40 / merge 3 / cap 1.5 ATR (DEF-OB-02–05);
   - range reset 150 bars.
   
   No video gives any number. SOF's "immediately" is unquantified (C2 L5.1, L9.3).
4. **MSS narrowed.** SOF uses "market structure shift or a clear change of character" interchangeably ([SOF 05:04–05:14](https://www.youtube.com/watch?v=RjR2kTErlq4)); the docs require an FVG in the leg (v4 DEF-STR-06).
5. **FVG made mandatory for an OB.**
   - Docs: v4 DEF-OB-04 says "all three courses do" require it.
   - Videos: TDA lists inefficiency as one of three *strength* factors ([TDA 10:15–11:06](https://www.youtube.com/watch?v=TUke1NybhrM)); AMS says every BOS "establishes a demand Zone" ([AMS 02:41–02:46](https://www.youtube.com/watch?v=1NQ5U9CHL-4)); LTG's zone is just the last candle before the sharp move. None of them, as quoted, makes an FVG a requirement.
6. **LIQ-10 branch (b):** a sweep "after the OB's creation and at or before the tap bar" (v4 line 408; v3 line 304). SOF requires the OB "that initiated both the liquidity sweep and the break of structure". Branch (b) is not SOF's model. It loosely resembles LTG/TDA's liquidity in front of the zone, but neither video is cited for it.
7. **Targets, R:R and risk.**
   - Docs: HYBRID ladder with the exit at TP2 = 2R at 0.01 lot; RR gate ≥ 2.0R to the nearest opposing level; risk 1% plan with a 3% cap; daily 6% / 3 trades / 2 losses (v4 SET-SWEEP; v3 §2 table).
   - Videos: SOF targets HTF liquidity; LTG uses 2R or the previous highs; TDA trades to "the next important level". No video gives risk % or daily limits.
8. **Premium/discount as a score item** (`DISCOUNT` at the OB midpoint in the M15 range, SET-GEN-03, DEF-RNG-02). In the videos (per C2), premium/discount appears only as ALC's 50%-retrace *validity* test for a BOS. No quoted video says "buy only in discount".
9. **CHoCH-suspect tag** (v4 DEF-STR-11/12). Not from these five videos; v4 sources it to "Co3 SD4" (see Q5).
10. **Chop/no-trade zone, news tiers, rollover block, spread modelling, publication ladder.** None of these is from any video. v3 itself labels them as the user's requests or [DESIGN — untested] (v3 §2 table, §11).

**C. Where the documents contradict or override the videos**
1. **Default entry.**
   - v4 ENT-01 and v3 §7 default to `CONFIRM_CLOSE`, a market order at the M5 trigger close. SOF's limits are only OPTIONs (v4 line 667; v3 line 324).
   - SOF teaches only limit orders at the 50% line of the FVG or IFVG ([SOF 04:53–06:47](https://www.youtube.com/watch?v=RjR2kTErlq4)).
   - C2 is transparent that `CONFIRM_CLOSE` comes from "Pine v1 (current behaviour); PJ Trades", not SOF (C2 L9.2 table). v4 CONF-26, however, labels it "Co2/v3 market at the trigger close" (v4 line 951), which reads as if a Course 2 video taught it.
2. **ALC's 50%-retrace BOS validity test is off by default.**
   - Docs: `requireValidA` false, "[DESIGN — untested]" (C2 line 225; v4 DEF-STR-09 "OPTION"). `validA` is only logged.
   - Video: ALC calls such a BOS "not a valid BOS. This breakout is fake" ([ALC 03:03–03:30](https://www.youtube.com/watch?v=n0twdDnSJRQ)).
   - v4 CONF-03 covers only the inducement lock. **This dropped ALC test has no entry of its own in the §15 register** (v4 lines 925–1031; my reading, VERIFY).
3. **AMS's wick-then-exceed BOS is off by default** (`bosMode` Close; Close+WickExceed is an OPTION). This is an explicit, reasoned override: other sources call that pattern a sweep (C2 L2.3; v4 CONF-04).
4. **ALC's internal-sweep exception is off by default.**
   - Docs: `allowInternalException` false (v4 LIQ-11; CONF-18).
   - Video: ALC says it "significantly increases the probability" ([ALC 13:31–13:52](https://www.youtube.com/watch?v=n0twdDnSJRQ)).
5. **Timeframe pair.**
   - Docs: v3/v4 trade M15 zones → M5 triggers (v3 line 103), "Your requested configuration".
   - Video: SOF's pairs are 30m→5m and 15m→1m ([SOF 03:09–04:03](https://www.youtube.com/watch?v=RjR2kTErlq4)).
   - v3's statement that M15→M5 "matches Course 2's SOF 30m→5m pair more closely than 1m does" is a judgement. The 3:1 ratio is neither of SOF's (6:1 and 15:1).
6. **Lower-timeframe trigger made mandatory.** TDA calls 15m/5m confirmation "optional" and the 1H "the main time frame we trade" ([TDA 04:00–04:13, 12:55–12:59](https://www.youtube.com/watch?v=TUke1NybhrM)). The docs require an M5 trigger for every SWEEP/OB signal. This follows SOF over TDA without a CONF entry.
7. **LTG's blind-limit entry at the major zone is retired** (v4 line 1331; POI-SEL-05). This is an explicit, reasoned override (stop size and evidence).
8. **Smaller inconsistencies inside C2 itself.**
   - The title of 9ENIonag6N8 conflicts with the search index (Q1).
   - RjR2kTErlq4's title was "not captured" by C2. It is "Smart Money Concepts: How I Combine Liquidity Sweeps, FVGs & Order Blocks (Full Strategy)" ([search index](https://www.youtube.com/watch?v=RjR2kTErlq4)).

### Inferences
- **The documents' biggest fidelity risk is attribution, not invention.**
  - C2 labels its design choices. v4's source column often says only "Co2 RBn", so a reader cannot tell whether a rule came from a video or from C2's [DESIGN] layer.
  - Clear cases: CONF-26's "Co2 … market at the trigger close" and DEF-OB-04's "all three courses" require an FVG.
- **The SET-SWEEP core is broadly SOF-shaped** (sweep → BOS → OB from the sweep → retrace → LTF MSS/IFVG). Its default entry, stop, timeframe pair, killzone gate and exit are not SOF's, so **a backtest of SET-SWEEP is not a test of the video's model.** It would need `entryMode` = LIMIT_FVG_CE or LIMIT_IFVG_CE, LIQ-10 branch (a) only, and a 15m→1m pair to approximate SOF.

### Gaps
- Fidelity of v4's Course 3 families (SET-VPA/VPB/VPC/SDC/SDA) to videos 6–8 cannot be checked: no transcripts, and the Course 3 document is not on disk.
- C2's quotes were not re-verified against the videos (YouTube blocked).

---

## Q5. Does any of these videos claim that a CHoCH at a liquidity level is often just a liquidity sweep rather than a true reversal?

### Takeaway
**Not in any available transcript material.** None of the C2 quotes from SOF, ALC, AMS, TDA or LTG makes this claim. The v4 rule built on that idea (DEF-STR-11, "CHoCH?" `LIQ_SUSPECT`) is sourced to Course 3 ("Co3 SD4"), which probably comes from one of the three volume-profile and supply-and-demand videos. That cannot be verified: there is no transcript, and the Course 3 document is not on disk. **VERIFY.**

### Cited Findings
- **v4 DEF-STR-11:** "A CHoCH that breaks a liquidity pool or sits just above an unfilled gap is labelled 'CHoCH?' as a warning". `LIQ_SUSPECT` applies if the protected low is within tolerance of an equal-lows cluster member, PDL, Asian low or session low. Source column: "Co3 SD4; CONF-54"; evidence "C (Osler continuation leans against)" (v4 line 301). DEF-STR-12 (DELAY mode) is TEST (v4 line 302).
- **v4 §16:** "S&D base, 30% rule, Control, CHoCH-suspect | C (zone family X) | **One video each**; Osler continuation leans against 'CHoCH?' reversals" (v4 line 1055). REL: "the CHoCH-suspect tag relabels the event as a sweep while xTrend stays flipped" → resolved to a non-relabelling tag (REL line 156).
- **Closest statements in the five C2-quoted videos.** None of them says "a CHoCH at a liquidity level is a sweep":
  - **AMS:** a *minor* (internal) CHoCH "alone cannot be regarded as a sign of a shift in the market structure". Novices who shorted it saw price "went back up and continued its bullish movement" ([AMS 12:47–14:07](https://www.youtube.com/watch?v=1NQ5U9CHL-4)). The distinction is internal vs major, not liquidity.
  - **AMS:** a long wick that "closes within the high's range" is not a valid major CHoCH ([AMS 14:10–14:53](https://www.youtube.com/watch?v=1NQ5U9CHL-4)). This is about wicks vs closes.
  - **ALC:** internal swing sweeps "are not real liquidity sweeps, and most of the time they lead to low probability trades" ([ALC 12:59–13:24](https://www.youtube.com/watch?v=n0twdDnSJRQ)). This is about sweeps, not CHoCH.
- **AMS's transcript is cut "just as it starts the bearish change-of-character (CHoCH) section"** ([AMS 14:53–14:59](https://www.youtube.com/watch?v=1NQ5U9CHL-4); C2 L0.2). Any such claim later in AMS would be invisible in C2.
- **A non-video standard source makes a related point:** "most internal shifts resolve as ordinary pullbacks rather than reversals" ([LuxAlgo: Internal vs External Structure](https://www.luxalgo.com/library/concept/internal-vs-external-structure/), quoted in C2 L2.2). Again, this is about internal shifts, not liquidity levels.

### Inferences
- **The "SD" prefix in "Co3 SD4" and the supply-and-demand subject make f5P3jnPzFZg the most likely source.** This is a guess; Xa2fB097ajs or -FgLuB67STc are also possible. VERIFY by reading the Course 3 document or the transcript of f5P3jnPzFZg.

### Gaps
- An exact quote for the CHoCH-at-liquidity claim. The truncated remainder of AMS. The Course 3 document. Transcripts of videos 6–8. All blocked or missing.
