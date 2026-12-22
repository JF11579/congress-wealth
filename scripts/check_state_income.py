"""Extra tests of the state-income link, chosen AFTER seeing it (see NOTES.md, 2026-12-22), so they can weaken it but not prove it.

Usage: python3 -B scripts/check_state_income.py COHORT_NET_WORTH_CSV COHORT_CSV STATE_INCOME_CSV COHORT_LINES_CSV
"""
import csv
import math
import sys
from collections import Counter, defaultdict

import numpy as np
from compare_party import FLOOR, controls, growth
from compare_regions import REGION, clustered, party, ranks
from reviewed_cohort import UNUSABLE
from stock_holdings import value


def main(net_worth_csv, cohort_csv, income_csv, lines_csv):
    rng = np.random.default_rng(20261223)
    people = {r["bioguide"]: r for r in csv.DictReader(open(cohort_csv))}
    income = {r["state"]: float(r["income"]) / 10_000 for r in csv.DictReader(open(income_csv))}
    rows = [r for r in csv.DictReader(open(net_worth_csv)) if r["bioguide"] not in UNUSABLE]
    for r in rows:
        r["senate"] = people[r["bioguide"]]["first_chamber"] == "Senate"
    s = [r for r in rows if float(r["start_mid"]) >= FLOOR]
    y, st = np.array([growth(r) for r in s]), np.array([r["state"] for r in s])
    x, base = np.array([income[k] for k in st]), controls(s) + party(s)
    show = lambda name, v: print("  {}: {:+.1f} ({:+.1f} to {:+.1f})".format(name, *v))
    seen = clustered(y, x, base, st)[0]
    print("Adjusted change in yearly growth per $10,000 of state income")
    show("as planned", clustered(y, x, base, st))

    names = sorted(set(st))
    pool = np.array([income[k] for k in names])
    hits = 0
    for _ in range(5000):
        swap = dict(zip(names, rng.permutation(pool)))
        hits += abs(clustered(y, np.array([swap[k] for k in st]), base, st)[0]) >= abs(seen)
    print(f"  chance of a slope this big if whole states' incomes were swapped at random: {(hits + 1) / 5001:.3f}")

    each = {k: clustered(y[st != k], x[st != k], [c[st != k] for c in base], st[st != k]) for k in names}
    low, high = min(each, key=lambda k: each[k][0]), max(each, key=lambda k: each[k][0])
    show(f"weakest after leaving out any one state ({low})", each[low])
    show(f"strongest after leaving out any one state ({high})", each[high])
    reg = np.array([REGION[k] for k in st])
    show("also adjusted for region", clustered(y, x, base + [(reg == g).astype(float) for g in ("Northeast", "Midwest", "South")], st))
    ends = np.array([float(r["end_mid"]) >= FLOOR for r in s])
    show(f"only people who ended above $100,000 ({ends.sum()})", clustered(y[ends], x[ends], [c[ends] for c in base], st[ends]))
    fell = 1 - ends.astype(float)
    print(f"  fell to $100,000 or less: {fell[x > np.median(pool)].mean():.0%} in richer states, {fell[x <= np.median(pool)].mean():.0%} in poorer ones")

    # what they started with
    mix = defaultdict(Counter)
    for r in csv.DictReader(open(lines_csv)):
        if r["end"] == "first" and r["counted"] == "True" and r["kind"] == "asset":
            mix[r["bioguide"]][r["category"]] += value(r["value"])
    share = lambda c: np.array([mix[r["bioguide"]][c] / max(sum(mix[r["bioguide"]].values()), 1) for r in s])
    kinds = ["Stocks, bonds and funds", "Retirement accounts", "Real estate", "Private business", "Cash"]
    show("also adjusted for the kinds of assets at the start", clustered(y, x, base + [share(k) for k in kinds], st))
    for k in kinds:
        v = share(k)
        print(f"    {k}: {v[x > np.median(pool)].mean():.0%} of starting assets in richer states, {v[x <= np.median(pool)].mean():.0%} in poorer ones")

    # true values can be anywhere in each reported range
    draws = []
    for _ in range(500):
        z = []
        for r in s:
            a = max(rng.uniform(float(r["start_low"]), float(r["start_high"] or r["start_mid"])), FLOOR)
            b = max(rng.uniform(float(r["end_low"]), float(r["end_high"] or r["end_mid"])), FLOOR)
            z.append(100 * (math.log(b / a) - math.log(float(r["market_multiple"]))) / (int(r["last_year"]) - int(r["first_year"])))
        draws.append(clustered(np.array(z), x, base, st)[0])
    print("  values drawn at random within reported ranges: {:+.1f}, spread of draws {:+.1f} to {:+.1f}".format(np.mean(draws), *np.percentile(draws, [2.5, 97.5])))

    gain = np.array([(float(r["end_mid"]) - float(r["start_mid"]) * float(r["market_multiple"])) / 1000 for r in rows])
    xa = np.array([income[r["state"]] for r in rows])
    top = xa > np.median(pool)
    print(f"Second measure: rank link {np.corrcoef(ranks(gain), ranks(xa))[0, 1]:+.2f}; median ${np.median(gain[top]):,.0f} thousand in richer states, ${np.median(gain[~top]):,.0f} thousand in poorer ones")
    start = np.array([float(r["start_mid"]) for r in rows])
    print(f"Median starting net worth: ${np.median(start[top]):,.0f} in richer states, ${np.median(start[~top]):,.0f} in poorer ones")
    real = np.array([growth({**r, "market_multiple": r["inflation_multiple"]}) for r in s])
    t = x > np.median(pool)
    print(f"Median growth after inflation: {np.median(real[t]):+.1f} in richer states, {np.median(real[~t]):+.1f} in poorer ones")
    for lo_, hi_ in ((0, 5.7), (5.7, 6.2), (6.2, 7), (7, 9)):
        k = (x >= lo_) & (x < hi_)
        print(f"  state income ${lo_ * 10:.0f}-{hi_ * 10:.0f} thousand: {k.sum()} people, median {np.median(y[k]):+.1f}, average {y[k].mean():+.1f}")


if __name__ == "__main__":
    main(*sys.argv[1:])
