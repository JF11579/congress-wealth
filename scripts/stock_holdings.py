"""Which companies and industries members own shares in, and whether their committees oversee them.

Rules were fixed in NOTES.md (2026-12-22) before any count.
Usage: python3 -B scripts/stock_holdings.py COHORT_LINES_CSV COHORT_CSV COMMITTEE_LISTS_DIR SYMBOLS_DIR OUT_DIR
"""
import csv
import math
import re
import sys
from collections import Counter, defaultdict
from datetime import date

import numpy as np
from compare_committees import NAMES, seats
from compare_party import ols
from stock_sectors import CO, EN, F, FUND, HC, UT, Matcher

OVERSEES = {"HSBA": {F}, "SSBK": {F}, "HSIF": {EN, UT, HC, CO}, "HSAS": {"Defense"}, "HSWM": {HC}, "SSFI": {HC}}
FUND_TYPE = r"^(MF|EF|HE|IH|5P|5F)$|Mutual Fund|Investment Fund|Exchange Traded"


def value(text):
    v = [float(x.replace(",", "")) for x in re.findall(r"\$([\d,]+)", text)][:2]
    return sum(v) / len(v) if v and max(v) > 1000 else 0


def shuffled(y, on, rng, n=10_000):
    seen = abs(y[on == 1].mean() - y[on == 0].mean())
    return sum(abs(y[p == 1].mean() - y[p == 0].mean()) >= seen - 1e-12 for p in (rng.permutation(on) for _ in range(n))) / n


