# Project notes

Newest entries first. Each entry: what was done, what was decided and why, what is next.

## 2026-12-23: Brief report and Reports folder

- Wrote a four-page report covering every area: wealth growth, outside income, party and committees, states, stocks owned, trades, limits. Editable version: https://claude.ai/artifact/8uYvkcpnxghNngcv5BPgg8 (private). No member is named. No new results; all figures come from the entries below.
- New Drive folder `Politics/CongressWealth/Reports` holds the PDF and Word copies. Put later reports there.
- **Next (optional):** unchanged from the entry below.

## 2026-12-23: Outside income, all 315 people: result

- **Typical outside income: $63,183 a year** (typical lowest figure $42,411, highest $94,600). 85% have over $1,000. It tops the $174,000 salary for 35% on the middle figure and 24% surely.
- **Share of the dollars:** investments 48%, own businesses 33%, rent, property and farms 16%, books 1%, pensions 1%, speeches and other jobs under 1%. Without the 10 highest people: 47%, 22%, 26%, 2%, 2%.
- **People with over $1,000:** investments 197, rent and property 127, businesses 73, pensions 50, books 20, other jobs 16, speeches 4 (three are a spouse's; members can't keep fees). 48 people have nothing over $1,000.
- **Very concentrated:** the 10 highest people have 52% of the total, about $284 million ($104 to $464 million).
- **Parties:** typical Republican $77,127, Democrat $62,357; rank chance 0.19, so no clear gap.
- **First against last report** (265 people, 2025 dollars, typically 6 years apart): typical change -$792 (-$6,124 to $0). Outside income didn't clearly rise.
- **Family money can't be measured.** 19 people (6%) get $500 or more from an inherited account or a family or irrevocable trust; some of those trusts may be their own. The rule was tightened after a first pass counted index funds with "Trust" in the name. 47% list a spouse's job.
- **Checked:** 24 random lines against the reports, no mistakes; all 283 lines of $400,000 or more read by hand (this fixed hedge funds counted as businesses, three book deals and some rental companies); the 15 people also in the pilot match its figures exactly.
- **Weak point:** "$100,001 - $1,000,000" is a very wide range and drives the totals. Reading ranges at their geometric middle gives $58,649 and the same shares within 2 points.
- Script: `scripts/outside_income.py`. Chart page (new section, and in the member lookup) and the summary doc updated. In Drive `processed`: `full350_outside_income.txt` and `.csv`, `full350_income_lines.csv`, `summary_2026-12-23.md`.
- **Next (optional):** the 688 paper trade reports; a second check of the six pilot scans typed in by eye.

## 2026-12-23: Rules for outside income, all 315 people (set before adding up any result)

