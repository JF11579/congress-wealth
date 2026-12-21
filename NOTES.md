# Project notes

Newest entries first. Each entry: what was done, what was decided and why, what is next.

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
