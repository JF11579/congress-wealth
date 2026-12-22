"""Total net worth at both ends for the larger comparison, and measure how well the rules cope.

Usage: python3 scripts/build_cohort.py REPORTS_CSV EXTRACT_DIR SHILLER_CSV OUTPUT_DIR
Writes cohort_net_worth.csv (one row per member) and cohort_lines.csv (every line, counted or not).

Automatic rules, on top of build_summary.py (value ranges, retirement etc.):
- homes and home loans are left out at both ends; a loan called only "mortgage" is taken as a home loan
- car loans, guarantees, and debts paid off by the end of the report year are left out
- holdings the filer says are already included elsewhere are left out
REVIEWED holds judgment calls made by reading the filings. Same principle: a property and its loan
are either both in or both out, and in the same way at both ends.
"""
import csv, re, sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_summary import category, count_debt, load, triple
from compare_market import market

REVIEWED = [  # (filing contains, kind, text in name or type, count it?, reason)
    ("brownley_first", "debt", r"Mortgage - ", False, "two homes, neither listed as an asset"),
    ("brownley_last", "asset", r"^Rental Property", False, "Santa Monica home of the first report, since let"),
    ("brownley_last", "debt", r"rental in Santa Monica", False, "loan on that house"),
    ("comer", "asset", r"^Frankfort (House|Home)", False, "second home, no rent"),
    ("evans_last", "asset", r"cardeza", False, "own home, as in the pilot"),
    ("fitzgerald", "debt", r"^mortgage$", True, "fits the ranch and farm listed as assets"),
    ("graves_first", "debt", r"1967 Oleander", False, "house not listed as an asset"),
    ("neguse_last", "asset", r"^Residential Real Estate", False, "own home, no rent"),
    ("pocan", "debt", r"Washington DC condo", False, "condo not listed as an asset"),
    ("pressley", "debt", r"primary residence and rental unit", True, "the two-family house is listed as an asset"),
    ("pressley_last", "asset", r"^Residential Personal Property", False, "personal home; its loan is left out too"),
    ("rice_first", "debt", r"5100 North Ocean", False, "house not listed as an asset"),
]
ENDED = r"paid off|satisfied|matured|under \$10,000|less than \$10\b"
HOME_ASSET = r"(primary|personal|principal)\W.*residence|^residence\b|for residence\b"
UNCLEAR = r"mortgage|condo|residen|\bhouse\b|\bhome\b|property|ocean|street"


def auto(r, year):
    """-> (counted, reason) from the general rules alone."""
    if r["value_raw"] == "--": return False, "heading"
    if triple(r["value_raw"]) is None: return False, "value not stated"
    if r["kind"] == "asset":
        if re.search(r"already included.*not be added", r["account"], re.I): return False, "already included elsewhere"
        if category(r) != "Cash" and re.search(HOME_ASSET, r["name"], re.I): return False, "home"
        return True, ""
    text = f'{r["type"]} {r["notes"]}'
    if re.search(ENDED, text, re.I):
        y = re.search(r"\b20\d\d\b", text)
        if not y or int(y.group()) <= year: return False, "paid off by year-end"
    if re.search(r"\bcar loan", text, re.I): return False, "vehicle loan"
    if re.search(r"residen(ce|tial)|equity (line|loan)|co-op", f'{r["name"]} {r["type"]}', re.I): return False, "home loan"
    return count_debt(r)


