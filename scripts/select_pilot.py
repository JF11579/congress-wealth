"""Pick a random, balanced pilot sample of 20 current members of Congress.

Usage: python3 scripts/select_pilot.py INPUT_DIR OUTPUT_CSV
INPUT_DIR holds, from github.com/unitedstates/congress-legislators (main):
legislators-current.yaml, committees-current.yaml, committee-membership-current.yaml

Each chamber x party group gets 5 members by year they FIRST entered Congress
(either chamber): 1 before 2013, 2 in 2013-2018, 2 in 2019-2022. Members who
arrived later are left out: too few yearly filings to show change. Independents
and non-voting delegates are left out. No state appears twice.
"""
import csv, random, sys
from collections import Counter
from pathlib import Path
import yaml

SEED = 20261221
BANDS = [("before 2013", 0, 2012, 1), ("2013-2018", 2013, 2018, 2), ("2019-2022", 2019, 2022, 2)]
NON_STATES = {"DC", "PR", "GU", "VI", "AS", "MP"}


def load(folder, name):
    return yaml.load((Path(folder) / name).read_text(encoding="utf-8"),
                     Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader))


def main(folder, out):
    names = {c["thomas_id"]: c["name"] for c in load(folder, "committees-current.yaml")}
    committees = {}
    for code, people in load(folder, "committee-membership-current.yaml").items():
        if code in names:  # full committees only
            for p in people:
                committees.setdefault(p["bioguide"], []).append(names[code])

    pool = {}
    for m in load(folder, "legislators-current.yaml"):
        term = m["terms"][-1]
        year = int(min(str(t["start"]) for t in m["terms"])[:4])
        if term["state"] in NON_STATES or term["party"] not in ("Democrat", "Republican"):
            continue
        for band, lo, hi, _ in BANDS:
            if lo <= year <= hi:
                bio = m["id"]["bioguide"]
                pool.setdefault((term["type"], term["party"], band), []).append({
                    "bioguide": bio,
                    "name": m["name"].get("official_full") or f'{m["name"]["first"]} {m["name"]["last"]}',
                    "chamber": {"sen": "Senate", "rep": "House"}[term["type"]],
                    "party": term["party"], "state": term["state"],
                    "first_entered_congress": year, "entry_band": band,
                    "current_committees": "; ".join(sorted(committees.get(bio, []))),
                })

    rng, picked, states = random.Random(SEED), [], set()
    need = {b[0]: b[3] for b in BANDS}
    # Smallest groups first, so the one-per-state rule cannot starve them.
    for key in sorted(pool, key=lambda k: (len(pool[k]), k)):
        group = sorted(pool[key], key=lambda r: r["bioguide"])
        rng.shuffle(group)
        chosen = []
        for r in group:
            if len(chosen) < need[key[2]] and r["state"] not in states:
                chosen.append(r)
                states.add(r["state"])
        print(key, "available:", len(group), "picked:", len(chosen))
        picked += chosen
    if len(picked) != 20:
        sys.exit(f"Expected 20 members, got {len(picked)}")
    picked.sort(key=lambda r: (r["chamber"], r["party"], r["first_entered_congress"], r["name"]))
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(picked[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(picked)
    print(Counter((r["chamber"], r["party"]) for r in picked))


if __name__ == "__main__":
    main(*sys.argv[1:])
