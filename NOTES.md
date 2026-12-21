# Project notes

Newest entries first. Each entry: what was done, what was decided and why, what is next.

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
