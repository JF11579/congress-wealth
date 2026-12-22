"""Compare members' net worth growth with ordinary households', by the rules fixed in NOTES.md (2026-12-22).

Usage: python3 -B scripts/compare_households.py COHORT_NET_WORTH_CSV COHORT_CSV STATE_INCOME_CSV FED_DIR STATE_MEDIANS_CSV
FED_DIR holds one FRED csv per series in SERIES; STATE_MEDIANS_CSV has columns state, year, median (net worth without home equity).
"""
import csv
import math
import sys
from collections import defaultdict

import numpy as np
from compare_party import FLOOR, controls
from compare_regions import clustered, party, ranks
from reviewed_cohort import UNUSABLE

GROUPS = ["next 40%", "next 9%", "top 1%"]
# net worth, real estate, home mortgages, consumer durables, defined-benefit pensions ($ million); then household count and lowest net worth in the group
SERIES = {
    "next 40%": ["WFRBLN40080", "WFRBLN40056", "WFRBLN40075", "WFRBLN40057", "WFRBLDBPN40", "WFRBLN40301", "WFRBLN40302"],
    "next 9%": ["WFRBLN09053", "WFRBLN09029", "WFRBLN09048", "WFRBLN09030", "WFRBLDBPN09", "WFRBLN09303", "WFRBLN09304"],
    "top 1%": ["WFRBLT01026", "WFRBLT01002", "WFRBLT01021", "WFRBLT01003", "WFRBLTOP1DBP", None, "WFRBL99T999309"],
}
COUNTS_TOP = ["WFRBL99T999308", "WFRBLTP1310"]


def load(folder, name):
    rows = list(csv.reader(open(f"{folder}/{name}.csv")))[1:]
    return {d: float(v) for d, v in rows if v not in ("", ".")}


def household_wealth(folder):
    """Dollars per household at year end: like a disclosure, and whole net worth."""
    like, whole, cutoff = {}, {}, {}
    for g, names in SERIES.items():
        worth, homes, loans, goods, pension = (load(folder, n) for n in names[:5])
        counts = [load(folder, n) for n in ([names[5]] if names[5] else COUNTS_TOP)]
        cutoff[g] = {int(d[:4]): v for d, v in load(folder, names[6]).items()}
        for y in range(2012, 2026):
            q = f"{y}-10-01"
            n = sum(c[q] for c in counts)
            like[g, y] = 1e6 * (worth[q] - homes[q] + loans[q] - goods[q] - pension[q]) / n
            whole[g, y] = 1e6 * worth[q] / n
    return like, whole, cutoff


def group(start, year, cutoff):
    found = GROUPS[0]
    for g in GROUPS[1:]:
        if start >= cutoff[g][max(y for y in cutoff[g] if y <= year)]:
            found = g
    return found


def line(name, v, rng):
    draws = rng.choice(v, (10_000, len(v)))
    m, a = np.percentile(np.median(draws, axis=1), [2.5, 97.5]), np.percentile(draws.mean(axis=1), [2.5, 97.5])
    print(f"  {name}: {len(v)} people, typical {np.median(v):+.1f} ({m[0]:+.1f} to {m[1]:+.1f}), average {v.mean():+.1f} ({a[0]:+.1f} to {a[1]:+.1f}), {(v > 0).mean():.0%} ahead")


