"""Compare net worth growth on and off seven committees, by the rules fixed in NOTES.md (2026-12-22) before any result.

Usage: python3 -B scripts/compare_committees.py COHORT_NET_WORTH_CSV COHORT_CSV LISTS_DIR OUT_CSV
LISTS_DIR holds every dated version of committee-membership-current.yaml from github.com/unitedstates/congress-legislators,
named YYYY-MM-DD_<commit>.yaml.
"""
import csv
import glob
import os
import re
import sys
from collections import defaultdict
from datetime import date, timedelta

import numpy as np
from compare_party import FLOOR, boot, controls, growth, ols, shuffle_p
from reviewed_cohort import UNUSABLE

NAMES = {"HSWM": "House Ways and Means", "HSBA": "House Financial Services", "HSIF": "House Energy and Commerce",
         "HSAP": "House Appropriations", "HSAS": "House Armed Services", "SSFI": "Senate Finance", "SSBK": "Senate Banking"}
ON_DAYS = 700  # "two years", with slack for a Congress that starts on January 3


def seats(folder):
    """{(committee, bioguide): [(from, to), ...]}"""
    lists = defaultdict(lambda: defaultdict(list))
    for f in sorted(glob.glob(f"{folder}/*.yaml")):
        day = date.fromisoformat(os.path.basename(f)[:10])
        # early in a new Congress the lists are blank, partial or left over from the last one
        if day.year % 2 and day < date(day.year, 2, 10):
            continue
        for block in re.split(r"(?m)^(?=[A-Z]{4}\w*:)", open(f).read()):
            code = block.split(":")[0]
            if code in NAMES:
                lists[code][day.year - (day.year + 1) % 2].append((day, set(re.findall(r"bioguide: (\w+)", block))))
    out = defaultdict(list)
    for code, congresses in lists.items():
        for year, versions in congresses.items():
            full = max(len(v) for _, v in versions)
            versions = [(d, v) for d, v in versions if len(v) >= 0.85 * full]
            for i, (d, people) in enumerate(versions):
                a = date(year, 1, 3) if i == 0 else d
                b = versions[i + 1][0] if i + 1 < len(versions) else date(year + 2, 1, 3)
                for p in people:
                    out[code, p].append((a, b))
    return out


def days(spans, a, b):
    return sum(max((min(b, y) - max(a, x)).days, 0) for x, y in spans)


def main(net_worth_csv, cohort_csv, folder, out_csv):
    rng = np.random.default_rng(20261222)
    people = {r["bioguide"]: r for r in csv.DictReader(open(cohort_csv))}
    held = seats(folder)
    rows = [r for r in csv.DictReader(open(net_worth_csv)) if r["bioguide"] not in UNUSABLE]
    table = []
    for r in rows:
        p = people[r["bioguide"]]
        r["senate"] = p["first_chamber"] == "Senate"
        a, b = date(int(r["first_year"]), 12, 31), date(int(r["last_year"]), 12, 31)
        r["span"] = (b - a).days
        # days in each chamber between the two reports
        moved = date.fromisoformat(p["senate_start"]) if p["senate_start"] else (a if r["senate"] else b)
        r["house_days"], r["senate_days"] = max((min(b, moved) - a).days, 0), max((b - max(a, moved)).days, 0)
        for c in NAMES:
            r[c] = days(held[c, r["bioguide"]], a, b)
        table.append({"bioguide": r["bioguide"], "member": r["member"], "party": r["party"],
                      **{f"{NAMES[c]} years": round(r[c] / 365.25, 1) for c in NAMES}})
    with open(out_csv, "w", newline="") as f:
        w = csv.DictWriter(f, table[0])
        w.writeheader()
        w.writerows(table)

    print("Yearly growth minus the market, points a year; people who started at $100,000 or more.")
    print("Compared with others who had at least two years in the same chamber between their reports.")
    ps = []
    for c, name in NAMES.items():
        own = "house_days" if c[0] == "H" else "senate_days"
        pool = [r for r in rows if r[own] >= ON_DAYS]
        s = [r for r in pool if float(r["start_mid"]) >= FLOOR]
        y, on = np.array([growth(r) for r in s]), np.array([float(r[c] >= ON_DAYS) for r in s])
        print(f"\n{name}: {int(on.sum())} on, {int((1 - on).sum())} not")
        for label, fn in (("median", np.median), ("average", np.mean)):
            low, high = boot(fn, y[on == 1], y[on == 0], rng)
            print(f"  {label}: on {fn(y[on == 1]):+.1f}  not {fn(y[on == 0]):+.1f}  gap {fn(y[on == 1]) - fn(y[on == 0]):+.1f} ({low:+.1f} to {high:+.1f})")
        print("  adjusted gap: {:+.1f} ({:+.1f} to {:+.1f})".format(*ols(y, [on] + controls(s))))
        ps.append((shuffle_p(y, on, rng), name))
        print(f"  chance of a rank gap this big if the committee didn't matter: {ps[-1][0]:.3f}")
        gain = np.array([(float(r["end_mid"]) - float(r["start_mid"]) * float(r["market_multiple"])) / 1000 for r in pool])
        o2 = np.array([float(r[c] >= ON_DAYS) for r in pool])
        print(f"  second measure, $ thousand beyond the market, {int(o2.sum())} on: median on {np.median(gain[o2 == 1]):,.0f}, not {np.median(gain[o2 == 0]):,.0f}, rank chance {shuffle_p(gain, o2, rng):.3f}")
        party = np.array([float(r["party"] == "Republican") for r in s])
        cut = np.clip(y, *np.percentile(y, [5, 95]))
        half = np.array([float(r[c] >= r["span"] / 2) for r in s])
        big = np.array([float(r["start_mid"]) >= 5 * FLOOR for r in s])
        checks = [("also adjusted for party", ols(y, [on] + controls(s) + [party])), ("extremes pulled in", ols(cut, [on] + controls(s))),
                  ("on for at least half the time", ols(y, [half] + controls(s))),
                  ("start at least $500,000", ols(y[big], [on[big]] + [x[big] for x in controls(s)]))]
        print("  checks: " + "; ".join("{} {:+.1f} ({:+.1f} to {:+.1f})".format(n, *v) for n, v in checks))
    print("\nAllowing for seven tries (Holm), main measure:")
    worst = 0
    for i, (p, name) in enumerate(sorted(ps)):
        worst = max(worst, min(1, p * (len(ps) - i)))
        print(f"  {name}: {worst:.2f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
