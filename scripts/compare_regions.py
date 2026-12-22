"""Compare net worth growth between regions and between richer and poorer states, by the rules fixed in NOTES.md (2026-12-22).

Usage: python3 -B scripts/compare_regions.py COHORT_NET_WORTH_CSV COHORT_CSV [STATE_INCOME_CSV]
STATE_INCOME_CSV has columns state (two letters) and income (median household income, dollars).
"""
import csv
import math
import sys

import numpy as np
from compare_party import FLOOR, boot, controls, growth
from reviewed_cohort import UNUSABLE

REGIONS = {
    "Northeast": "CT ME MA NH RI VT NJ NY PA",
    "Midwest": "IL IN MI OH WI IA KS MN MO NE ND SD",
    "South": "DE FL GA MD NC SC VA DC WV AL KY MS TN AR LA OK TX",
    "West": "AZ CO ID MT NV NM UT WY AK CA HI OR WA",
}
REGION = {s: r for r, states in REGIONS.items() for s in states.split()}


def clustered(y, x, others, states):
    """Least squares; first column's estimate and 95% range, allowing for likeness within a state (CR1, t with states-1)."""
    X = np.column_stack([x] + others + [np.ones(len(y))])
    inv = np.linalg.pinv(X.T @ X)
    beta = inv @ X.T @ y
    resid = y - X @ beta
    names = sorted(set(states))
    scores = np.array([X[states == s].T @ resid[states == s] for s in names])
    g, (n, k) = len(names), X.shape
    var = inv @ (scores.T @ scores) @ inv * g / (g - 1) * (n - 1) / (n - k)
    # 97.5% point of t by the Cornish-Fisher expansion, good to 3 digits at these sizes
    z, d = 1.959964, g - 1
    t = z + (z**3 + z) / (4 * d) + (5 * z**5 + 16 * z**3 + 3 * z) / (96 * d**2)
    se = math.sqrt(var[0, 0])
    return beta[0], beta[0] - t * se, beta[0] + t * se


def ranks(y):
    _, inverse, counts = np.unique(y, return_inverse=True, return_counts=True)
    return (np.cumsum(counts) - (counts - 1) / 2)[inverse]


def shuffle(y, stat, rng, n=10_000):
    r = ranks(y)
    seen = stat(r)
    return (1 + sum(stat(rng.permutation(r)) >= seen - 1e-9 for _ in range(n))) / (n + 1)


def between(groups):
    masks = [groups == g for g in REGIONS]
    return lambda r: sum(m.sum() * (r[m].mean() - r.mean()) ** 2 for m in masks)


def party(rows):
    return [np.array([float(r["party"] == "Republican") for r in rows]), np.array([float(r["party"] == "Independent") for r in rows])]


def checks(rows, y, x, states, scale=1):
    """The planned checks of one adjusted gap."""
    big = np.array([float(r["start_mid"]) >= 5 * FLOOR for r in rows])
    everyone = np.ones(len(y), bool)
    top = sorted(set(states), key=lambda s: -(states == s).sum())[:4]
    tests = [("without adjusting for party", everyone, y, False), ("extremes pulled in", everyone, np.clip(y, *np.percentile(y, [5, 95])), True),
             ("start at least $500,000", big, y, True)] + [(f"without {s}", states != s, y, True) for s in top]
    out = []
    for name, keep, v, with_party in tests:
        s = [r for r, k in zip(rows, keep) if k]
        out.append("{} {:+.1f} ({:+.1f} to {:+.1f})".format(name, *clustered(v[keep], x[keep], controls(s) + (party(s) if with_party else []), states[keep])))
    return "; ".join(out)


