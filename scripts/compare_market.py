"""Compare each member's net worth growth with the US stock market and with inflation.

Usage: python3 scripts/compare_market.py SHILLER_CSV SUMMARY_DIR
SHILLER_CSV: Robert Shiller's monthly S&P 500 series (price, dividend, consumer prices), from
https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv
SUMMARY_DIR holds pilot_by_year.csv; writes pilot_vs_market.csv there.

Question asked: if the whole starting net worth had gone into an S&P 500 fund with dividends
reinvested, no fees or taxes and nothing added or spent, what would it be at the end of 2025?
"ahead"  = lowest possible 2025 net worth is above the highest possible market figure.
"behind" = highest possible 2025 net worth is below the lowest possible market figure.
Otherwise the ranges overlap and the filings can't settle it.
Shiller prices are monthly averages, so the verdicts are also tested with returns 7% higher and lower.
"""
import csv, sys
from collections import defaultdict
from pathlib import Path


def market(path):
    rows = [r for r in csv.DictReader(open(path)) if "2006-12" <= r["Date"][:7] <= "2025-12"]
    tr, cpi, last = {}, {}, None
    for r in rows:
        k, p = r["Date"][:7], float(r["SP500"])
        tr[k] = tr[last[0]] * (p + float(r["Dividend"]) / 12) / last[1] if last else 1.0
        cpi[k] = float(r["Consumer Price Index"]); last = (k, p)
    return tr, cpi


def month(x):  # whole number = year-end; 2017.5 = part-way through 2018, taken as June 2018
    return f"{int(x)}-12" if x == int(x) else f"{int(x) + 1}-06"


def verdict(now, start, g):
    lo, hi = start[0] * g, start[2] * g
    return "ahead" if now[0] > hi else "behind" if start[0] > 0 and now[2] < lo else "overlap"


def main(shiller, d):
    tr, cpi = market(shiller); end = "2025-12"
    by = defaultdict(list)
    for r in csv.DictReader(open(Path(d) / "pilot_by_year.csv")): by[r["member"]].append(r)
    nums = lambda r: [int(r[k]) for k in ("net_low", "net_mid", "net_high")]
    out = []
    for who, v in by.items():
        now = nums(v[-1]); assert v[-1]["year"] == "2025"
        a = v[0]; k = month(float(a["x"])); st = nums(a); g = tr[end] / tr[k]; c = cpi[end] / cpi[k]
        alt = [(r["year"], verdict(now, nums(r), tr[end] / tr[month(float(r["x"]))])) for r in v[1:-1] if int(r["year"]) <= 2022]
        # yearly saving, invested in the market each December, that would close the gap between estimates
        pots = sum(tr[end] / tr[f"{y}-12"] for y in range(int(k[:4]) + (k[5:] == "12"), 2026))
        out.append(dict(member=who, chamber=a["chamber"], party=a["party"], state=a["state"], start=k,
            start_low=st[0], start_mid=st[1], start_high=st[2], market_multiple=round(g, 3), inflation_multiple=round(c, 3),
            market_low=round(st[0] * g), market_mid=round(st[1] * g), market_high=round(st[2] * g),
            now_low=now[0], now_mid=now[1], now_high=now[2],
            vs_market=verdict(now, st, g), vs_inflation=verdict(now, st, c),
            holds_if_returns_7pct_off="yes" if verdict(now, st, g * .93) == verdict(now, st, g) == verdict(now, st, g * 1.07) else "no",
            yearly_saving_to_close_gap=round((now[1] - st[1] * g) / pots) if now[1] > st[1] * g else "",
            other_start_years=" ".join(f"{y}:{w}" for y, w in alt)))
    with open(Path(d) / "pilot_vs_market.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, list(out[0]), lineterminator="\n"); w.writeheader(); w.writerows(out)
    for r in out: print(r["member"], r["start"], r["market_multiple"], r["vs_market"], r["vs_inflation"], r["holds_if_returns_7pct_off"], r["yearly_saving_to_close_gap"], "|", r["other_start_years"])


if __name__ == "__main__":
    main(*sys.argv[1:])