- **Question (the owner's first one):** apart from the $174,000 federal salary, where does members' money come from?
- **Report used:** each person's last readable yearly report, the same one as in the net worth study. All cover a full calendar year. It is one year per person, so a single large sale can make someone's year unusual.
- **Sources:** (1) investments: interest, dividends, capital gains, fund and trust income; (2) rent, property and farms, including oil, gas and mineral royalties; (3) own businesses and partnerships; (4) books; (5) speeches and appearances; (6) pensions and Social Security; (7) other jobs with a stated amount.
- **Left out:** the federal salary; money earned inside retirement accounts; withdrawals and rollovers of someone's own retirement savings; fees paid to charity; income from holdings already left out as listed twice.
- **Spouses:** a spouse's investment, rent and business income is in the total, as reports state it. Spouses' pay usually has no amount: it is left out, and the number of people whose spouse has a job listed is reported instead.
- **Ranges:** low, middle and high as before. "Over" amounts count at their lowest figure.
- **Shown:** share of people with any outside income over $1,000; the typical (middle) amount; share above $174,000, on the middle figure and surely (lowest figure); each person's largest source; each source's share of all the dollars, and how much of that comes from the 10 highest people.
- **Two comparisons, both descriptive:** Republicans and Democrats (middle amount, rank test); and the first report against the last, in 2025 dollars, for people whose first report covers a year spent fully in Congress.
- **"Family money":** reports don't say how something was acquired. Only lines naming a trust, an estate or an inheritance are counted, as a number of people, not an amount.
- **Checks:** a random sample of lines and totals against the reports; the largest incomes read by hand, because one mistake there would move the shares.

## 2026-12-22: Plain-language summary written

- One-page write-up of the whole project, "Does Congress make people rich?": https://claude.ai/artifact/RbTUE8LT8zQTtPK64ztH23 (an editable doc, private to the owner until they share it). A copy is in Drive `processed` (`summary_2026-12-22.md`).
- It covers what was studied, one table of questions and answers, outside income (from the 20-member pilot only), shares owned, limits and sources. No member is named.
- **State of the project:** every planned question is answered. Optional: read the 688 paper trade reports; extend the outside-income breakdown from 20 members to all 315; second check of the six pilot scans typed in by eye.

## 2026-12-22: Stock trades: result

- **No sign that members as a group trade on an edge.** Main measure: purchases beat sales by +1.1 points over 12 months (-1.7 to +3.9; 56 people with 10 or more of each; middle person -0.1). It doesn't meet the bar set in advance: the range includes zero and the 1-, 3- and 6-month checks lean slightly the other way (-0.2, -0.1, -0.2).
- Against the market: purchases +1.7 (-0.8 to +4.5), sales +0.6 (-1.7 to +3.1). The middle trade trailed the S&P 500 by about 3 points on both sides, as most single shares do.
- **One check stands out but isn't a finding:** all trades pooled gives +2.2 (+0.2 to +4.4). Five people made 37% of the trades. The other checks (dollar-weighted, no minimum, without the busiest five, from the filing date) all include zero.
- **Timing:** purchases did 4.2 points *worse* than the same shares on other days within a year either side (-9.0 to -0.2), sales -1.8 (-4.0 to +0.4). No sign of good timing.
- **Own committee's industries:** 673 such purchases by 33 people; 24 people with 3 or more of each kind: -2.6 against their other purchases (-11.0 to +7.4). Too wide to say more than "no sign".
- **Coverage:** 3,955 trade reports (688 on paper, not read), 41,768 transactions, 28,938 usable share trades by 133 people. Of those at least 12 months old, 21% of purchases and 22% of sales have no price, mostly companies since bought or closed and foreign shares.
- **Checked:** the number of transactions matches in 150 random House reports; 14 random House trades match their report; the main number was recomputed separately (+1.12). NFE and CHRD were dropped because their price histories are broken. The "extreme results pulled in" check was added after the rules (+1.5, -0.8 to +4.0).
- **Limits:** a group average can hide individual cases; no one is named on the page. Only the trade date and a dollar range are reported.
- Scripts: `scripts/collect_trades.py`, `extract_trades.py`, `fetch_prices.py`, `compare_trades.py`. Results and the cleaned trades are in Drive `processed`. The list of all trade reports, with links, is in `raw` (`trade_reports_2026-12-22.csv`); the reports themselves (about 200 MB) aren't in Drive, but `collect_trades.py` downloads them again. Share prices aren't stored, because they are for personal use; `fetch_prices.py` downloads them again.
- **Environment:** the owner approved a new cloud environment, `congress-wealth`, which allows the House, Senate, Census, FRED and Hugging Face sites. Start later sessions for this project in it. OpenSecrets isn't in it (it blocks automated access and isn't needed).
- **Next (idea):** a plain-language write-up of the whole project. All planned questions are done.

## 2026-12-22: Rules for judging stock trades (set before looking at any share price)

- **Trades used:** purchases and sales of company shares in the members' trade reports (House and Senate), including a spouse's or dependent child's. Left out: funds, options, bonds, exchanges, automatic dividend reinvestment, paper reports (can't be read), and anything without a stock symbol. The same person buying or selling the same company on the same day counts once.
- **Question 1: do the shares they buy go on to beat the shares they sell?** Each trade is followed for 12 months (252 trading days) from the close on the trade day, dividends included, minus the S&P 500 (SPY) over the same days. Trades with less than 12 months of prices are left out.
- **Main measure:** for each person with at least 10 usable purchases and 10 usable sales, the average of purchases minus the average of sales; then the average across people, so that a few very busy traders don't decide it. Range by resampling people.
- **Also shown:** purchases against the market and sales against the market, separately.
- **Checks:** 1, 3 and 6 months; all trades pooled; weighted by the reported dollar range; no minimum number of trades; without the five busiest traders; counted from the day the report was filed (what a copycat could earn).
- **Timing check:** the same shares bought on other days, within a year either side of the real trade. If members time purchases well, the real days should do better.
- **Question 2: are purchases in industries their own committee oversees better than their other purchases?** Same committees, industries and matching as the stock-holdings work, with the person on the committee on the trade day. Compared within each person.
- **What would count:** a range that excludes zero in the main measure and the same direction in the 3- and 6-month checks and the timing check.
- **Known weakness:** prices come from a free copy of Yahoo Finance data on Hugging Face, which lacks most companies that were bought out or failed. The share of trades lost for that reason will be reported for purchases and sales separately. Good results by a few people could still be luck; no one will be ranked or named on the page as a suspect.
- **Files:** Yahoo's data is for personal use, so the prices themselves are not put in the repository or shared.

## 2026-12-22: Ordinary households: result

- **Members don't clearly gain more than households that started about as rich.** (a) Typical member -1.0 points a year against their wealth group (-2.5 to +0.3), 45% ahead. (b) All members added together ended with 0.88 of what household-like growth would give (0.79 to 0.98), which leans on the richest. The two measures don't both clear the bar, so "clearly behind" isn't a finding either.
- By starting group (typical): next 40% +0.9 (-0.9 to +2.8); next 9% -2.8 (-4.6 to +0.5); richest 1% -3.3 (-5.8 to -1.0). This pattern is what slipping back toward the average would produce, so don't read it as an effect of Congress. Checks ran from -0.6 to -1.9.
- **State income link: not explained by households' growth in the same states.** Household medians rose +1.5 points per $10,000 of state income, but not clearly (-1.0 to +4.1). Including them left the members' link at +3.6 (+1.8 to +5.4), and it is +3.5 measured against wealth groups. Weak evidence: the Census state medians are noisy and describe the typical household, much poorer than a typical member. The cause is still unknown.
- Scripts: `scripts/compare_households.py`. Results in Drive `processed`; the Fed series and Census state tables in `raw` (`household_wealth_sources_2026-12-22.zip`). Section and chart added to the study page.
- **Next (ideas):** trades, which are filed separately and would test well-timed buying and selling; or a plain-language write-up of the whole project.