def main(reports, ext, shiller, out):
    rows, (tr, cpi) = load(ext), market(shiller)
    ends, lines = defaultdict(dict), []
    for q in csv.DictReader(open(reports, encoding="utf-8")):
        if q["status"] != "readable": continue
        f = q["file"].rsplit(".", 1)[0]; tot = {True: [0, 0, 0], False: [0, 0, 0]}  # reviewed / rules alone
        for r in rows[f]:
            if r["kind"] == "earned": continue
            a, why = auto(r, int(q["year"])); c, by = a, "rule"
            for k, kind, pat, yes, reason in REVIEWED:
                if k in f and kind == r["kind"] and re.search(pat, f'{r["name"]}\n{r["type"]}', re.I | re.M): c, why, by = yes, reason, "reviewed"
            v = triple(r["value_raw"]) or (0, 0, 0)
            for use, t in ((c, tot[True]), (a, tot[False])):
                if use:
                    for i in range(3): t[i] += v[i] if r["kind"] == "asset" else -v[2 - i]
            lines.append(dict(bioguide=q["bioguide"], member=q["member"], end=q["end"], year=q["year"], kind=r["kind"], category=category(r) if r["kind"] == "asset" else "Debts",
                account=r["account"], name=r["name"], type=r["type"], owner=r["owner"], value=r["value_raw"], counted=c, reason=why, decided_by=by, rule_said=a,
                unclear=int(bool(re.search(UNCLEAR, f'{r["name"]} {r["type"]}', re.I)) and v[1] >= 50000 and (r["kind"] == "debt" or category(r) == "Real estate" or not r["type"]))))
        # a business or property with no stated value makes the total meaningless; pensions are left out for everyone
        gap = [r["name"] for r in rows[f] if r["kind"] == "asset" and r["value_raw"] != "--" and triple(r["value_raw"]) is None and category(r) != "Retirement accounts"]
        ends[q["bioguide"]][q["end"]] = (q, tot, gap)
    table = []
    for b, e in ends.items():
        if len(e) < 2: continue
        (a, ta, ga), (z, tz, gz) = e["first"], e["last"]; y0, y1 = int(a["year"]), int(z["year"])
        g, c = tr[f"{y1}-12"] / tr[f"{y0}-12"], cpi[f"{y1}-12"] / cpi[f"{y0}-12"]
        s, n = ta[True], tz[True]
        # a holding with no stated value could hide a higher start or a higher end
        up = lambda x: "unknown" if x in ("ahead", "up") and ga or x in ("behind", "down") and gz else x
        table.append(dict(bioguide=b, member=a["member"], party=a["party"], state=a["state"], first_year=y0, last_year=y1,
            start_low=s[0], start_mid=s[1], start_high=s[2], end_low=n[0], end_mid=n[1], end_high=n[2],
            market_multiple=round(g, 3), inflation_multiple=round(c, 3), market_mid=round(s[1] * g),
            vs_market=up("ahead" if n[0] > s[2] * g else "behind" if s[0] > 0 and n[2] < s[0] * g else "overlap"),
            clearly=up("up" if n[0] > s[2] else "down" if n[2] < s[0] else "overlap"),
            value_missing="; ".join(ga + gz), growth_rate_possible=int(s[1] > 0 and n[1] > 0),
            start_mid_rules_only=ta[False][1], end_mid_rules_only=tz[False][1]))
    for name, data in (("cohort_net_worth", table), ("cohort_lines", lines)):
        with open(Path(out) / f"{name}.csv", "w", newline="", encoding="utf-8") as fh:
            w = csv.DictWriter(fh, list(data[0]), lineterminator="\n"); w.writeheader(); w.writerows(data)
    for r in sorted(table, key=lambda r: -r["end_mid"]):
        d = "".join(f" <<{k} rules said {r[k + '_mid_rules_only']/1e3:,.0f}" for k in ("start", "end") if r[k + "_mid"] != r[k + "_mid_rules_only"])
        print(f'{r["member"]:14}{r["party"][0]} {r["first_year"]}-{r["last_year"]} {r["start_mid"]/1e3:9,.0f} -> {r["end_mid"]/1e3:9,.0f} [{r["end_low"]/1e3:,.0f} to {r["end_high"]/1e3:,.0f}] market {r["market_mid"]/1e3:9,.0f} {r["vs_market"]:8}{r["clearly"]:8}{d}{" !! no value: " + r["value_missing"][:90] if r["value_missing"] else ""}')


if __name__ == "__main__":
    main(*sys.argv[1:])
