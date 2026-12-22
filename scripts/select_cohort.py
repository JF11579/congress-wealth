"""List everyone in the larger comparison and draw the random trial group.

Usage: python3 scripts/select_cohort.py INPUT_DIR OUTPUT_CSV
INPUT_DIR holds legislators-current.yaml and legislators-historical.yaml from
github.com/unitedstates/congress-legislators (main).

In: voting members who first entered either chamber 2013-2022 and whose last term year is at
least 4 years after their first, whether or not they are still in Congress.
trial = 1 for 50 drawn at random from the whole list with a fixed seed (no balancing).
"""
import csv, datetime, random, sys
from collections import Counter
from pathlib import Path
import yaml

SEED, SIZE = 20261222, 50
NON_STATES = {"DC", "PR", "GU", "VI", "AS", "MP"}
AS_OF = "2026-12-21"


def main(folder, out):
    rows = []
    for name, current in (("legislators-current.yaml", 1), ("legislators-historical.yaml", 0)):
        for m in yaml.load((Path(folder) / name).read_text(encoding="utf-8"), Loader=getattr(yaml, "CSafeLoader", yaml.SafeLoader)):
            t = m["terms"]; first, last = t[0], t[-1]
            start, end = str(first["start"]), min(str(last["end"]), AS_OF)
            if last["state"] in NON_STATES or not "2013" <= start[:4] <= "2022" or int(end[:4]) - int(start[:4]) < 4:
                continue
            n = m["name"]
            rows.append(dict(bioguide=m["id"]["bioguide"], last=n["last"], first=n["first"], nickname=n.get("nickname", ""), party=last["party"],
                state=last["state"], first_chamber={"rep": "House", "sen": "Senate"}[first["type"]], last_chamber={"rep": "House", "sen": "Senate"}[last["type"]],
                start=start, end=end, current=current,
                districts=" ".join(sorted({f'{x["state"]}{x["district"]:02d}' for x in t if x["type"] == "rep"})),
                senate_start=min((str(x["start"]) for x in t if x["type"] == "sen"), default="")))
    rows.sort(key=lambda r: r["bioguide"])
    pick = set(random.Random(SEED).sample([r["bioguide"] for r in rows], SIZE))
    for r in rows: r["trial"] = int(r["bioguide"] in pick)
    with open(out, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    for tag, q in (("all", rows), ("trial", [r for r in rows if r["trial"]])):
        print(tag, len(q), Counter(r["party"] for r in q), Counter((r["first_chamber"], r["last_chamber"]) for r in q), "left", sum(not r["current"] for r in q))


if __name__ == "__main__":
    main(*sys.argv[1:])