## 2026-12-22: Rules for comparing members with ordinary households (set before seeing any result)

- **Two sources.** (1) Federal Reserve Distributional Financial Accounts, by quarter, from FRED: total wealth of the top 1%, next 9% and next 40% of households. (2) Census Bureau (SIPP) state tables: median household net worth without home equity, 2018 to 2024.
- **Question 1: do members gain more than households that started about as rich?** Each member is matched to the wealth group their starting estimate falls in, using the Fed's cutoffs (nearest survey year at or before the start). Anyone from $100,000 up to the 50% line goes in the "next 40%" group.
- **Household wealth is made to look like a disclosure:** net worth, minus real estate, plus home mortgages, minus consumer durables, minus defined-benefit pensions, divided by the number of households, fourth quarter of each report year.
- **Two measures, and both must agree before calling it a finding:** (a) the typical member's yearly growth minus the group's; (b) all members of a group added together (total end over total start) against the group. Reason: the Fed figures are group averages, which big winners pull up, so a typical person tends to trail them; (b) compares like with like but leans on the richest members.
- **Checks:** everyone matched one group higher (homes are missing from reports, so starts are understated); household net worth left whole; start of at least $500,000; reports at least 4 years apart; extremes pulled in.
- **Question 2: is the state-income link just what happens to households there?** Growth of each state's median from the 2018-2019 average to the 2023-2024 average. (a) Does it rise with state income? (b) Does the members' link (+3.5 points per $10,000) shrink by half or more once their state's household growth is included? States without a published figure are left out. The state medians are noisy, so a "no" here would be weak evidence.
- **Known limits:** the Fed groups aren't the same households over time, and nobody's saving is removed on either side.

## 2026-12-22: Regions and state income: result