def main(net_worth_csv, cohort_csv, income_csv, fed_dir, medians_csv):
    rng = np.random.default_rng(20261222)
    people = {r["bioguide"]: r for r in csv.DictReader(open(cohort_csv))}
    like, whole, cutoff = household_wealth(fed_dir)
    s = [r for r in csv.DictReader(open(net_worth_csv)) if r["bioguide"] not in UNUSABLE and float(r["start_mid"]) >= FLOOR]
    for r in s:
        r["senate"] = people[r["bioguide"]]["first_chamber"] == "Senate"
        r["a"], r["b"], r["start"], r["end"] = int(r["first_year"]), int(r["last_year"]), float(r["start_mid"]), float(r["end_mid"])
        r["g"] = group(r["start"], r["a"], cutoff)
        r["up"] = GROUPS[min(GROUPS.index(r["g"]) + 1, 2)]

    def ahead(r, table=like, g="g"):
        change = math.log(max(r["end"], FLOOR) / r["start"]) - math.log(table[r[g], r["b"]] / table[r[g], r["a"]])
        return 100 * change / (r["b"] - r["a"])

    print("QUESTION 1: yearly growth minus that of households in the same wealth group, points a year")
    v = np.array([ahead(r) for r in s])
    line("(a) everyone", v, rng)
    for g in GROUPS:
        line(g, np.array([x for x, r in zip(v, s) if r["g"] == g]), rng)
    print("(b) members added together, against the same starting dollars growing like their group")
    for g in GROUPS + ["all groups"]:
        k = [r for r in s if g in ("all groups", r["g"])]
        start, end = np.array([r["start"] for r in k]), np.array([r["end"] for r in k])
        same = np.array([r["start"] * like[r["g"], r["b"]] / like[r["g"], r["a"]] for r in k])
        pick = rng.integers(0, len(k), (10_000, len(k)))
        low, high = np.percentile(end[pick].sum(axis=1) / same[pick].sum(axis=1), [2.5, 97.5])
        print(f"  {g}: {len(k)} people, ${start.sum() / 1e6:,.0f}M became ${end.sum() / 1e6:,.0f}M; like households ${same.sum() / 1e6:,.0f}M; ratio {end.sum() / same.sum():.2f} ({low:.2f} to {high:.2f})")
    print("  growth of the groups' wealth per household, 2015 to 2025: " + "; ".join(
        f"{g} {100 * math.log(like[g, 2025] / like[g, 2015]) / 10:.1f}% a year" for g in GROUPS))
    print("Checks of (a)")
    line("matched one group higher", np.array([ahead(r, g="up") for r in s]), rng)
    line("household net worth left whole", np.array([ahead(r, whole) for r in s]), rng)
    line("start at least $500,000", np.array([ahead(r) for r in s if r["start"] >= 5 * FLOOR]), rng)
    line("at least 4 years between reports", np.array([ahead(r) for r in s if r["b"] - r["a"] >= 4]), rng)
    line("extremes pulled in", np.clip(v, *np.percentile(v, [5, 95])), rng)

    print("\nQUESTION 2: states")
    income = {r["state"]: float(r["income"]) / 10_000 for r in csv.DictReader(open(income_csv))}
    med = defaultdict(dict)
    for r in csv.DictReader(open(medians_csv)):
        med[r["state"]][int(r["year"])] = float(r["median"])
    years = (2018, 2019, 2023, 2024)
    rise = {k: 100 / 5 * math.log((m[2023] + m[2024]) / (m[2018] + m[2019])) for k, m in med.items() if all(y in m for y in years) and k in income}
    names = sorted(rise)
    x, y = np.array([income[k] for k in names]), np.array([rise[k] for k in names])
    slope = clustered(y, x, [], np.array(names))
    print("  (a) {} states with figures; typical growth of the median {:.1f}% a year; change per $10,000 of state income {:+.1f} ({:+.1f} to {:+.1f}); rank link {:+.2f}".format(
        len(names), np.median(y), *slope, np.corrcoef(ranks(x), ranks(y))[0, 1]))
    k = [r for r in s if r["state"] in rise]
    st = np.array([r["state"] for r in k])
    z, base = np.array([ahead(r) for r in k]), controls(k) + party(k)
    from compare_party import growth
    g, inc, up = np.array([growth(r) for r in k]), np.array([income[q] for q in st]), np.array([rise[q] for q in st])
    print("  (b) members' link per $10,000, {} people in these states: {:+.1f} ({:+.1f} to {:+.1f})".format(len(k), *clustered(g, inc, base, st)))
    print("      with the state's household growth included: {:+.1f} ({:+.1f} to {:+.1f})".format(*clustered(g, inc, base + [up], st)))
    print("      state household growth itself, per point: {:+.2f} ({:+.2f} to {:+.2f})".format(*clustered(g, up, base, st)))
    print("      link when growth is measured against households in the same wealth group: {:+.1f} ({:+.1f} to {:+.1f})".format(*clustered(z, inc, base, st)))


if __name__ == "__main__":
    main(*sys.argv[1:])
