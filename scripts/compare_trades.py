"""Did the shares members bought beat the ones they sold? By the rules fixed in NOTES.md (2026-12-22) before any price was seen.

Usage: python3 -B scripts/compare_trades.py CLEAN_TRADES_CSV PRICE_DIR COHORT_CSV COMMITTEE_LISTS_DIR SYMBOLS_DIR
"""
import csv
import sys
from collections import Counter, defaultdict
from datetime import date

import numpy as np
from compare_committees import seats
from stock_holdings import OVERSEES
from stock_sectors import Matcher

YEAR = 252


def load(folder, s, days):
    """Prices with dividends on the market's trading days; gaps of up to five days are filled with the last price."""
    got = {}
    for ln in open(f"{folder}/{s}.csv"):
        d, a, _ = ln.strip().split(",")
        if a and float(a) > 0: got[d] = float(a)
    v = np.array(list(got.values()))
    if len(v) > 1 and max((v[1:] / v[:-1]).max(), (v[:-1] / v[1:]).max()) > 10:
        raise ValueError(s)  # a tenfold move in a day is a broken price history (NFE, CHRD), not a real gain
    out, last, age = np.full(len(days), np.nan), np.nan, 99
    for i, d in enumerate(days):
        if d in got: last, age = got[d], 0
        else: age += 1
        if age <= 5: out[i] = last
    return out


def show(name, v, rng, n=10_000):
    v = np.array(v)
    draws = v[rng.integers(0, len(v), (n, len(v)))].mean(axis=1)
    low, high = np.percentile(draws, [2.5, 97.5])
    print(f"  {name}: {len(v)} people, average {v.mean():+.1f} ({low:+.1f} to {high:+.1f}), middle person {np.median(v):+.1f}, {(v > 0).mean():.0%} above zero")


