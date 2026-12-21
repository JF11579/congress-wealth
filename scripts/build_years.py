"""Net worth and outside income for every year with a readable report.

Usage: python3 scripts/build_years.py EXTRACT_DIR MANIFEST_CSV TWO_YEAR_EXTRACT_DIR OUTPUT_DIR
EXTRACT_DIR: CSVs from extract_filings.py for the files saved by collect_years.py.
Uses the same rules as build_summary.py. For each member and year the last report filed
wins, because every amendment checked was a complete refiling. The starting point of each
member is the early filing already used in build_summary.py, scans included.
Year = the year-end the values describe. Campaign and new-member reports made part-way
through a year are marked "mid-year" and placed half a year earlier on the chart.
"""
import csv, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from build_summary import USE, INCOME, load, net_worth, outside_income, summarise

MIDYEAR = {"Fletcher", "Smith", "Kelly", "Ernst", "Hawley", "Tuberville", "Cotton"}  # early filing made part-way through a year
EXTRA = {("Lummis", 2019): "1c4c62a7", ("Suozzi", 2022): "10050848"}  # campaign report; leaving report covering 2022


def main(ext, manifest, two, out):
    rows, base = load(ext), load(two)
    pick, unread = {}, {}
    for m in csv.DictReader(open(manifest)):
        k = next((k for k, i in EXTRA.items() if i == m["id"]), None)
        if k is None:
            if m["kind"] in ("candidate", "termination") or not m["year"]:
                continue
            k = (m["member"], int(m["year"]))
        stem, mm, dd, yy = m["file"].rsplit(".", 1)[0], *m["filed"].split("/")
        order = (int(yy), int(mm), int(dd))
        target = pick if stem in rows else unread
        if k not in target or order > target[k][0]:
            target[k] = (order, stem, m["kind"])
    table = []
    for who, (ch, party, st, early, year, late) in USE.items():
        x0 = year - 0.5 if who in MIDYEAR else year
        points = [(x0, year, early, "start", base[early])]
        points += [(y, y, s, k, rows[s]) for (w, y), (_, s, k) in pick.items() if w == who and y > x0]
        seen = {p[0] for p in points}
        for x, y, stem, kind, rr in sorted(points, key=lambda p: p[0]):
            tot, lines = net_worth(rr, stem)
            inc, _ = outside_income(rr)
            r = dict(member=who, chamber=ch, party=party, state=st, x=x, year=y, report="mid-year" if x != y else "year-end")
            r.update(summarise(tot))
            odd = any(q["income_prev_raw"] for q in rr if q["kind"] == "earned")  # two income columns = new-member form
            annual = kind in ("annual", "amendment") and x == y and not odd
            for i, n in enumerate(("outside_low", "outside_mid", "outside_high")):
                r[n] = round(sum(inc[c][i] for c in INCOME[1:])) if annual else ""
            r["open_ended"] = sum(w.startswith("open") for *_, w in lines)
            r["not_stated"] = sum(w == "value not stated" for *_, w in lines)
            r["source_filing"] = stem
            table.append(r)
        gaps = [y for y in range(int(x0) + 1, 2025) if y not in seen]
        if gaps: print(f"{who}: no readable report for", *gaps)
    with open(Path(out) / "pilot_by_year.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, list(table[0]), lineterminator="\n"); w.writeheader(); w.writerows(table)
    print(len(table), "member-years")


if __name__ == "__main__":
    main(*sys.argv[1:])
