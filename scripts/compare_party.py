"""Compare net worth growth between parties, by the rules fixed in NOTES.md (2026-12-22) before any result was seen.

Usage: python3 -B scripts/compare_party.py COHORT_NET_WORTH_CSV COHORT_CSV
"""
import csv
import math
import sys

import numpy as np
from reviewed_cohort import UNUSABLE

FLOOR = 100_000


def growth(row, start="start_mid", end="end_mid"):
    years = int(row["last_year"]) - int(row["first_year"])
    change = math.log(max(float(row[end]), FLOOR) / float(row[start]))
    return 100 * (change - math.log(float(row["market_multiple"]))) / years


def ols(y, columns):
    """Least squares with HC3 (uneven-spread-proof) standard errors: first column's estimate and 95% range."""
    X = np.column_stack(columns + [np.ones(len(y))])
    inv = np.linalg.pinv(X.T @ X)
    beta = inv @ X.T @ y
    resid = (y - X @ beta) / (1 - np.einsum("ij,jk,ik->i", X, inv, X))
    se = math.sqrt((inv @ (X.T * resid**2) @ X @ inv)[0, 0])
    return beta[0], beta[0] - 1.96 * se, beta[0] + 1.96 * se


def controls(rows):
    return [np.array([math.log(max(float(r["start_mid"]), FLOOR)) for r in rows]),
            np.array([float(r["first_year"]) for r in rows]),
            np.array([float(r["senate"]) for r in rows])]


def boot(fn, a, b, rng, n=10_000):
    d = [fn(rng.choice(a, len(a))) - fn(rng.choice(b, len(b))) for _ in range(n)]
    return np.percentile(d, [2.5, 97.5])


def shuffle_p(y, party, rng, n=10_000):
    ranks = y.argsort().argsort().astype(float)
    gap = lambda p: abs(ranks[p == 1].mean() - ranks[p == 0].mean())
    seen = gap(party)
    return sum(gap(rng.permutation(party)) >= seen for _ in range(n)) / n


def report(title, rows, y, unit, rng):
    party = np.array([r["party"] == "Republican" for r in rows]).astype(float)
    rep, dem = y[party == 1], y[party == 0]
    print(f"\n{title}: {len(rep)} R, {len(dem)} D ({unit})")
    for name, fn in (("median", np.median), ("average", np.mean)):
        low, high = boot(fn, rep, dem, rng)
        print(f"  {name}: R {fn(rep):,.1f}  D {fn(dem):,.1f}  gap {fn(rep) - fn(dem):+,.1f} ({low:+,.1f} to {high:+,.1f})")
    print("  adjusted gap R-D: {:+,.1f} ({:+,.1f} to {:+,.1f})".format(*ols(y, [party] + controls(rows))))
    print(f"  chance of a rank gap this big if party didn't matter: {shuffle_p(y, party, rng):.2f}")


def main(net_worth_csv, cohort_csv):
    rng = np.random.default_rng(20261222)
    trial = {r["bioguide"] for r in csv.DictReader(open(cohort_csv)) if r["trial"] == "1"}
    people = {r["bioguide"]: r for r in csv.DictReader(open(cohort_csv))}
    rows = [r for r in csv.DictReader(open(net_worth_csv)) if r["bioguide"] not in UNUSABLE]
    for r in rows:
        r["senate"] = people[r["bioguide"]]["first_chamber"] == "Senate"
    two = [r for r in rows if r["party"] in ("Republican", "Democrat")]
    main_set = [r for r in two if float(r["start_mid"]) >= FLOOR]
    y = np.array([growth(r) for r in main_set])
    report("MAIN: yearly growth minus the market", main_set, y, "points a year", rng)
    gain = np.array([(float(r["end_mid"]) - float(r["start_mid"]) * float(r["market_multiple"])) / 1000 for r in two])
    report("SECOND: dollars beyond the market, everyone", two, gain, "$ thousand", rng)

    print("\nCHECKS of the main measure (adjusted gap R-D)")
    P = lambda s: [np.array([r["party"] == "Republican" for r in s]).astype(float)] + controls(s)
    checks = {
        "without the 50 trial members": [r for r in main_set if r["bioguide"] not in trial],
        "at least 4 years between reports": [r for r in main_set if int(r["last_year"]) - int(r["first_year"]) >= 4],
        "start at least $500,000": [r for r in main_set if float(r["start_mid"]) >= 5 * FLOOR],
        "no holding without a value": [r for r in main_set if not r["value_missing"]],
        "end at or above the $100,000 floor": [r for r in main_set if float(r["end_mid"]) >= FLOOR],
        "House starters only": [r for r in main_set if not r["senate"]],
    }
    for name, s in checks.items():
        print("  {}: {} people, {:+.1f} ({:+.1f} to {:+.1f})".format(name, len(s), *ols(np.array([growth(r) for r in s]), P(s))))
    cut = np.clip(y, *np.percentile(y, [5, 95]))
    print("  most extreme 10% pulled in: {:+.1f} ({:+.1f} to {:+.1f})".format(*ols(cut, P(main_set))))
    # the true value can be anywhere in each reported range: draw at random within it
    draws = []
    for _ in range(500):
        z = []
        for r in main_set:
            s = max(rng.uniform(float(r["start_low"]), float(r["start_high"] or r["start_mid"])), FLOOR)
            e = max(rng.uniform(float(r["end_low"]), float(r["end_high"] or r["end_mid"])), FLOOR)
            z.append(100 * (math.log(e / s) - math.log(float(r["market_multiple"]))) / (int(r["last_year"]) - int(r["first_year"])))
        draws.append(ols(np.array(z), P(main_set))[0])
    print("  values drawn at random within reported ranges: gap {:+.1f}, spread of draws {:+.1f} to {:+.1f}".format(
        np.mean(draws), *np.percentile(draws, [2.5, 97.5])))
    allg = np.array([growth(r) for r in rows if float(r["start_mid"]) >= FLOOR])
    lo, hi = np.percentile([np.median(rng.choice(allg, len(allg))) for _ in range(10_000)], [2.5, 97.5])
    print(f"\nEVERYONE: {len(allg)} people, median {np.median(allg):+.1f} ({lo:+.1f} to {hi:+.1f}), average {allg.mean():+.1f}, "
          f"spread (sd) {allg.std():.1f}; {(allg > 0).mean():.0%} ahead of the market at the midpoint")


if __name__ == "__main__":
    main(*sys.argv[1:])