- **Regions: no clear difference** (overall chance 0.91; every region's adjusted range includes zero; Holm all 1.00).
- **State income: a link, the first positive result in the project.** Planned main test: +3.5 points a year per $10,000 of state median household income (+1.7 to +5.2), adjusted for starting wealth, start year, chamber and party. Richer against poorer half of states: +3.8 (+0.7 to +6.9); unadjusted medians -6.1 and -8.5 (gap +2.4, -0.1 to +5.0). Rank chance 0.009, second measure 0.003. All planned checks agree (+2.1 to +3.7).
- **Extra tests, chosen after seeing it** (`scripts/check_state_income.py`): swapping whole states' incomes at random gave a slope this big in none of 5,000 tries; weakest after leaving out any one state +2.9 (New Jersey); adjusting for region +3.9, for kinds of starting assets +3.3; values drawn within reported ranges +3.3 (+0.9 to +5.8).
- **How to read it:** everyone still trails the market (medians -10.6, -8.3, -7.1, -5.3 from the poorest to the richest group of states). It doesn't show that Congress is the cause. Ordinary households in richer states may also gain more: higher pay, more saving, spouse's job. Saving isn't in the reports. About a dozen main questions were tested in the whole project, so one weak link by luck would be expected; this one is stronger than that.
- **Source:** Census Bureau ACS 2019 1-year ranking table R1901, from www2.census.gov (host allowed by the owner today, with api.census.gov, apps.bea.gov and fred.stlouisfed.org). The Census API needs a key, so the file was used instead. In Drive `raw`.
- **Chart page updated** with both results; results also in Drive `processed`.
- **Next (ideas):** compare with ordinary households in the same states over the same years, to see whether members differ from their neighbours; or collect trades. The original plan is complete.

## 2026-12-22: Rules for comparing regions and state income (set before seeing any result)

- **Who and what:** same people and measures as the party comparison (yearly growth minus the market, start of at least $100,000; second measure is dollars beyond the market, everyone). A person's state is the one in the cohort list. Independents are included.
- **Regions:** the Census Bureau's four (Northeast, Midwest, South, West). No other grouping will be tried.
- **Main region test:** one overall test of whether the four regions differ at all (10,000 shuffles of ranks). Then each region against the rest, allowing for four tries (Holm). A single region counts as a finding only if it passes that.
- **Richer and poorer states:** median household income by state, Census Bureau American Community Survey 2019 (the last normal year near the middle of the study). Main test: change in growth per $10,000 of state income. Also shown: people from states above and below the middle state.
- **Adjusted for:** starting wealth, start year, chamber and party, because the question is about states apart from party. People from the same state may be alike, so ranges allow for that (clustered by state).
- **Checks:** without party, extremes pulled in, start of at least $500,000, and leaving out each of the four biggest states in turn.
- **No ranking of single states:** only 11 have 10 or more people.

## 2026-12-22: Chart page for the full study

- New private page: "Congress wealth study", https://claude.ai/artifact/YGUfx5YiF3wKEknz6bbtvL (only the owner can open it). It shows growth against the market by party, committee gaps, company shares and industries, shares against committee oversight, a lookup of any one member, a table of all 315 people and the limits.
- **Kept separate from the 20-member pilot page** (https://claude.ai/artifact/WBjWhbYUNMtBYzF2Xs8c63), because the pilot has year-by-year charts and income that the full study lacks. A few figures differ slightly between them: the full study uses stricter rules on what counts.
- Built with `scripts/make_study_page.py`, which reads the result files so the figures can't drift from them. Images made with `scripts/export_study_plots.js`; they are in Drive `plots` as `full_study_1` to `full_study_4`.
- Valadao shows no figure in the lookup, since the start value is unreliable. Growth is only shown for people who started with at least $100,000.
- The page doesn't list the 42 individual committee and share matches by name; those stay in Drive.
- **Next:** compare regions, or richer and poorer states (single states have too few people). Set the grouping before looking at results. Optional later: trades, which are filed separately and not collected.

## 2026-12-22: Stock holdings done

**Done:** matched the shares in 323 last reports (213 of them for 2025; the rest 2015-2024, mostly people who left) to companies
and industries by the rules below (`scripts/stock_sectors.py`, `scripts/stock_holdings.py`).

**Results**
- 135 of 323 (42%) own shares in a listed company; 283 own a fund; 32 neither. Half of the owners hold 5 companies or fewer.
- Most widely held: Apple 42 members, Microsoft 39, Alphabet 33, Amazon 32, Procter & Gamble 26, JPMorgan Chase 26, Johnson &
  Johnson 25, Nvidia 24, Visa 22, ExxonMobil 21.
- Industries by members owning any: financials 82, technology 71, health care 67, industrials 62; defense 48. By value,
  technology is 35%, but the 10 largest owners hold 58% of all the value.
- **Members don't clearly own more of what their committees oversee** (share owning any, on against not on):
  House Financial Services 40% / 22%; Senate Banking 31% / 27%; Energy and Commerce 24% / 28%; Armed Services 8% / 16%;
  Ways and Means 19% / 20%; Senate Finance 22% / 29%.
- Financial Services is the nearest to a finding: luck 0.02 alone, 0.14 allowing for six tries; adjusted for wealth and party
  +10 points (-5 to +25). A hint at most.
- 42 cases of a member owning shares in an industry their committee oversees are listed by name in Drive. Legal and
  disclosed; many are small.

**Limits:** funds and blind trusts hide what is inside; spouse and children included; year-end only, so no trades; exchange
lists are from 2026, with older and renamed companies matched by hand. The adjusted and "part of shares" checks were planned,
except the one adjusted for owning any shares, which was added.

**In Drive:** `processed/full350_stock_holdings.txt`, `full350_company_shares.csv`, `full350_committee_share_matches.csv`;
`raw/company_lists_2026-12-22.zip`, `raw/committee_lists_2026-12-22.zip`.

**Next:** regions; a chart page for the full study. Possible: trades (separate reports, not collected).

## 2026-12-22: Stock holdings started; rules fixed in advance

Written before any count by company, industry or committee.

- **Who and when:** everyone in the 350 with a readable last report; holdings on December 31 of that report's year, by the
  member, spouse or dependent children. Lines worth nothing, or $1,000 or less, don't count.
- **Company shares** = shares and share options of a listed company, matched by ticker or name. Funds, bonds and private businesses
  are counted separately; what is inside a fund isn't looked into. Share classes and renamed companies count as one company.
- **Industries:** the S&P 500 list's sectors (GICS). For other companies, the exchange lists' industry, translated to the
  same sectors.
- **"Most widely held"** = number of members owning it, not dollars.
- **Committees and the industries they oversee:**
  Financial Services and Senate Banking: financials. Energy and Commerce: energy, utilities, health care, communication
  services. Armed Services: aerospace and defense, plus Leidos, SAIC, CACI, Booz Allen, Parsons, KBR and Palantir. Ways and Means
  and Senate Finance: health care (Medicare). Appropriations covers everything, so it isn't tested.
- **"On" a committee** = member on December 31 of the last report's year. Compared with others in the same chamber.
- **Main measure:** share of members who own any company in the industry, adjusted for total assets (log) and party.
- **Second measure, stock owners only:** the industry's part of their company shares by value (midpoints).
- Six committees tested; allow for six tries (Holm).
- Owning such shares is legal and has to be disclosed. A match shows a possible conflict of interest, not wrongdoing.

## 2026-12-22: Committee comparison done; no committee stands out

**Done:** worked out who sat on the seven committees fixed in advance, from all 214 dated versions of
`committee-membership-current.yaml` (unitedstates/congress-legislators, 2012-2026), and compared their net worth growth
(`scripts/compare_committees.py`).

**Result: no sign that any of the seven goes with faster growth.** Adjusted gap, on minus not on, points a year (95% range):

| Committee | People on it | Gap |
|---|---|---|
| House Ways and Means | 29 | -2.6 (-8.0 to +2.9) |
| House Financial Services | 38 | +0.9 (-4.7 to +6.5) |
| House Energy and Commerce | 33 | -0.5 (-5.0 to +4.0) |
| House Appropriations | 26 | +0.7 (-5.1 to +6.5) |
| House Armed Services | 44 | +1.1 (-3.5 to +5.6) |
| Senate Finance | 6 | -3.5 (-9.4 to +2.5): too few to judge |
| Senate Banking | 13 | -2.3 (-8.0 to +3.5): too few to judge |

- Allowing for seven tries, every committee's chance value is 1.00. The planned checks don't change it.
- Second measure (dollars beyond the market): Energy and Commerce members did a little worse (rank chance 0.03). With 14
  tests one such result is expected by luck about a third of the time, and it isn't adjusted for wealth: not a finding.
- Gaps under about 5-6 points a year could be missed.

**Decisions made while coding, before seeing results**
- "Two years" = 700 days, since a Congress starts on January 3 but reports are as of December 31.
- Compared with others who had at least two years in the same chamber between their reports.
- Lists dated before February 10 of odd years, and incomplete ones, are skipped (blank, partial or left over).

**In Drive (`processed`):** `full350_committee_comparison.txt`, `full350_committee_years.csv`.

**Next:** stock holdings (owner's idea), including whether members own shares in industries their committees oversee. Fix
the rules for matching companies to industries and committees before looking at results. Then regions.

## 2026-12-22: Full 350 collected; party comparison done

**Done**
- 641 of 700 reports were readable; 315 of the 350 people have both a first and a last one (178 R, 134 D, 3 I).
- All lines the script marked unclear (1,062 for the 270 new people) were read. 132 lines were decided by hand; reasons are in
  `scripts/reviewed_cohort.py`.
- Honest error rate: with yesterday's rules alone, before reading, 32 of the 270 new people (12%) were off by more than 25% at
  either end. Those found are fixed; the rate after reading isn't known.
- Reading check on new people: 32 random lines on 4 Senate pages and all lines visible on 8 random House pages; no mistakes.

**Result: no sign that either party gains more**
- Main measure, 276 people who started at $100,000+ (Valadao left out), of whom 274 are R or D: yearly growth minus the market,
  medians R -8.2, D -6.6. Adjusted gap R-D: -0.4 points a year, 95% range -3.6 to +2.8. So a gap much above 3-4 points is
  unlikely; smaller ones can't be ruled out.
- Second measure (dollars beyond the market, 311 people): no clear gap either (rank test 0.13).
- None of the eight checks changes that (`scripts/compare_party.py`; output is in Drive).
- Everyone: the median person trailed the S&P 500 by 7.8 points a year, but grew 5.8% a year (log), 2.3% after inflation.
  21% are ahead of the market at the midpoint; only Ellzey is clearly ahead having started above $100,000 (large bank CDs and
  bank shares appear by 2025; the source isn't stated). Five others clearly ahead started near or below zero.

**Decisions**
- Valadao is left out: ~$21M of dairy loans are listed, and it's unclear if the dairies' listed values are after those loans.
- Homes and second homes without rent are out, with their loans. Property sold before the year's end is out.
- Account totals are left out where the contents are listed too.
- Later than the pilot: a Tuberville beach house without rent is now out, so that total differs a little from the chart page.

**Limits:** values are ranges; homes, most federal retirement savings and spouses' pay are missing; the 35 people without
readable reports could differ.

**In Drive:** `raw/full350_filings_part1-13.zip`; `processed/full350_net_worth.csv`, `full350_lines_classified.zip`,
`full350_party_comparison.txt`.

**Next:** committees (rules below), then stock holdings (owner's idea, remind them), then regions.

## 2026-12-22: Full 350 started; analysis rules fixed in advance

Owner agreed to collect the other 300, and to merge into `main`. These rules were written before any party or committee
result was calculated from the 350, so that they can't be picked to suit an answer.

- **Main measure:** yearly growth in the midpoint net worth minus the S&P 500's over the same years (log growth).
  Only people who start with at least $100,000; an end value below $100,000 counts as $100,000. Starting wealth is known
  before the outcome, so this cut doesn't favor either result, and it avoids zero, negative and tiny starting values.
- **Second measure, everyone included:** dollars gained beyond the market, compared by rank.
- **Adjust for:** starting wealth (log), first year, chamber. Report medians as well as averages, with ranges of uncertainty.
- **Party:** Republicans against Democrats; the 3 independents are left out of that comparison.
- **Committees:** House Ways and Means, Financial Services, Energy and Commerce, Appropriations, Armed Services; Senate Finance,
  Banking. "On" = a member for at least 2 years between the two reports. No others are tested as findings.
- **Order of work:** party, committees, stock holdings (including the match with committees), regions.

## 2026-12-22: Idea to come back to (owner asked to be reminded)

- **Which companies, or categories of stocks, do members of Congress invest in?** Not started.
- Starting point: `trial50_lines_extracted.csv` in Drive already lists each holding by name, with its value range, for the
  50-member trial. Still needed: matching names to companies, and companies to industries. Funds would need their own category.
- Possible later link: do holdings match the member's committees?

## 2026-12-22: 50-member trial done

**Done**
- `select_cohort.py` lists the 350 people and draws the 50 at random (26 R, 24 D). `collect_cohort.py` downloads each one's
  first and last readable report. `build_cohort.py` totals both ends and compares with the market.
- 45 of the 50 have readable reports at both ends. Barr, Brat, Cartwright, Castro (TX) and Swalwell filed on paper at one or both.
- Across all 350, 315 (90%) have both ends listed as readable: 178 R, 134 D, 3 I. Not yet downloaded, so a few may fail.

**Error rate**
- Reading: 80 lines on 12 random House pages compared by eye with the page image, no mistakes. No Senate pages in that check.
- Deciding what counts (homes, mortgages, paid-off loans, double listing) is the weak point. Members whose net worth was
  off by more than 25% at either end (or $25,000 if tiny): 10 of 45 with the pilot's rules, 6 of 45 with improved rules, before
  hand decisions. The improved rules were written after seeing these same filings, so expect worse on new ones.
- All debts and all large or property lines were read. 20 lines were decided by hand; 19 of them were among the 163 lines that
  the script marks as unclear. So: improved rules plus reading the marked lines.

**Decisions**
- A property and its loan are both in or both out, the same way at both ends. Homes are out. Reasons are in `REVIEWED`
  in `build_cohort.py`. Judgment call: Brownley's Santa Monica home became a rental; left out at both ends.
- If a holding has no stated value (Pocan's business, first report), no "up" or "ahead" claim is made.
- McSally's 2018 and 2019 Senate reports are listed but no longer open, so the 2017 House report is used. Heitkamp's are not
  listed at all. Probably the Senate removes reports some years after a senator leaves (not confirmed).
- Some people file under other names (Ossoff as Thomas, Hinson as Arenholz): see `FILED_AS` and `HOUSE_LAST`.

**Results (not findings about parties: too few people)**
- 40 of 45 can't be told apart from the market, 4 are clearly behind (Arrington, Brownley, Burchett, Evans), 1 unknown (Pocan).
- Growth rates can't be worked out when net worth is zero or below at either end (5 of 45), and are wild for very small
  fortunes. Settle how to handle these before looking at party results.
- The spread seen here suggests 350 people can show a party gap of about 3-4 points a year, as planned.
- 2013-2016 House reports have no asset codes, so asset categories (not totals) are unreliable for those years.

**Data in Drive:** `raw/trial50_filings_part1of2.zip` and `part2of2`; `processed/cohort_350_members.csv`,
`trial50_net_worth_v2.csv`, `trial50_lines_classified.csv`, `trial50_lines_extracted.csv`.

**Next:** if the owner agrees, collect the other 300 (`collect_cohort.py ... all`), read the marked lines by hand, then
hand-check a fresh random sample to get an honest error rate. Then party, committees, regions.

## 2026-12-21: Stopping point

- The user OK'd the larger-comparison plan below. The 50-member trial has not been started.
- Start here next time: pick 50 at random from the 350 (fixed random seed), collect first and last year-end reports, extract, hand-check a sample, report the error rate before doing the rest. Check how many of the 30 Senate entrants have readable reports.
- Everything needed is in this repository and Drive (`raw`, `processed`, `plots`). The six scans typed in by hand are the `scan_...` rows in `processed/pilot_lines_extracted.csv`. House yearly indexes can be downloaded again from the House Clerk.
- The user accepted the Senate site's terms on 2026-12-21. Leave about 3 seconds between Senate requests; faster got refused.
- Chart page (private to the user): https://claude.ai/artifact/WBjWhbYUNMtBYzF2Xs8c63

## 2026-12-21: Plan for the larger comparison (approved)

- Who: everyone who first entered Congress 2013-2022 and served at least 4 years. 350 people: 198 R, 149 D, 3 I; 320 started in the House, 30 in the Senate. 122 have left; they are included so the study isn't only about those who stayed.
- Why those years: House electronic filing starts about 2013. 283 of the 320 House entrants have a readable report near both start and end; 37 have paper at one end or both. Senate share not checked yet.
- Reports: first and last year-end report each (about 700), not every year.
- Measure: yearly growth in net worth minus the market's over the same years. Also report growth after inflation and outside income.
- Main test, fixed in advance: Republicans vs Democrats, adjusted for starting wealth, start year and chamber. Then committees with money influence: Ways and Means, Financial Services, Energy and Commerce, Appropriations, Armed Services, and Senate Finance and Banking. Committee history comes from dated versions of the congress-legislators lists, late 2012 on.
- What it can detect, from the pilot's spread (rough, only 20 people): party gap of about 3-4 points a year; a committee holding 10% of members, about 5-6 points, more after allowing for several tests. Smaller gaps would be missed.
- States: 48 states but only 11 with 10 or more members, so no state ranking. Compare regions or state income instead.
- Stage 1: 50 random members from the list, to see how well the automatic sorting copes; hand-check a sample. Stage 2: the rest. Stage 3: analysis.

## 2026-12-21: Compared with the stock market

- `compare_market.py` asks what each starting net worth would be at the end of 2025 if all of it had been in an S&P 500 fund (dividends reinvested, no fees or tax, nothing added or spent). Result: Drive `processed/pilot_vs_market.csv`; new first section on the chart page.
- Rule: "clearly" ahead or behind only when the two ranges don't touch. Nobody is clearly ahead. Clearly behind: Smith, Tuberville, Baldwin, DesJarlais, Lummis, Cotton. The other 14 can't be settled.
- Estimates above the market: Kim, Castor, Suozzi, Yakym, Hawley (level). Saving about $91K, $136K and $232K a year would explain Kim, Castor and Suozzi, so the lead is not evidence of anything unusual.
- Sturdiness: Smith and Tuberville hold from every start year. Cotton flips if returns are 7% lower. DesJarlais and Lummis are behind only from their scanned first filing. Evans is behind if measured from 2016-2019.
- After inflation: Castor, Suozzi and Kim clearly up; Lummis clearly down; Evans and Hawley no longer clear.
- Market data: Robert Shiller's monthly S&P 500 series (github.com/datasets/s-and-p-500; source copy in Drive `raw`). Monthly averages, so 2014-2025 was checked against published yearly returns quoted in search results: within about 5%. The reference sites themselves are blocked here.
- Decision: the ranges are too wide to judge most single members, so the next question should be about groups.
- New Drive folder `plots`: one PNG per chart from `export_plots.js`, plus the full page as HTML. Replace them when the page changes.
- Fixed: Yakym's bars ran off the scale in the asset chart after the earlier correction.
- Next: party, state and committee comparison with many more members.

## 2026-12-21: Years in between added; one correction

- Correction: the first charts counted Yakym's own home in 2025. Net worth estimate is $5.0M, not $5.7M. No headline result changed. Older copies in Drive are renamed "OUTDATED ...".
- Downloaded every House and Senate yearly report and amendment for the 20 members (321 reports) with `collect_years.py`. Drive `raw`: `yearly_filings_2007-2025_part1of5.zip` to `part5of5.zip` (split because the Drive connector takes about 7 MB at most).
- `build_years.py` -> Drive `processed/pilot_by_year.csv` (190 member-years, net worth range and outside income); all lines in `pilot_lines_extracted_all_years.csv`. Same chart page, two new sections.
- Rules added: the last report filed for a year wins (amendments compared were complete refilings; Davidson's first 2019 report was $54M, corrected to $4M). Income leaves out the House salary when listed and withdrawals or rollovers of own retirement savings. Income is blank for new-member forms, which cover odd periods. Kim's rental house (2021-22) left out with its loan, as the two loans can't be told apart.
- Every large jump was traced to its lines. Suozzi 2024: Nvidia. Lummis: a $5M-$25M bank loan listed 2019-20, gone 2021, another in 2025. Hawley 2019: spouse's ranch share. Tuberville 2024: shares gone. Evans: whole rise is between a sparse 2015 campaign form and the 2017 report, so may be fuller reporting.
- Not done: 27 scanned reports, never read: Castor and Baldwin 2008-12, DesJarlais 2011-12, Lummis 2009-16, Cotton 2012-18. The six scans typed in earlier still have no second check. Not adjusted for inflation or the market.
- Next: read the scans, or compare growth with the stock market, before adding members.

## 2026-12-21: Pilot data extracted, first charts

- Extracted every asset, debt and income line for all 20 members (early filing and 2025), sorted them into categories, and drew the two charts.
- Charts: https://claude.ai/artifact/WBjWhbYUNMtBYzF2Xs8c63 (private to the user). Drive `processed`: `pilot_net_worth.csv`, `pilot_income_2025.csv`, `pilot_lines_classified.csv` (every line, its category, whether counted), `pilot_lines_extracted.csv` (raw lines, including scans typed in by eye).
- Scripts: `extract_filings.py` -> `build_summary.py` -> `make_charts.py`. Rebuild from `pilot_lines_extracted.csv` in a folder of its own.
- Rules, with reasons: homes and home loans left out (homes usually need not be listed, their loans often are); loans called only "mortgage" treated as home loans except Lummis's Pinnacle Bank loan (fits listed ranch land); loan guarantees and vehicle loans left out; "over $1,000,000" counted as $1,000,000; unstated pensions left out; income inside retirement accounts and fees paid to charity left out of income. Federal salary added as $174,000.
- Amended filings used where they replace the original. Doubt: the period dates on Davidson's 2016 amendment look like a typo, and it adds a $1M-$5M payment agreement.
- Result: 5 of 20 clearly higher (lowest 2025 total above highest early total): Castor, Evans, Suozzi, Kim, Hawley. None clearly lower; 15 overlap. Evans and Hawley only just qualify. 8 of 20 had more outside income than salary in 2025 even at the lowest figures.
- Not done: a second check of the six typed-in scans; adjustment for inflation or the market; explaining single large changes (e.g. Lummis).
- Next: user reviews charts and categories, then decide on more members, or on yearly filings for these 20, before any party, state or committee comparison.

## 2026-12-21: Senate filings collected

- The user accepted the Senate site's terms (no unlawful, commercial, credit-rating or solicitation use of the reports; news media excepted from the commercial ban). Keep to them in anything built from this data.
- Collected: 2025 annual reports for all 10 senators, as web pages with tables; early reports for each, from the House for Baldwin, Rosen, Kim, Lummis and Cotton, who served there first.
- Also collected amendments to the early filings where found, House members included (Evans, Suozzi, Moolenaar, Fletcher, Davidson, Yakym). Not yet compared with the originals. Amendments to the 2025 filings were not looked for separately; none showed in the search results.
- The pilot now has an early and a 2025 filing for all 20 members. Six early filings are scans without text: Castor, DesJarlais, Moolenaar, Baldwin, Lummis, Cotton.
- "Early" is not always "on arrival": Baldwin's is from 2008, but Baldwin entered in 1999; online House records start in 2008.
- Data: `raw/senate_pilot_filings_and_amendments_2026-12-21.zip` in Google Drive.
- Next: extract assets, debts and income, compare amendments with originals, agree categories.

## 2026-12-21: Disclosure sites tested, House filings collected

- The user added the three sites to the environment's allowed list.
- House (disclosures-clerk.house.gov): works. Yearly indexes 2008-2026 at `/public_disc/financial-pdfs/{year}FD.zip`; filings at `/public_disc/financial-pdfs/{year}/{DocID}.pdf`.
- Senate (efdsearch.senate.gov): opens, but searching requires accepting legal terms on use of the reports. Waiting for the user's decision. Covers 2012 onward.
- OpenSecrets: refuses automated visitors (HTTP 403, Cloudflare check). Decided not to work around it; anything from there must be downloaded by the user.
- Collected an early and a 2025 filing for each of the 10 House members. 17 of 20 PDFs contain text; the early ones for Castor, DesJarlais and Moolenaar are scans and need OCR or reading by eye.
- Early filing chosen: new-member report if there is one, else candidate report, else earliest annual report. Castor's is from 2008, though Castor entered in 2007.
- Watch out: some filings were later amended (e.g. Suozzi, Yakym, Evans); the originals were collected, so amendments must be checked. The index also lists a different Fletcher (Crystal Lee, TX).
- Senators Baldwin, Rosen, Kim, Lummis and Cotton have earlier House filings in the House index, not yet downloaded.
- Data: `raw/house_pilot_filings_2026-12-21.zip` in Google Drive (PDFs, indexes, and a list of document numbers).
- Next: Senate filings; then extract assets, debts and income from the PDFs and agree categories.

## 2026-12-21: Pilot design and member list

- Decided (user): two charts, not one. (1) Net worth by asset type, debts below zero. (2) Yearly income by source. Reason: net worth is a total at one date; income is a yearly flow.
- Decided (user): pilot of 20 members first, comparing first available filing with latest.
- Done: `scripts/select_pilot.py` picks the 20 at random with a fixed seed: 5 per chamber and party, spread over years of entry, no state twice. The script's header gives the full rules. Input: github.com/unitedstates/congress-legislators, downloaded today.
- Data: `processed/pilot_members.csv` in Google Drive. Uploading from a session works.
- Limits: 20 members test the method; they are too few to compare parties, states or committees. Committees listed are current only. Check breaks in service (Suozzi, Lummis) when measuring growth.
- Blocked: disclosures-clerk.house.gov, efdsearch.senate.gov and www.opensecrets.org are not on the cloud environment's allowed list. A request from the session to add them was rejected by the service; the user needs to add them in the environment's Network access settings.
- Next: once unblocked, get first and latest filings for the 20 into `raw`, then agree asset and income categories.

## 2026-12-21: Research questions (first draft)

- Question 1 (user): does the net worth of members of Congress change, and how? Apart from the federal salary, where does their money come from? Chart idea: stacked bars, one per member, height = net worth, split into a handful of source categories.
- Question 2 (user, related): is getting richer linked to party, to state regardless of party, or to committee assignments?
- Issue raised by Claude, not decided: net worth is a total at one date, while income sources are yearly flows, so one bar may not be able to show both. Proposed: one chart of net worth by asset type, one of yearly income by source.
- Next: agree the chart design and the years and members for a pilot; check data sources.

## 2026-12-21: Google Drive check

- Confirmed from a cloud session: `Politics/CongressWealth` is visible through the Google Drive connector, with `raw` and `processed` subfolders. Both are empty.
- Not tested: uploading to or downloading from the folder.
- Next: define the research question and data sources.

## 2026-12-21: Setup

- Decided: code and notes live in GitHub; data lives in Google Drive.
- Decided: main workspace is Claude Code in the cloud (claude.ai/code), so work can move between machines.
- Next: connect GitHub at claude.ai/code, confirm Google Drive is reachable from a cloud session, define the research question and data sources.