def main(trades_csv, folder, cohort_csv, lists, symbols):
    rng = np.random.default_rng(20261222)
    trades = list(csv.DictReader(open(trades_csv)))
    days = [ln.split(",")[0] for ln in open(f"{folder}/SPY.csv")]
    spy = load(folder, "SPY", days)
    price = {}
    for s in {r["symbol"] for r in trades if r["symbol"]}:
        try: price[s] = load(folder, s, days)
        except FileNotFoundError: pass
        except ValueError: print("broken price history, left out:", s)
    at = lambda d: int(np.searchsorted(days, d))

    def gain(p, i, h):
        """Percent beyond the S&P 500 over h trading days from the close on day i."""
        if i + h >= len(days) or np.isnan(p[i]) or np.isnan(p[i + h]): return None
        return 100 * (p[i + h] / p[i] - spy[i + h] / spy[i])

    why = {"P": Counter(), "S": Counter()}
    for r in trades:
        p, i = price.get(r["symbol"]), at(r["day"])
        r["i"], r["g"] = i, {}
        if p is not None:
            r["g"] = {h: gain(p, i, h) for h in (21, 63, 126, YEAR)}
            r["filed_gain"] = gain(p, at(r["filed"]), YEAR)
        why[r["side"]]["too recent" if i + YEAR >= len(days) else "no price" if r["g"].get(YEAR) is None else "used"] += 1
    ok = [r for r in trades if r["g"].get(YEAR) is not None]
    print(f"{len(trades)} trades by {len({r['bioguide'] for r in trades})} people, {min(r['day'] for r in trades)} to {max(r['day'] for r in trades)}; prices to {days[-1]}")
    for s, n in (("P", "purchases"), ("S", "sales")):
        c = why[s]
        print(f"  {n}: {c['used']} used, {c['too recent']} too recent, {c['no price']} without a price ({c['no price'] / (c['used'] + c['no price']):.0%} of those old enough)")

    def people(rows, least=10, get=lambda r: r["g"][YEAR], weight=None):
        by = defaultdict(lambda: {"P": [], "S": []})
        for r in rows:
            if get(r) is not None: by[r["bioguide"]][r["side"]].append((get(r), weight(r) if weight else 1))
        mean = lambda x: np.average([a for a, _ in x], weights=[w for _, w in x])
        return {b: (mean(v["P"]), mean(v["S"]), len(v["P"]), len(v["S"])) for b, v in by.items() if min(len(v["P"]), len(v["S"])) >= max(least, 1)}

    base = people(ok)
    gap = lambda d: [a - b for a, b, *_ in d.values()]
    print("\nQUESTION 1: percent beyond the S&P 500 in the 12 months after the trade; one vote per person")
    show("MAIN, purchases minus sales", gap(base), rng)
    show("purchases against the market", [v[0] for v in base.values()], rng)
    show("sales against the market", [v[1] for v in base.values()], rng)
    print("Checks of purchases minus sales")
    for h, n in ((21, "1 month"), (63, "3 months"), (126, "6 months")):
        show(n, gap(people(trades, get=lambda r: r["g"].get(h))), rng)
    show("weighted by dollars", gap(people(ok, weight=lambda r: max(float(r["dollars"]), 1))), rng)
    show("no minimum number of trades", gap(people(ok, 1)), rng)
    busy = {b for b, _ in Counter(r["bioguide"] for r in ok).most_common(5)}
    show("without the five busiest traders", gap({b: v for b, v in base.items() if b not in busy}), rng)
    show("counted from the day the report was filed", gap(people(ok, get=lambda r: r.get("filed_gain"))), rng)
    cut = np.percentile([r["g"][YEAR] for r in ok], [1, 99])
    show("extreme results pulled in (added after the rules)", gap(people(ok, get=lambda r: float(np.clip(r["g"][YEAR], *cut)))), rng)

    # all trades pooled, resampling people so that one busy trader's trades move together
    ids = sorted({r["bioguide"] for r in ok})
    tot = {(b, s): (sum(r["g"][YEAR] for r in ok if r["bioguide"] == b and r["side"] == s), sum(r["bioguide"] == b and r["side"] == s for r in ok)) for b in ids for s in "PS"}
    A = np.array([[*tot[b, "P"], *tot[b, "S"]] for b in ids], float)
    d = A[rng.integers(0, len(ids), (10_000, len(ids)))].sum(axis=1)
    t = A.sum(axis=0)
    f = lambda m: m[..., 0] / m[..., 1] - m[..., 2] / m[..., 3]
    print("  all trades pooled: purchases {:+.1f}, sales {:+.1f}, gap {:+.1f} ({:+.1f} to {:+.1f})".format(t[0] / t[1], t[2] / t[3], f(t), *np.percentile(f(d), [2.5, 97.5])))
    top = Counter(r["bioguide"] for r in ok).most_common(5)
    print(f"  the five busiest traders made {sum(c for _, c in top) / len(ok):.0%} of the trades used")
    print("  middle trade: purchases {:+.1f}, sales {:+.1f}".format(*(np.median([r["g"][YEAR] for r in ok if r["side"] == s]) for s in "PS")))

    print("\nTIMING: the real day minus the average of other days within a year either side, same shares, 12 months after")
    for side, n in (("P", "purchases"), ("S", "sales")):
        by = defaultdict(list)
        for r in ok:
            if r["side"] != side: continue
            p, i = price[r["symbol"]], r["i"]
            j = np.array([k for k in range(max(i - YEAR, 0), min(i + YEAR + 1, len(days) - YEAR)) if abs(k - i) > 21])
            v = 100 * (p[j + YEAR] / p[j] - spy[j + YEAR] / spy[j])
            v = v[~np.isnan(v)]
            if len(v) >= 100: by[r["bioguide"]].append(r["g"][YEAR] - v.mean())
        show(n, [np.mean(v) for v in by.values() if len(v) >= 10], rng)

    print("\nQUESTION 2: purchases in industries overseen by the person's own committee, minus their other purchases")
    held, match, seen = seats(lists), Matcher(symbols), {}
    by = defaultdict(lambda: ([], []))
    unknown = 0
    for r in ok:
        if r["side"] != "P": continue
        day = date.fromisoformat(r["day"])
        areas = set().union(*(a for c, a in OVERSEES.items() if any(x <= day < y for x, y in held[c, r["bioguide"]])))
        if not areas: continue
        k = r["symbol"]
        if k not in seen: seen[k] = match.match(f"{r['listed'] or r['asset']} ({k.replace('-', '.')})", "ST")
        if not seen[k] or not seen[k][2]: unknown += 1; continue
        _, _, sector, defense = seen[k]
        by[r["bioguide"]][0 if sector in areas or defense and "Defense" in areas else 1].append(r["g"][YEAR])
    print(f"  purchases overseen: {sum(len(a) for a, _ in by.values())}, by {sum(bool(a) for a, _ in by.values())} people; other purchases by people on these committees: {sum(len(b) for _, b in by.values())}; industry unknown: {unknown}")
    show("overseen minus other, at least 3 of each", [np.mean(a) - np.mean(b) for a, b in by.values() if min(len(a), len(b)) >= 3], rng)
    show("overseen against the market, at least 3", [np.mean(a) for a, _ in by.values() if len(a) >= 3], rng)


if __name__ == "__main__":
    main(*sys.argv[1:])