def main(lines_csv, cohort_csv, lists, symbols, out):
    rng = np.random.default_rng(20261222)
    people = {r["bioguide"]: r for r in csv.DictReader(open(cohort_csv))}
    held, match = seats(lists), Matcher(symbols)
    who, rows = {}, []
    for r in csv.DictReader(open(lines_csv)):
        if r["end"] != "last":
            continue
        p = people[r["bioguide"]]
        m = who.setdefault(r["bioguide"], dict(member=r["member"], party=p["party"], year=int(r["year"]), assets=0, funds=False, own=defaultdict(float)))
        v = value(r["value"])
        if r["kind"] != "asset" or r["counted"] != "True" or not v:
            continue
        m["assets"] += v
        x = match.match(r["name"], r["type"])
        if x:
            t, company, sector, defense = x
            company = re.split(r"(?i),? (inc\b|corp|company|co\.|plc|ltd|class|common|\(|ordinary|limited|american dep|holdings)", company)[0].strip()
            m["own"][company, sector, defense] += v
            rows.append(dict(member=r["member"], bioguide=r["bioguide"], party=p["party"], year=r["year"], company=company, sector=sector,
                             defense=int(defense), value=r["value"], owner=r["owner"], as_listed=r["name"]))
        elif re.search(FUND_TYPE, r["type"]) or re.search(FUND, r["name"], re.I):
            m["funds"] = True
    for b, m in who.items():
        end, p = date(m["year"], 12, 31), people[b]
        m["senate"] = p["first_chamber"] == "Senate" or bool(p["senate_start"]) and date.fromisoformat(p["senate_start"]) <= end
        m["on"] = {c for c in NAMES if any(a <= end < z for a, z in held[c, b])}
    n = len(who)
    owners = [m for m in who.values() if m["own"]]
    print(f"{n} members with a readable last report; years {dict(sorted(Counter(m['year'] for m in who.values()).items()))}")
    print(f"own shares in at least one listed company: {len(owners)} ({len(owners) / n:.0%}); own a fund: {sum(m['funds'] for m in who.values())}; "
          f"neither: {sum(not m['own'] and not m['funds'] for m in who.values())}")
    counts = sorted(len(m["own"]) for m in owners)
    print(f"companies per owner: median {np.median(counts):.0f}, most {counts[-1]}; {sum(c >= 50 for c in counts)} own 50 or more")
    firms, sectors, money = Counter(), Counter(), Counter()
    label = {}
    for m in owners:
        for (c, s, d) in m["own"]:
            label[c] = s
        firms.update({c for c, s, d in m["own"]})
        sectors.update({s for c, s, d in m["own"]} | ({"(Defense)"} if any(d for c, s, d in m["own"]) else set()))
        for (c, s, d), v in m["own"].items():
            money[s] += v
    print("\nMOST WIDELY HELD COMPANIES (members)")
    for c, k in firms.most_common(30):
        print(f"  {k:4} {c} ({label[c]})")
    print("\nINDUSTRIES: members owning any | part of all company shares by value | average part within each owner")
    part = {s: np.mean([sum(v for (c, t, d), v in m["own"].items() if t == s) / sum(m["own"].values()) for m in owners]) for s in money}
    for s, k in sectors.most_common():
        print(f"  {k:4} ({k / n:.0%}) {s}" + (f" | {money[s] / sum(money.values()):.0%} | {part[s]:.0%}" if s in money else ""))
    top = sorted(owners, key=lambda m: -sum(m["own"].values()))
    print(f"  the 10 largest owners hold {sum(sum(m['own'].values()) for m in top[:10]) / sum(money.values()):.0%} of the value")
    with open(f"{out}/full350_company_shares.csv", "w", newline="") as f:
        w = csv.DictWriter(f, rows[0]); w.writeheader(); w.writerows(rows)

    print("\nCOMMITTEES: owning shares in an industry the committee oversees")
    ps, matches = [], []
    for c, industries in OVERSEES.items():
        hit = lambda k: k[1] in industries or k[2] and "Defense" in industries
        pool = [(b, m) for b, m in who.items() if m["senate"] == (c[0] == "S")]
        on = np.array([float(c in m["on"]) for _, m in pool])
        y = np.array([100.0 * any(hit(k) for k in m["own"]) for _, m in pool])
        logs = np.array([math.log(max(m["assets"], 1000)) for _, m in pool])
        rep = np.array([float(m["party"] == "Republican") for _, m in pool])
        any_share = np.array([float(bool(m["own"])) for _, m in pool])
        print(f"\n{NAMES[c]} ({', '.join(sorted(industries))}): {int(on.sum())} on, {int((1 - on).sum())} not")
        print(f"  own any: on {y[on == 1].mean():.0f}% ({int(y[on == 1].sum() / 100)}), not {y[on == 0].mean():.0f}%; adjusted gap "
              "{:+.0f} points ({:+.0f} to {:+.0f})".format(*ols(y, [on, logs, rep])))
        ps.append((shuffled(y, on, rng), NAMES[c]))
        print(f"  chance of a gap this big by luck: {ps[-1][0]:.3f}")
        print("  extra check, also adjusted for owning any company shares: {:+.0f} ({:+.0f} to {:+.0f})".format(*ols(y, [on, logs, rep, any_share])))
        own = [i for i, (_, m) in enumerate(pool) if m["own"]]
        z = np.array([100 * sum(v for k, v in pool[i][1]["own"].items() if hit(k)) / sum(pool[i][1]["own"].values()) for i in own])
        print(f"  part of company shares, owners only ({int(on[own].sum())} on): on {z[on[own] == 1].mean():.0f}%, not {z[on[own] == 0].mean():.0f}%; adjusted gap "
              "{:+.0f} ({:+.0f} to {:+.0f}); luck {:.3f}".format(*ols(z, [on[own], logs[own], rep[own]]), shuffled(z, on[own], rng)))
        for b, m in pool:
            mine = {k[0]: v for k, v in m["own"].items() if hit(k)}
            if c in m["on"] and mine:
                matches.append(dict(committee=NAMES[c], member=m["member"], bioguide=b, party=m["party"], year=m["year"], companies=len(mine),
                                    rough_value=round(sum(mine.values())), names="; ".join(sorted(mine, key=lambda x: -mine[x]))))
    worst = 0
    print("\nAllowing for six tries (Holm), main measure:")
    for i, (p, name) in enumerate(sorted(ps)):
        worst = max(worst, min(1, p * (len(ps) - i)))
        print(f"  {name}: {worst:.2f}")
    with open(f"{out}/full350_committee_share_matches.csv", "w", newline="") as f:
        w = csv.DictWriter(f, matches[0]); w.writeheader(); w.writerows(sorted(matches, key=lambda r: (r["committee"], -r["rough_value"])))


if __name__ == "__main__":
    main(*sys.argv[1:])