def main(net_worth_csv, cohort_csv, income_csv=None):
    rng = np.random.default_rng(20261222)
    people = {r["bioguide"]: r for r in csv.DictReader(open(cohort_csv))}
    rows = [r for r in csv.DictReader(open(net_worth_csv)) if r["bioguide"] not in UNUSABLE]
    for r in rows:
        r["senate"] = people[r["bioguide"]]["first_chamber"] == "Senate"
    s = [r for r in rows if float(r["start_mid"]) >= FLOOR]
    y = np.array([growth(r) for r in s])
    gain = np.array([(float(r["end_mid"]) - float(r["start_mid"]) * float(r["market_multiple"])) / 1000 for r in rows])
    st, st_all = np.array([r["state"] for r in s]), np.array([r["state"] for r in rows])
    reg, reg_all = np.array([REGION[x] for x in st]), np.array([REGION[x] for x in st_all])

    print(f"REGIONS: yearly growth minus the market, points a year; {len(s)} people who started at $100,000 or more")
    print(f"chance of differences this big if region didn't matter: {shuffle(y, between(reg), rng):.3f}")
    print(f"second measure, dollars beyond the market, {len(rows)} people: {shuffle(gain, between(reg_all), rng):.3f}")
    found = []
    for name in REGIONS:
        on, on_all = reg == name, reg_all == name
        low, high = boot(np.median, y[on], y[~on], rng)
        rep = np.mean([r["party"] == "Republican" for r, k in zip(s, on) if k])
        print(f"\n{name}: {on.sum()} people, {len(set(st[on]))} states, {rep:.0%} Republican")
        print(f"  median {np.median(y[on]):+.1f}, rest {np.median(y[~on]):+.1f}, gap {np.median(y[on]) - np.median(y[~on]):+.1f} ({low:+.1f} to {high:+.1f}); average {y[on].mean():+.1f}, rest {y[~on].mean():+.1f}")
        print("  adjusted gap: {:+.1f} ({:+.1f} to {:+.1f})".format(*clustered(y, on.astype(float), controls(s) + party(s), st)))
        found.append((shuffle(y, lambda r: abs(r[on].mean() - r[~on].mean()), rng), name))
        print(f"  chance of a rank gap this big: {found[-1][0]:.3f}; second measure median ${np.median(gain[on_all]):,.0f} thousand, rest ${np.median(gain[~on_all]):,.0f} thousand")
        print("  checks: " + checks(s, y, on.astype(float), st))
    print("\nAllowing for four tries (Holm):")
    worst = 0
    for i, (p, name) in enumerate(sorted(found)):
        worst = max(worst, min(1, p * (4 - i)))
        print(f"  {name}: {worst:.2f}")

    if not income_csv:
        return
    income = {r["state"]: float(r["income"]) for r in csv.DictReader(open(income_csv))}
    middle = np.median([v for k, v in income.items() if k not in ("DC", "PR")])
    x, x_all = np.array([income[k] / 10_000 for k in st]), np.array([income[k] / 10_000 for k in st_all])
    rich = x * 10_000 > middle
    low, high = boot(np.median, y[rich], y[~rich], rng)
    print(f"\nSTATE INCOME: {rich.sum()} people from states above the middle state (${middle:,.0f}), {(~rich).sum()} from the rest")
    print(f"  median: richer {np.median(y[rich]):+.1f}, poorer {np.median(y[~rich]):+.1f}, gap {np.median(y[rich]) - np.median(y[~rich]):+.1f} ({low:+.1f} to {high:+.1f})")
    print("  adjusted gap, richer against poorer: {:+.1f} ({:+.1f} to {:+.1f})".format(*clustered(y, rich.astype(float), controls(s) + party(s), st)))
    print("  MAIN, adjusted change per $10,000 of state income: {:+.1f} ({:+.1f} to {:+.1f})".format(*clustered(y, x, controls(s) + party(s), st)))
    link = lambda v: (lambda r: abs(np.corrcoef(r, ranks(v))[0, 1]))
    print(f"  chance of a link this strong if income didn't matter: {shuffle(y, link(x), rng):.3f}; second measure {shuffle(gain, link(x_all), rng):.3f}")
    print("  checks: " + checks(s, y, x, st))


if __name__ == "__main__":
    main(*sys.argv[1:])
